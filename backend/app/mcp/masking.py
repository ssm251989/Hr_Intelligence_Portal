"""Part 36: personal data in MCP results is masked unless the key has the "sensitive" scope.

An AI assistant passes what it gets to a model and often shows it in a chat, so contact details and pay are hidden
by default: an email becomes "a***@example.com", a phone number keeps its last 4 digits, pay figures (salary, CTC,
salary band) are left out. Names, ids, statuses and scores stay - they are what the assistant needs to help.
"""

import re
from typing import Any

HIDDEN_PAY = "(hidden - needs the 'sensitive' scope)"
_PHONE_KEY = re.compile(r"phone|mobile|whatsapp", re.I)
_PAY_KEY = re.compile(r"salary|ctc|compensation|pay_?band|stipend|wage", re.I)
_EMAIL = re.compile(r"\b([A-Za-z0-9._%+-])[A-Za-z0-9._%+-]*@([A-Za-z0-9.-]+\.[A-Za-z]{2,})\b")


def mask_email(value: str) -> str:
    return _EMAIL.sub(lambda m: f"{m.group(1)}***@{m.group(2)}", value)


def mask_phone(value: str) -> str:
    digits = re.sub(r"\D", "", value)
    return f"******{digits[-4:]}" if len(digits) >= 4 else "****"


def mask(obj: Any, sensitive: bool, _key: str = "") -> Any:
    """A copy of `obj` with personal data masked (nothing changes when `sensitive`)."""
    if sensitive:
        return obj
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            ks = str(k)
            if _PAY_KEY.search(ks) and v not in (None, "", [], {}):
                out[k] = HIDDEN_PAY
            else:
                out[k] = mask(v, sensitive, ks)
        return out
    if isinstance(obj, (list, tuple)):
        return [mask(v, sensitive, _key) for v in obj]
    if isinstance(obj, str):
        if _key and _PHONE_KEY.search(_key):
            return mask_phone(obj) if obj else obj
        return mask_email(obj)  # an email inside any text (a card title, a summary)
    return obj
