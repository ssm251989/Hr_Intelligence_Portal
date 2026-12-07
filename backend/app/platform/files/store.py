"""Part 37.4: company files (resumes, photos, joining documents, BGV files, offer PDFs, payslips, policies, media ...).

Every file of a company is stored under its own folder:

    <tenant_id>/<kind>/<name>          e.g. 54d4d002-.../resumes/0b9c....pdf

in ONE store, chosen by one setting (settings.FILE_STORAGE):

- "local" (default): a folder on the server, settings.FILE_STORAGE_ROOT or backend/uploads;
- "s3": an S3-compatible bucket (AWS S3, MinIO, the client's own storage) -- FILE_STORAGE_S3_BUCKET / _ENDPOINT /
  _REGION / _PREFIX; the access keys come from the environment / instance role (boto3's own chain), never from code.

Callers keep the short name they always stored in the database (e.g. candidate.resume_path = "<uuid>.pdf") and ask
this module by (kind, name); the company comes from the current TenantContext. Files written before Part 37.4 sit at
<root>/<kind>/<name> (one folder for the whole installation) -- they are still found there (read, delete) until
`python -m hrctl.files move-to-companies` has moved them into their company's folder.

A caller that needs a real file on disk (FileResponse, a zip, a PDF library) uses local_path(): the file itself for
"local", a cached copy for "s3".
"""

import uuid
from pathlib import Path
from typing import Optional, Protocol

from app.core.config import settings
from app.platform.tenancy.context import require_current_tenant

BACKEND_ROOT = Path(__file__).resolve().parents[3]

# The local folder. A module variable (not read once from settings) so tests can point it at a temp folder.
ROOT: Path = Path(settings.FILE_STORAGE_ROOT) if settings.FILE_STORAGE_ROOT else BACKEND_ROOT / "uploads"

KINDS = ("resumes", "candidate-photos", "bgv", "bgv-vendor-reports", "exports", "policies", "exit", "media",
         "salary-payslips", "offers", "onboarding", "joining-docs", "imports")


class FileStore(Protocol):
    def put(self, key: str, data: bytes) -> None: ...
    def get(self, key: str) -> bytes: ...
    def exists(self, key: str) -> bool: ...
    def delete(self, key: str) -> bool: ...
    def local_path(self, key: str) -> Path: ...


class LocalFolderStore:
    def __init__(self, root: Path):
        self.root = Path(root)

    def _path(self, key: str) -> Path:
        target = (self.root / key).resolve()
        if not target.is_relative_to(self.root.resolve()):
            raise ValueError(f"invalid file key (outside the store): {key}")
        return target

    def put(self, key: str, data: bytes) -> None:
        target = self._path(key)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)

    def get(self, key: str) -> bytes:
        return self._path(key).read_bytes()

    def exists(self, key: str) -> bool:
        return self._path(key).is_file()

    def delete(self, key: str) -> bool:
        target = self._path(key)
        if target.is_file():
            target.unlink()
            return True
        return False

    def local_path(self, key: str) -> Path:
        return self._path(key)


class S3CompatibleStore:
    """An S3-compatible bucket. Only used when FILE_STORAGE=s3 (boto3 is already a dependency for Bedrock)."""

    def __init__(self, bucket: str, *, endpoint: str = "", region: str = "", prefix: str = "", cache_dir: Optional[Path] = None):
        import boto3

        if not bucket:
            raise ValueError("FILE_STORAGE=s3 needs FILE_STORAGE_S3_BUCKET")
        self.bucket = bucket
        self.prefix = prefix.strip("/") + "/" if prefix.strip("/") else ""
        self.client = boto3.client("s3", endpoint_url=endpoint or None, region_name=region or None)
        self.cache_dir = cache_dir or (ROOT / ".s3-cache")

    def _key(self, key: str) -> str:
        if ".." in Path(key).parts:
            raise ValueError(f"invalid file key: {key}")
        return self.prefix + key

    def put(self, key: str, data: bytes) -> None:
        self.client.put_object(Bucket=self.bucket, Key=self._key(key), Body=data)

    def get(self, key: str) -> bytes:
        return self.client.get_object(Bucket=self.bucket, Key=self._key(key))["Body"].read()

    def exists(self, key: str) -> bool:
        try:
            self.client.head_object(Bucket=self.bucket, Key=self._key(key))
            return True
        except Exception:  # noqa: BLE001 -- 404 (or no access) = not there
            return False

    def delete(self, key: str) -> bool:
        existed = self.exists(key)
        self.client.delete_object(Bucket=self.bucket, Key=self._key(key))
        return existed

    def local_path(self, key: str) -> Path:
        target = (self.cache_dir / key).resolve()
        if not target.is_file():
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(self.get(key))
        return target


