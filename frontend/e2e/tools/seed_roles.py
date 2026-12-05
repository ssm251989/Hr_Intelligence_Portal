"""Part 34.2: one sign-in per role on the SANDBOX company, for the click crawler.

    cd backend && PYTHONPATH=. .venv/Scripts/python ../frontend/e2e/tools/seed_roles.py [--api http://sandbox.localhost:8010]

Creates (once) e2e.<role>@example.com users through the same API the Users screen uses (POST /api/v1/users,
which also gives each one its role), then writes frontend/e2e/.auth/tokens.json ({role: jwt}) - that folder is
git-ignored. Never run it against a real company: it refuses any company slug without "sandbox" / "e2e" in it.
The API must run with TENANCY_MODE=multi so the sandbox host reaches the sandbox company, and with
DEV_MAIL_CAPTURE so any mail lands in Mailpit.
"""

import argparse
import json
import sys
from pathlib import Path

import httpx

from app.core.security import create_access_token
from app.platform.tenancy.database_cp import ControlPlaneSessionLocal
from app.platform.tenancy.models_cp import Tenant

STAFF_ROLES = ("recruiter", "hiring_manager", "interviewer")
OUT = Path(__file__).resolve().parents[1] / ".auth" / "tokens.json"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--api", default="http://sandbox.localhost:8010")
    ap.add_argument("--company", default="ctd-techs-sandbox")
    ap.add_argument("--admin", default="sandbox.admin@example.com")
    args = ap.parse_args(argv)
    if not any(w in args.company for w in ("sandbox", "e2e")):
        print(f"refusing: {args.company} is not a sandbox / e2e company", file=sys.stderr)
        return 2

    cp = ControlPlaneSessionLocal()
    try:
        tenant = cp.query(Tenant).filter(Tenant.slug == args.company, Tenant.status != "deleted").one()
        tid = str(tenant.id)
    finally:
        cp.close()

    def client(token: str) -> httpx.Client:
        # Windows doesn't resolve *.localhost (Chromium does): connect to 127.0.0.1 and send the company's host name
        url = httpx.URL(args.api)
        headers = {"Authorization": f"Bearer {token}", "Host": url.netloc.decode()}
        base = url.copy_with(host="127.0.0.1") if url.host.endswith(".localhost") else url
        return httpx.Client(base_url=base, headers=headers, timeout=30)

    # the admin's id comes from the API itself (signed in by email lookup through /users needs a token first):
    # mint a short token for the admin by looking the user up directly in the sandbox (read only)
    from sqlalchemy import create_engine, text

    from app.core.config import settings

    eng = create_engine(settings.APP_DATABASE_URL)
    with eng.connect() as c:
        c.execute(text("select set_config('app.tenant_id', :t, false)"), {"t": tid})
        admin_id = c.execute(text("select id from users where email = :e and tenant_id = :t"), {"e": args.admin, "t": tid}).scalar()
    eng.dispose()
    if not admin_id:
        print(f"no admin {args.admin} in {args.company}", file=sys.stderr)
        return 2
    tokens = {"admin": create_access_token(str(admin_id), {"tid": tid})}

    with client(tokens["admin"]) as api:
        # Settings > People & access > Users (Part 18.22): invite = account + set-password mail (to Mailpit)
        users = {u["email"]: u for u in api.get("/api/v1/ui/users").raise_for_status().json()}
        for role in STAFF_ROLES:
            email = f"e2e.{role.replace('_', '-')}@example.com"
            if email not in users:
                r = api.post("/api/v1/ui/users/invite", json={"email": email, "full_name": f"E2E {role.replace('_', ' ').title()}", "role": role})
                if r.status_code >= 400:
                    print(f"could not create {email}: {r.status_code} {r.text[:200]}", file=sys.stderr)
                    return 1
                users[email] = r.json()
                print("created", email)
            tokens[role] = create_access_token(str(users[email]["id"]), {"tid": tid})
        # Employee: People > an employee > "Send app invite" (Part 20.1) - the app's only way to an employee login
        r = api.get("/api/v1/ui/employees", params={"status": "active", "page_size": 50})
        rows = (r.json().get("items", r.json()) if r.status_code == 200 else []) or []
        emp = next((e for e in rows if e.get("user_id")), None) or (rows[0] if rows else None)
        if emp is not None and emp.get("user_id"):  # already has a login: no invite, no mail
            tokens["employee"] = create_access_token(str(emp["user_id"]), {"tid": tid})
        elif emp is None:
            print("no active employee in the sandbox (or People is off): the employee role is skipped", file=sys.stderr)
        else:
            inv = api.post(f"/api/v1/ui/employees/{emp['id']}/invite")  # mail goes to Mailpit (DEV_MAIL_CAPTURE)
            if inv.status_code >= 400:
                print(f"employee invite failed: {inv.status_code} {inv.text[:200]} - employee role skipped", file=sys.stderr)
            else:
                uid = inv.json().get("user_id")
                if uid:
                    tokens["employee"] = create_access_token(str(uid), {"tid": tid})
                else:
                    print(f"invited employee {emp['id']} but could not read their user id - employee role skipped", file=sys.stderr)
    # Each person's first visit to a page opens a spotlight tour that covers the buttons (Part 15 B). The crawler
    # presses "Don't show again" the way a person would: one setting per person, saved on the server (Part 27).
    for role, tok in tokens.items():
        with client(tok) as me:
            r = me.put("/api/v1/me/preferences", json={"tours_off": True})
            if r.status_code >= 400:
                print(f"could not switch tours off for {role}: {r.status_code} {r.text[:120]}", file=sys.stderr)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"company": args.company, "api": args.api, "tokens": tokens}, indent=1), encoding="utf-8")
    print(f"tokens for {', '.join(tokens)} -> {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
