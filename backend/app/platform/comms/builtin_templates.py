"""The built-in email templates of interview scheduling (the 9 named templates of docs/HRMS_COMPLETE_SPEC.txt Part 4
section 5) and the default brand theme they were written for.

Part 37: these were seeded for tenant #1 only (hrctl migrate-comms-templates), so any other company -- the sandbox, a
company with its own database -- could not send interview times ("No published email/en template"). Now every
company gets them: at provisioning, and the first time a company needs one (templates.get_published_template). The
company then edits them in Settings > Communication > Templates like any other template; nothing here overwrites a
template a company already has.
"""

from datetime import datetime, timezone

EMAIL_FONT_FAMILY = "-apple-system, Segoe UI, Roboto, Arial, sans-serif"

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

_NEGOTIATION_SHELL_OPEN = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Interview Scheduling</title>
</head>
<body style="margin:0; padding:0; background-color:#eef1f6;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background-color:#eef1f6;">
<tr><td align="center" style="padding:32px 16px;">
<table role="presentation" width="600" cellpadding="0" cellspacing="0" style="max-width:600px; width:100%; background-color:#ffffff; border-radius:12px;">
<tr>
<td bgcolor="{{ theme.primary_color }}" style="background-color:{{ theme.primary_color }}; background-image:linear-gradient(120deg, {{ theme.gradient_from }}, {{ theme.gradient_to }}); border-radius:12px 12px 0 0; padding:22px 32px;">
<table role="presentation" cellpadding="0" cellspacing="0"><tr>
<td bgcolor="#5b7cff" style="width:30px; height:30px; border-radius:8px; background-color:#5b7cff; background-image:linear-gradient(135deg, #4f9dff, #7b5cff); font-size:0; line-height:0;">&nbsp;</td>
<td style="padding-left:10px; font-family:{{ theme.font_family }}; font-size:15px; font-weight:700; letter-spacing:0.04em; color:#f5f8ff;">{{ org.display_name|upper }}</td>
</tr></table>
</td>
</tr>
<tr>
<td style="padding:32px;">
"""

_NEGOTIATION_SHELL_CLOSE = """</td>
</tr>
<tr>
<td style="padding:16px 32px; background-color:#f6f8fc; border-top:1px solid #e6eaf3; border-radius:0 0 12px 12px; font-family:{{ theme.font_family }}; font-size:13px; color:#5b6478;">
This link expires in {{ token_expiry_days }} days.<br>
Need help? Reply to this email or contact your recruiter.
</td>
</tr>
</table>
</td></tr>
</table>
</body>
</html>"""


def _negotiation_html(heading: str, body_copy: str) -> str:
    return (
        _NEGOTIATION_SHELL_OPEN
        + f'<h1 style="margin:0 0 12px; font-family:{{{{ theme.font_family }}}}; font-size:22px; font-weight:800; color:{{{{ theme.gradient_from }}}};">{heading}</h1>\n'
        + f'<p style="margin:0 0 26px; font-family:{{{{ theme.font_family }}}}; font-size:15px; line-height:1.6; color:#3a4257;">{body_copy}</p>\n'
        + "{{ button(picker_url, \"Choose Your Available Slots\", theme.primary_color) }}\n"
        + '<p style="margin:22px 0 0; font-family:{{ theme.font_family }}; font-size:12px; line-height:1.5; color:#8a93a6;">Or copy and paste this link into your browser:<br>\n'
        + '<a href="{{ picker_url }}" style="color:{{ theme.primary_color }}; word-break:break-all;">{{ picker_url }}</a></p>\n'
        + _NEGOTIATION_SHELL_CLOSE
    )


TEMPLATES = [
    {
        "key": "recruitment.negotiation.interviewer_offer",
        "subject_tpl": "Interview scheduling for {{ job_title }}",
        "text_tpl": (
            "Hi,\n\nWe'd like you to interview {{ candidate_name }} for the {{ job_title }} role, "
            "on {{ round_day }}. Please pick exactly {{ required_picks }} of the 3 time options that "
            "work for you:\n\n{{ picker_url }}\n\nThis link expires in {{ token_expiry_days }} days.\n\nThanks!"
        ),
        "html_tpl": _negotiation_html(
            "Hi,",
            'We\'d like you to interview <strong style="color:{{ theme.primary_color }};">{{ candidate_name }}</strong> '
            "for the {{ job_title }} role, on {{ round_day }}. Please pick exactly {{ required_picks }} of the 3 "
            "time options that work for you.",
        ),
        "variables_schema": {"required": ["candidate_name", "job_title", "round_day", "picker_url", "required_picks", "token_expiry_days"]},
    },
    {
        "key": "recruitment.negotiation.candidate_offer",
        "subject_tpl": "Interview scheduling for {{ job_title }}",
        "text_tpl": (
            "Hi {{ candidate_name }},\n\nWe'd like to schedule your interview for the {{ job_title }} position. "
            "Please pick exactly {{ required_picks }} of the 3 time options that work best for you:\n\n{{ picker_url }}\n\n"
            "This link expires in {{ token_expiry_days }} days. Thanks!"
        ),
        "html_tpl": _negotiation_html(
            "Hi {{ candidate_name }},",
            'We\'d like to schedule your interview for the <strong style="color:{{ theme.primary_color }};">{{ job_title }}</strong> '
            "position. Please pick exactly {{ required_picks }} of the 3 time options that work best for you.",
        ),
        "variables_schema": {"required": ["candidate_name", "job_title", "picker_url", "required_picks", "token_expiry_days"]},
    },
    {
        # Identical content to candidate_offer today -- a distinct template key (per
        # spec's own list) since the reprompt is a materially different moment
        # (the candidate's first 2 picks didn't overlap the interviewer's), even though
        # the wording happens to coincide right now. An admin can edit them independently
        # from here on.
        "key": "recruitment.negotiation.candidate_reprompt",
        "subject_tpl": "Interview scheduling for {{ job_title }}",
        "text_tpl": (
            "Hi {{ candidate_name }},\n\nWe'd like to schedule your interview for the {{ job_title }} position. "
            "Please pick exactly {{ required_picks }} of the 3 time options that work best for you:\n\n{{ picker_url }}\n\n"
            "This link expires in {{ token_expiry_days }} days. Thanks!"
        ),
        "html_tpl": _negotiation_html(
            "Hi {{ candidate_name }},",
            'We\'d like to schedule your interview for the <strong style="color:{{ theme.primary_color }};">{{ job_title }}</strong> '
            "position. Please pick exactly {{ required_picks }} of the 3 time options that work best for you.",
        ),
        "variables_schema": {"required": ["candidate_name", "job_title", "picker_url", "required_picks", "token_expiry_days"]},
    },
    {
        "key": "recruitment.interview.confirmation",
        "subject_tpl": "Interview confirmed: {{ job_title }}",
        "text_tpl": (
            "Hi,\n\nThis confirms the interview for {{ candidate_name }} for the {{ job_title }} role with "
            "{{ interviewer_name }}.\n\nDate/Time: {{ scheduled_at }}\nDuration: {{ duration_minutes }} minutes\n"
            "Mode: Video call (link in the attached calendar invite)\n\nA calendar invite is attached -- open it "
            "to add this to your calendar.\n\nThanks!"
        ),
        "html_tpl": None,  # matches current behavior exactly: plain-text only, .ics attached separately
        "variables_schema": {"required": ["candidate_name", "job_title", "interviewer_name", "scheduled_at", "duration_minutes"]},
    },
    # The remaining 5 (application received/rejected/shortlisted, offer.released,
    # system.password_reset/otp/welcome) have no current hardcoded equivalent anywhere in
    # this app to migrate FROM -- seeded here as real, generic, publishable starting
    # points instead (section 5's own "Seed as DEFAULT, generic, editable templates"),
    # ready for whichever later part actually triggers them.
    {
        "key": "recruitment.application.received",
        "subject_tpl": "We've received your application -- {{ job_title }}",
        "text_tpl": "Hi {{ candidate_name }},\n\nThanks for applying to {{ job_title }} at {{ org.display_name }}. We'll be in touch once your application has been reviewed.\n\nThanks!",
        "html_tpl": None,
        "variables_schema": {"required": ["candidate_name", "job_title"]},
    },
    {
        "key": "recruitment.application.rejected",
        "subject_tpl": "Update on your application -- {{ job_title }}",
        "text_tpl": "Hi {{ candidate_name }},\n\nThank you for your interest in the {{ job_title }} role at {{ org.display_name }}. After careful review, we won't be moving forward with your application at this time. We wish you the best in your search.\n\nThanks!",
        "html_tpl": None,
        "variables_schema": {"required": ["candidate_name", "job_title"]},
    },
    {
        "key": "recruitment.application.shortlisted",
        "subject_tpl": "You've been shortlisted -- {{ job_title }}",
        "text_tpl": "Hi {{ candidate_name }},\n\nGood news -- you've been shortlisted for the {{ job_title }} role at {{ org.display_name }}. We'll be reaching out shortly about next steps.\n\nThanks!",
        "html_tpl": None,
        "variables_schema": {"required": ["candidate_name", "job_title"]},
    },
    {
        "key": "recruitment.offer.released",
        "subject_tpl": "Your offer from {{ org.display_name }} -- {{ job_title }}",
        "text_tpl": "Hi {{ candidate_name }},\n\nWe're delighted to offer you the {{ job_title }} position at {{ org.display_name }}. Please review the attached offer letter.\n\nCongratulations!",
        "html_tpl": None,
        "variables_schema": {"required": ["candidate_name", "job_title"]},
    },
    {
        "key": "system.password_reset",
        "subject_tpl": "Reset your {{ org.display_name }} password",
        "text_tpl": "Hi,\n\nUse this link to reset your password:\n\n{{ reset_url }}\n\nIf you didn't request this, you can ignore this email.\n\nThanks!",
        "html_tpl": None,
        "variables_schema": {"required": ["reset_url"]},
    },
    {
        "key": "system.otp",
        "subject_tpl": "Your {{ org.display_name }} verification code",
        "text_tpl": "Hi,\n\nYour verification code is: {{ otp_code }}\n\nThis code expires in {{ expiry_minutes }} minutes.\n\nThanks!",
        "html_tpl": None,
        "variables_schema": {"required": ["otp_code", "expiry_minutes"]},
    },
    {
        "key": "system.welcome",
        "subject_tpl": "Welcome to {{ org.display_name }}",
        "text_tpl": "Hi {{ full_name }},\n\nWelcome to {{ org.display_name }}! Your account has been created.\n\nThanks!",
        "html_tpl": None,
        "variables_schema": {"required": ["full_name"]},
    },
]


BUILTIN = {t["key"]: t for t in TEMPLATES}


def ensure_builtin(db, tenant_id, key: str):
    """Creates the company's published template for a built-in `key` if it has none; returns it (None for other keys)."""
    from app.models.comms import MessageTemplate

    t = BUILTIN.get(key)
    if t is None:
        return None
    row = MessageTemplate(tenant_id=tenant_id, key=key, channel="email", locale="en", version=1, status="published",
                          subject_tpl=t["subject_tpl"], html_tpl=t["html_tpl"], text_tpl=t["text_tpl"],
                          variables_schema_json=t["variables_schema"], published_by="system (built-in template)",
                          published_at=datetime.now(timezone.utc))
    db.add(row)
    db.flush()
    return row


def ensure_all(db, tenant_id) -> int:
    """Every built-in template the company does not have yet (provisioning). Returns how many were made."""
    from app.models.comms import MessageTemplate

    have = {k for (k,) in db.query(MessageTemplate.key).filter(MessageTemplate.tenant_id == tenant_id, MessageTemplate.key.in_(list(BUILTIN)))}
    made = [ensure_builtin(db, tenant_id, k) for k in BUILTIN if k not in have]
    return len(made)
