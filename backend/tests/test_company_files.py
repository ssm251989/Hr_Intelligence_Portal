"""Part 37.4: company files live under <store>/<tenant_id>/<kind>/<name>, in one store chosen by one setting (a local
folder by default, an S3-compatible bucket later). Older files are still found at their pre-37.4 place, and
`hrctl files move-to-companies` moves them into their company's folder."""

import re
import uuid
from pathlib import Path

import pytest
from sqlalchemy import text

from app.core.config import settings
from app.platform.files import store as files
from app.platform.tenancy.context import TENANT_1_ID, tenant_context

OTHER = uuid.UUID("00000000-0000-0000-0000-0000000037f4")
APP_DIR = Path(__file__).resolve().parents[1] / "app"


def test_files_go_to_the_company_folder():
    from app.bgv.storage import resolve_bgv_path, save_bgv_file
    from app.candidates.storage import resolve_photo_path, resolve_resume_path, save_photo_file, save_resume_file

    name = save_resume_file(b"%PDF resume", "pdf")
    assert resolve_resume_path(name) == (files.ROOT / str(TENANT_1_ID) / "resumes" / name).resolve()
    assert resolve_resume_path(name).read_bytes() == b"%PDF resume"
    assert resolve_photo_path(save_photo_file(b"png", "png")).parent.parent.name == str(TENANT_1_ID)
    assert resolve_bgv_path(save_bgv_file(b"doc", "docx")).parent.name == "bgv"


def test_one_company_cannot_reach_another_company_file():
    with tenant_context(OTHER, "other-co", "shared_rls"):
        theirs = files.save("resumes", b"other company's resume", ext="pdf")
        assert files.exists("resumes", theirs)
    assert (files.ROOT / str(OTHER) / "resumes" / theirs).is_file()
    # the same name asked for by ctd-techs points into ctd-techs' own folder: nothing there
    assert not files.exists("resumes", theirs)
    assert not files.local_path("resumes", theirs).is_file()
    with pytest.raises(FileNotFoundError):
        files.read("resumes", theirs)
    assert files.delete("resumes", theirs) is False
    assert (files.ROOT / str(OTHER) / "resumes" / theirs).is_file()  # untouched


@pytest.mark.parametrize("bad", ["../x.pdf", "a/../../x.pdf", "/etc/passwd", ""])
def test_names_cannot_leave_the_company_folder(bad):
    with pytest.raises(ValueError):
        files.key("resumes", bad)


def test_files_from_before_part_37_are_still_found_and_removed():
    old = files.ROOT / "resumes" / "legacy-123.pdf"
    old.parent.mkdir(parents=True, exist_ok=True)
    old.write_bytes(b"old resume")
    assert files.local_path("resumes", "legacy-123.pdf") == old.resolve()
    assert files.read("resumes", "legacy-123.pdf") == b"old resume"
    assert files.delete("resumes", "legacy-123.pdf") is True and not old.exists()
    # joining documents kept "<tenant>/<name>" under uploads/joining-docs
    from app.recruitment.joining_docs import file_path

    legacy = files.ROOT / "joining-docs" / str(TENANT_1_ID) / "pan.pdf"
    legacy.parent.mkdir(parents=True, exist_ok=True)
    legacy.write_bytes(b"pan")
    assert file_path(f"{TENANT_1_ID}/pan.pdf").read_bytes() == b"pan"


class _FakeS3:
    def __init__(self):
        self.objects = {}

    def put_object(self, Bucket, Key, Body):
        self.objects[(Bucket, Key)] = Body

    def get_object(self, Bucket, Key):
        import io

        return {"Body": io.BytesIO(self.objects[(Bucket, Key)])}

    def head_object(self, Bucket, Key):
        if (Bucket, Key) not in self.objects:
            raise KeyError(Key)

    def delete_object(self, Bucket, Key):
        self.objects.pop((Bucket, Key), None)


def test_an_s3_compatible_bucket_is_one_setting(monkeypatch, tmp_path):
    import boto3

    fake = _FakeS3()
    monkeypatch.setattr(boto3, "client", lambda *a, **k: fake)
    monkeypatch.setattr(settings, "FILE_STORAGE", "s3")
    monkeypatch.setattr(settings, "FILE_STORAGE_S3_BUCKET", "hr-files")
    monkeypatch.setattr(settings, "FILE_STORAGE_S3_PREFIX", "clients/ctd")
    monkeypatch.setattr(files, "_s3", None)
    try:
        from app.candidates.storage import resolve_resume_path, save_resume_file

        name = save_resume_file(b"%PDF in the bucket", "pdf")
        assert ("hr-files", f"clients/ctd/{TENANT_1_ID}/resumes/{name}") in fake.objects
        assert not (files.ROOT / str(TENANT_1_ID) / "resumes" / name).exists()  # nothing on the local disk
        assert files.read("resumes", name) == b"%PDF in the bucket"
        assert resolve_resume_path(name).read_bytes() == b"%PDF in the bucket"  # a cached copy for FileResponse etc.
        with tenant_context(OTHER, "other-co", "shared_rls"):
            assert not files.exists("resumes", name)
        assert files.delete("resumes", name) is True and not fake.objects
    finally:
        monkeypatch.setattr(files, "_s3", None)


def test_every_writer_goes_through_the_file_store():
    """No module writes company files into uploads/ by itself any more (checked in the source)."""
    allowed = {"platform/files/store.py", "platform/connectors/providers/local_disk.py", "platform/licence/config.py",
               "platform/install/", "experience/system_health.py"}
    offenders = []
    for path in APP_DIR.rglob("*.py"):
        rel = path.relative_to(APP_DIR).as_posix()
        if any(rel.startswith(a) for a in allowed):
            continue
        src = path.read_text(encoding="utf-8")
        if re.search(r"\.write_bytes\(|open\([^)]*['\"]wb['\"]|shutil\.copy", src):
            offenders.append(rel)
    assert offenders == []


def test_move_to_companies_finds_each_company_files_from_its_own_rows(db_session):
    from app.models.candidate import Candidate
    from hrctl.files import _plan

    old = files.ROOT / "resumes" / "moved-1.pdf"
    old.parent.mkdir(parents=True, exist_ok=True)
    old.write_bytes(b"resume")
    slip = files.ROOT / "salary-payslips" / str(TENANT_1_ID) / "slip.pdf"
    slip.parent.mkdir(parents=True, exist_ok=True)
    slip.write_bytes(b"slip")
    db_session.add(Candidate(full_name="Files Test", resume_path="moved-1.pdf", custom_fields={"payslips": [f"{TENANT_1_ID}/slip.pdf"]}))
    db_session.flush()
    plan = _plan(db_session, TENANT_1_ID)
    kinds = {(i["kind"], i["name"]) for i in plan if i["old"] is not None}
    assert ("resumes", "moved-1.pdf") in kinds and ("salary-payslips", "slip.pdf") in kinds
    assert any(i["update"] and "payslips" in i["update"][0] for i in plan)  # the stored name loses its old folder
    # another company's rows never mention these files: its plan does not touch them
    db_session.execute(text("SELECT set_config('app.tenant_id', :t, true)"), {"t": str(OTHER)})
    try:
        with tenant_context(OTHER, "other-co", "shared_rls"):
            assert not [i for i in _plan(db_session, OTHER) if i["old"] is not None]
    finally:
        db_session.execute(text("SELECT set_config('app.tenant_id', :t, true)"), {"t": str(TENANT_1_ID)})
