"""Part 35.5: every setting and every permission has a name in English, Hindi and Tamil, and the English bundles the
screens read are the ones the backend would write today (scripts/gen_setting_i18n.py)."""

import re

from scripts import gen_setting_i18n as gen

KEY = re.compile(r'^\s*"([^"]+)":\s*"', re.M)


def _keys(name: str) -> set[str]:
    return set(KEY.findall((gen.PAGES / name).read_text(encoding="utf-8")))


def test_generated_english_bundles_are_up_to_date():
    assert gen.main(["--check"]) == 0, "run: python -m scripts.gen_setting_i18n (from backend/)"


def test_every_registered_setting_has_help():
    from app.platform.settings.bootstrap_definitions import register_all
    from app.platform.settings.help_catalog import HELP
    from app.platform.settings.registry import all_definitions

    register_all()
    missing = sorted(d.key for d in all_definitions() if d.key not in HELP)
    assert not missing, f"settings with no plain-words name in help_catalog.py: {missing}"


def test_hindi_and_tamil_cover_every_setting_and_permission():
    for en_file, hi_file, ta_file in (("settingHelp.ts", "settingHelpHi.ts", "settingHelpTa.ts"),
                                      ("permissionNames.ts", "permissionNamesHi.ts", "permissionNamesTa.ts")):
        en = _keys(en_file)
        assert len(en) > 200
        for other in (hi_file, ta_file):
            keys = _keys(other)
            assert not sorted(en - keys), f"{other} is missing {sorted(en - keys)[:10]}"
            assert not sorted(keys - en), f"{other} has keys English no longer has: {sorted(keys - en)[:10]}"


def test_every_permission_has_a_plain_name():
    from app.platform.iam.permissions import all_permissions, english_name, register_all

    register_all()
    for p in all_permissions():
        name = english_name(p)
        assert name and name[0].isupper() and "." not in name and "_" not in name, (p.code, name)