_s3: Optional[S3CompatibleStore] = None


def store() -> FileStore:
    global _s3
    if settings.FILE_STORAGE == "s3":
        if _s3 is None:
            _s3 = S3CompatibleStore(settings.FILE_STORAGE_S3_BUCKET, endpoint=settings.FILE_STORAGE_S3_ENDPOINT,
                                    region=settings.FILE_STORAGE_S3_REGION, prefix=settings.FILE_STORAGE_S3_PREFIX)
        return _s3
    return LocalFolderStore(ROOT)


def _clean_name(name: str) -> str:
    name = str(name).replace("\\", "/")
    if not name or name.startswith("/") or ".." in name.split("/"):
        raise ValueError(f"invalid file name: {name!r}")
    return name


def key(kind: str, name: str, tenant_id=None) -> str:
    """'<tenant_id>/<kind>/<name>' -- the current company unless tenant_id is given."""
    tid = tenant_id or require_current_tenant().tenant_id
    return f"{tid}/{kind}/{_clean_name(name)}"


def new_name(ext: str) -> str:
    return f"{uuid.uuid4()}.{ext.lstrip('.').lower()}" if ext else str(uuid.uuid4())


def save(kind: str, data: bytes, *, ext: str = "", name: Optional[str] = None, tenant_id=None) -> str:
    """Stores the file in the current company's folder; returns the name to keep in the database."""
    name = _clean_name(name) if name else new_name(ext)
    store().put(key(kind, name, tenant_id), data)
    return name


# the pre-37.4 folder of a kind when it was not simply <root>/<kind>
LEGACY_FOLDER = {"bgv-vendor-reports": "bgv/vendor-reports"}


def _legacy(kind: str, name: str) -> Path:
    """Where the same file was kept before Part 37.4 (one folder per kind for the whole installation)."""
    return LocalFolderStore(ROOT).local_path(f"{LEGACY_FOLDER.get(kind, kind)}/{_clean_name(name)}")


def exists(kind: str, name: str, tenant_id=None) -> bool:
    return bool(name) and (store().exists(key(kind, name, tenant_id)) or _legacy(kind, name).is_file())


def local_path(kind: str, name: str, tenant_id=None) -> Path:
    """A path on disk to read the file from (the company's file; an older file at its pre-37.4 place). The returned
    path may not exist -- callers check .is_file() as before."""
    k = key(kind, name, tenant_id)
    s = store()
    if s.exists(k):
        return s.local_path(k)
    old = _legacy(kind, name)
    return old if old.is_file() else (s.local_path(k) if isinstance(s, LocalFolderStore) else old)


def read(kind: str, name: str, tenant_id=None) -> bytes:
    k = key(kind, name, tenant_id)
    s = store()
    if s.exists(k):
        return s.get(k)
    return _legacy(kind, name).read_bytes()


def delete(kind: str, name: str, tenant_id=None) -> bool:
    """Removes the file (the company's copy and any pre-37.4 copy). True when something was removed."""
    if not name:
        return False
    removed = store().delete(key(kind, name, tenant_id))
    old = _legacy(kind, name)
    if old.is_file():
        old.unlink()
        removed = True
    return removed
