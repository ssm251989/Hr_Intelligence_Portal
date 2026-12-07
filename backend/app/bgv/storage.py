"""BGV files. Part 37.4: stored per company (<tenant_id>/bgv/) through app.platform.files.store."""

from pathlib import Path

from app.platform.files import store as files

KIND = "bgv"


def save_bgv_file(file_bytes: bytes, extension: str) -> str:
    return files.save(KIND, file_bytes, ext=extension)


def resolve_bgv_path(file_path: str) -> Path:
    return files.local_path(KIND, file_path)
