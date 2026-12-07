"""hrctl migrate-comms-templates (docs/HRMS_COMPLETE_SPEC.txt Part 4 section 5): seeds the
9 named templates as real, published, editable message_templates rows for tenant #1, and
tenant #1's own brand_theme (the navy->blue gradient, moved out of negotiation.py's own
hardcoded HTML per section 5's own instruction). Content matches
app/interview_scheduling/negotiation.py's current hardcoded builders exactly (parity
proven by tests/test_template_render_parity.py, not just eyeballed here) -- this script
is what those functions get DELETED in favor of, once negotiation.py itself is rewired to
render from these instead (see docs/build_log.md's own Part 4 note for the exact scope of
that rewire).

Usage: python -m hrctl.migrate_comms_templates [--dry-run]
"""

import argparse
import sys

from app.core.database import SessionLocal
from app.models.comms import BrandTheme, MessageTemplate
from app.platform.settings.bootstrap_definitions import register_all as register_settings_definitions
from app.platform.settings.resolver import SettingContext, SettingsService
from app.platform.tenancy.context import TENANT_1_ID, TenantContext, tenant_context

register_settings_definitions()

# Part 37: the template data moved to app/platform/comms/builtin_templates.py (every company gets them now)
from app.platform.comms.builtin_templates import EMAIL_FONT_FAMILY, TEMPLATES, _negotiation_html  # noqa: E402,F401

# tenant #1's own brand (data for this one-off seed, so it stays here, outside app/ -- the hardcode guard)
# Every field a negotiation-family email template needs from tenant #1's own brand_theme
# (section 5: "The navy->blue gradient moves into tenant #1's brand_theme") -- the exact
# values app/interview_scheduling/negotiation.py's _negotiation_email_html currently
# hardcodes.
_TENANT_1_THEME = {
    "name": "Default",
    "primary_color": "#1d5fd6",
    "secondary_color": "#0b1f4d",
    "gradient_from": "#0b1f4d",
    "gradient_to": "#1d5fd6",
    "font_family": EMAIL_FONT_FAMILY,
    "is_default": True,
}


def migrate(dry_run: bool) -> None:
    print("Migration plan:")
    print(f"  - brand_theme: {_TENANT_1_THEME['name']} (primary={_TENANT_1_THEME['primary_color']})")
    for t in TEMPLATES:
        print(f"  - message_template: {t['key']}")
    if dry_run:
        print("\n--dry-run: nothing written.")
        return

    with tenant_context(TENANT_1_ID):
        db = SessionLocal()
        try:
            theme = db.query(BrandTheme).filter(BrandTheme.is_default.is_(True)).first()
            if theme is None:
                theme = BrandTheme(tenant_id=TENANT_1_ID, **_TENANT_1_THEME)
                db.add(theme)
                db.commit()
                db.refresh(theme)
                print(f"Created brand_theme {theme.id}")
            else:
                print(f"brand_theme already exists ({theme.id}) -- left unchanged")

            for t in TEMPLATES:
                existing = (
                    db.query(MessageTemplate)
                    .filter(MessageTemplate.tenant_id == TENANT_1_ID, MessageTemplate.key == t["key"], MessageTemplate.channel == "email", MessageTemplate.locale == "en")
                    .order_by(MessageTemplate.version.desc())
                    .first()
                )
                if existing is not None:
                    print(f"  {t['key']}: already exists (v{existing.version}, {existing.status}) -- left unchanged")
                    continue
                from datetime import datetime, timezone

                row = MessageTemplate(
                    tenant_id=TENANT_1_ID, key=t["key"], channel="email", locale="en", version=1,
                    status="published", subject_tpl=t["subject_tpl"], html_tpl=t["html_tpl"], text_tpl=t["text_tpl"],
                    variables_schema_json=t["variables_schema"], published_by="hrctl", published_at=datetime.now(timezone.utc),
                )
                db.add(row)
                db.commit()
                print(f"  {t['key']}: created + published")

            print("\nMigrated successfully.")
        finally:
            db.close()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="hrctl migrate-comms-templates")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    migrate(args.dry_run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
