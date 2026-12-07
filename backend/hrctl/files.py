"""hrctl files -- company files (Part 37.4).

    python -m hrctl.files where                       the file store in use and each company's folder
    python -m hrctl.files move-to-companies           what would move (nothing changes)
    python -m hrctl.files move-to-companies --apply   move files written before Part 37.4 into their company's folder

Before Part 37.4 every kind of file sat in one folder for the whole installation (uploads/resumes/<name>,
uploads/joining-docs/<tenant>/<name> ...). Now each company has its own: <store>/<tenant_id>/<kind>/<name>. The app
still finds the old files, so moving them is not urgent; this command does it company by company, from the files each
company's own database refers to (a file nobody refers to stays where it is and is listed). Stored names that carried
the old folder (e.g. "<tenant>/<name>", "policies/<tenant>/<name>", an absolute offer PDF path) are updated to the new
short form in the same step. Run `python -m hrctl.backup run` first.
"""

import argparse
import json
import sys
from pathlib import Path

from sqlalchemy import text


def _companies():
    from app.platform.tenancy.database_cp import ControlPlaneSessionLocal
    from app.platform.tenancy.models_cp import Tenant

    cp = ControlPlaneSessionLocal()
    try:
        return [(t.id, t.slug, t.isolation) for t in cp.query(Tenant).filter(Tenant.status.in_(("active", "suspended"))).order_by(Tenant.created_at)]
    finally:
        cp.close()


def _plan(db, tenant_id) -> list[dict]:
    """[{kind, old (path), name (new short name), update (sql, params) or None}] for this company's own files."""
    from app.platform.files import store as files

    root = files.ROOT
    tid = str(tenant_id)
    out = []

    def add(kind, old: Path, name: str, update=None):
        if old.is_file():
            out.append({"kind": kind, "old": old, "name": name, "update": update})

    for cid, resume, photo, custom in db.execute(text("select id, resume_path, photo_path, custom_fields from candidates")):
        if resume:
            add("resumes", root / "resumes" / resume, resume)
        if photo:
            add("candidate-photos", root / "candidate-photos" / photo, photo)
        slips = (custom or {}).get("payslips") or []
        if any(s.startswith(tid + "/") for s in slips):
            new = [s.split("/", 1)[1] if s.startswith(tid + "/") else s for s in slips]
            for s in slips:
                if s.startswith(tid + "/"):
                    add("salary-payslips", root / "salary-payslips" / s, s.split("/", 1)[1])
            out.append({"kind": "salary-payslips", "old": None, "name": None,
                        "update": ("update candidates set custom_fields = jsonb_set(custom_fields, '{payslips}', cast(:v as jsonb)) where id = :id",
                                   {"v": json.dumps(new), "id": cid})})
    for (fp,) in db.execute(text("select file_path from bgv_documents where file_path is not null")):
        add("bgv", root / "bgv" / fp, fp)
    for did, fp in db.execute(text("select id, file_path from candidate_documents")):
        name = fp.split("/", 1)[1] if fp.startswith(tid + "/") else fp
        add("joining-docs", root / "joining-docs" / fp, name, ("update candidate_documents set file_path = :v where id = :id", {"v": name, "id": did}) if name != fp else None)
    for (fp,) in db.execute(text("select file_path from preboarding_documents where file_path is not null")):
        add("onboarding", root / "onboarding" / Path(fp).name, Path(fp).name)
    for aid, fp in db.execute(text("select id, report_path from bgv_assignments where report_path is not null")):
        name = fp.split("/", 1)[1] if fp.startswith(tid + "/") else fp
        add("bgv-vendor-reports", root / "bgv" / "vendor-reports" / fp, name, ("update bgv_assignments set report_path = :v where id = :id", {"v": name, "id": aid}) if name != fp else None)
    for mid, fp in db.execute(text("select id, file_path from tenant_media where file_path not like 'storage:%' and file_path not like 'files:%'")):
        name = fp.split("/", 1)[1] if fp.startswith(tid + "/") else fp
        add("media", root / "media" / fp, name, ("update tenant_media set file_path = :v where id = :id", {"v": "files:" + name, "id": mid}))
    for kid, fp in db.execute(text("select id, file_path from knowledge_documents where file_path like 'policies/%'")):
        add("policies", root / fp, fp.rsplit("/", 1)[1], ("update knowledge_documents set file_path = :v where id = :id", {"v": "files:" + fp.rsplit("/", 1)[1], "id": kid}))
    for table in ("offers", "offer_versions"):
        for oid, fp in db.execute(text(f"select id, signed_pdf_path from {table} where signed_pdf_path is not null and signed_pdf_path not like 'files:%'")):
            p = Path(fp)
            add("offers", p, p.name, (f"update {table} set signed_pdf_path = :v where id = :id", {"v": "files:" + p.name, "id": oid}))
    exit_dir = root / "exit" / tid  # exit files are referenced as "<tenant>/<name>" -- that stays; only the file moves
    if exit_dir.is_dir():
        for f in exit_dir.iterdir():
            add("exit", f, f.name)
    return out


def move_to_companies(apply: bool) -> dict:
    from app.core.database import SessionLocal
    from app.platform.files import store as files
    from app.platform.tenancy.context import tenant_context

    report = {}
    for tenant_id, slug, isolation in _companies():
        with tenant_context(tenant_id, slug, isolation):
            db = SessionLocal()
            try:
                plan = _plan(db, tenant_id)
                moved, updated = 0, 0
                for item in plan:
                    if not apply:
                        continue
                    if item["old"] is not None:
                        key = files.key(item["kind"], item["name"], tenant_id)
                        if not files.store().exists(key):
                            files.store().put(key, item["old"].read_bytes())
                        item["old"].unlink()
                        moved += 1
                    if item["update"] is not None:
                        db.execute(text(item["update"][0]), item["update"][1])
                        updated += 1
                db.commit()
                files_in_plan = [i for i in plan if i["old"] is not None]
                report[slug] = {"files": len(files_in_plan), "moved": moved, "names_updated": updated,
                                "by_kind": {k: sum(1 for i in files_in_plan if i["kind"] == k) for k in sorted({i["kind"] for i in files_in_plan})}}
            finally:
                db.close()
    left = sorted(str(p.relative_to(files.ROOT)) for kind in ("resumes", "candidate-photos", "bgv", "joining-docs", "onboarding", "media", "policies", "offers",
                                                              "salary-payslips", "exit")
                  for p in (files.ROOT / kind).rglob("*") if p.is_file()) if apply else []
    return {"applied": apply, "companies": report, "left_in_old_folders": left[:50], "left_count": len(left)}


def where() -> dict:
    from app.core.config import settings
    from app.platform.files import store as files

    base = f"s3://{settings.FILE_STORAGE_S3_BUCKET}/{settings.FILE_STORAGE_S3_PREFIX}" if settings.FILE_STORAGE == "s3" else str(files.ROOT)
    return {"store": settings.FILE_STORAGE, "base": base, "companies": {slug: f"{base.rstrip('/')}/{tid}/" for tid, slug, _ in _companies()}}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="hrctl files")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("where")
    m = sub.add_parser("move-to-companies")
    m.add_argument("--apply", action="store_true", help="really move (default: only show what would move)")
    args = parser.parse_args(argv)
    out = where() if args.command == "where" else move_to_companies(args.apply)
    print(json.dumps(out, indent=2, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
