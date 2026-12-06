"""Permissions registry (docs/HRMS_COMPLETE_SPEC.txt Part 5A section 2): a code
`"<module>.<resource>.<action>"` a module declares, once, the same way Part 2's
SettingDef/Part 4's purpose registries work -- `register_permission()` here, `authz.py`
resolves a user's effective set against it.

**Not retrofitted onto every existing router in this pass** (see docs/build_log.md's own
Part 5 note): the existing `require_roles(...)` calls across ~19 routers stay exactly as
they are -- a real, already-tested access-control layer this part doesn't touch. What's
seeded below is a representative permission set covering the modules this build has
actually reached so far (jobs, candidates, interviews, offers, settings, connections,
comms, plus IAM/workflow's own new endpoints) -- proof the registry/authz mechanism is
real and correctly wired, not an exhaustive enumeration of all 13 modules' every action.
"""

from dataclasses import dataclass
from typing import Optional

ACTIONS = ("view", "create", "edit", "delete", "approve", "export", "view_sensitive", "configure", "manage")  # manage: Part 30.2, admin-only (no role template but Super Admin claims it)


@dataclass(frozen=True)
class PermissionDef:
    code: str  # "<module>.<resource>.<action>"
    module: str
    resource: str
    action: str
    label: str = ""

    def __post_init__(self):
        if self.action not in ACTIONS:
            raise ValueError(f"{self.code}: unknown action {self.action!r}")
        expected = f"{self.module}.{self.resource}.{self.action}"
        if self.code != expected:
            raise ValueError(f"{self.code}: code must equal '{expected}'")


_REGISTRY: dict[str, PermissionDef] = {}


def register_permission(module: str, resource: str, action: str, *, label: str = "") -> PermissionDef:
    code = f"{module}.{resource}.{action}"
    existing = _REGISTRY.get(code)
    if existing is not None:
        return existing
    definition = PermissionDef(code, module, resource, action, label=label)
    _REGISTRY[code] = definition
    return definition


def get_permission(code: str) -> Optional[PermissionDef]:
    return _REGISTRY.get(code)


def all_permissions() -> list[PermissionDef]:
    return sorted(_REGISTRY.values(), key=lambda p: p.code)


def is_registered(code: str) -> bool:
    return code in _REGISTRY


_registered = False


def register_all() -> None:
    """Idempotent, same pattern as platform.settings.bootstrap_definitions.register_all."""
    global _registered
    if _registered:
        return

    for module, resource in (
        ("recruitment", "job"), ("recruitment", "candidate"), ("recruitment", "application"),
        ("recruitment", "screening"), ("recruitment", "shortlisting"), ("recruitment", "interview"),
        ("recruitment", "offer"), ("recruitment", "bgv"), ("recruitment", "salary"),
    ):
        for action in ("view", "create", "edit", "delete", "export"):
            register_permission(module, resource, action)
    register_permission("recruitment", "offer", "approve")
    register_permission("recruitment", "bgv", "approve")
    register_permission("recruitment", "salary", "view_sensitive")

    register_permission("platform", "settings", "view")
    register_permission("platform", "settings", "configure")
    register_permission("platform", "api_keys", "manage", label="Developers: API keys and webhooks")  # Part 30.2
    register_permission("platform", "connections", "view")
    register_permission("platform", "connections", "configure")
    register_permission("platform", "comms", "view")
    register_permission("platform", "comms", "configure")
    register_permission("platform", "users", "view")
    register_permission("platform", "users", "create")
    register_permission("platform", "users", "edit")

    register_permission("iam", "roles", "view")
    register_permission("iam", "roles", "configure")
    register_permission("iam", "role_assignments", "view")
    register_permission("iam", "role_assignments", "configure")
    register_permission("iam", "field_security", "view")
    register_permission("iam", "field_security", "configure")
    register_permission("iam", "delegations", "view")
    register_permission("iam", "delegations", "create")
    register_permission("iam", "access_review", "view")
    register_permission("iam", "impersonation", "create")

    register_permission("workflow", "definitions", "view")
    register_permission("workflow", "definitions", "configure")
    register_permission("workflow", "instances", "view")
    register_permission("workflow", "instances", "approve")
    register_permission("workflow", "instances", "edit")

    for resource in ("employee", "employment", "org", "letter", "import"):
        for action in ("view", "create", "edit", "delete"):
            register_permission("core_hr", resource, action)
    register_permission("core_hr", "employee", "view_sensitive")

    # Part 8: configurable pipeline, requisitions, interviewer availability, prompt
    # registry -- new resources under the already-registered "recruitment" module.
    register_permission("recruitment", "pipeline", "view")
    register_permission("recruitment", "pipeline", "configure")
    register_permission("recruitment", "requisition", "view")
    register_permission("recruitment", "requisition", "create")
    register_permission("recruitment", "requisition", "approve")
    register_permission("recruitment", "availability", "view")
    register_permission("recruitment", "availability", "configure")
    register_permission("recruitment", "prompt", "view")
    register_permission("recruitment", "prompt", "configure")

    # Part 9: pre-boarding & onboarding.
    for resource in ("preboarding", "plan", "task", "bgv", "assignment_rule"):
        for action in ("view", "create", "edit"):
            register_permission("onboarding", resource, action)
    register_permission("onboarding", "bgv", "approve")
    register_permission("onboarding", "preboarding", "approve")  # conversion to employee
    register_permission("onboarding", "plan", "configure")
    register_permission("onboarding", "assignment_rule", "configure")
    register_permission("onboarding", "dashboard", "view")

    # Part 10: performance, goals, compensation planning, succession.
    for resource in ("goal", "feedback", "one_on_one", "review", "cycle", "calibration", "talent", "succession", "marketplace"):
        for action in ("view", "create", "edit"):
            register_permission("performance", resource, action)
    register_permission("performance", "cycle", "configure")
    register_permission("performance", "calibration", "approve")
    register_permission("performance", "review", "view_sensitive")  # peer identities where the cycle allows HR to see them
    register_permission("performance", "self", "view")  # own goals/reviews/feedback via /me endpoints
    register_permission("performance", "self", "edit")
    for action in ("view", "create", "edit", "approve", "configure", "export", "view_sensitive"):
        register_permission("compensation", "planning", action)

    # Part 11: helpdesk, assets, separation.
    for action in ("view", "create", "edit", "view_sensitive", "export"):
        register_permission("helpdesk", "ticket", action)  # view_sensitive = confidential categories
    for resource in ("queue", "sla"):
        register_permission("helpdesk", resource, "view")
        register_permission("helpdesk", resource, "configure")
    for action in ("view", "create", "edit"):
        register_permission("helpdesk", "kb", action)
    register_permission("helpdesk", "self", "view")
    register_permission("helpdesk", "self", "create")
    for action in ("view", "create", "edit", "approve", "export"):
        register_permission("assets", "asset", action)
    register_permission("assets", "self", "view")
    register_permission("assets", "self", "create")
    for action in ("view", "create", "edit", "approve", "export"):
        register_permission("separation", "case", action)
    register_permission("separation", "clearance", "view")
    register_permission("separation", "clearance", "edit")
    # Part 15.6 agency portal: HR manages agencies (recruitment.agency.*); an agency's own
    # users only ever get agency.portal.* (their assigned jobs + their own submissions).
    register_permission("recruitment", "agency", "view")
    register_permission("recruitment", "agency", "edit")
    register_permission("recruitment", "agency", "delete")  # Part 22.5: HR Admin (recruitment delete) only
    register_permission("agency", "portal", "view")
    register_permission("agency", "portal", "create")
    register_permission("separation", "self", "view")
    register_permission("separation", "self", "create")
    # fix 2026-10-06: exit interview answers are HR-only. A separate module so that roles granted
    # ("separation", {"view"}) -- e.g. Manager -- do NOT get them by the module-wide widening in roles.py.
    register_permission("separation_hr", "exit_interview", "view")
    register_permission("separation_hr", "exit_interview", "edit")

    # Part 12: analytics, copilot, agents, AI governance.
    for action in ("view", "create", "edit", "export"):
        register_permission("analytics", "report", action)
    register_permission("analytics", "dashboard", "view")
    register_permission("analytics", "dashboard", "configure")
    register_permission("analytics", "metrics", "view")
    register_permission("analytics", "predictive", "view")
    register_permission("copilot", "chat", "view")
    register_permission("copilot", "knowledge", "view")
    register_permission("copilot", "knowledge", "configure")
    register_permission("agents", "suggestion", "view")
    register_permission("agents", "run", "create")
    register_permission("ai", "governance", "view")
    register_permission("ai", "governance", "configure")
    register_permission("ai", "decision_log", "view")

    # Part 13: privacy (DPDP) + security.
    register_permission("privacy", "notice", "configure")
    register_permission("privacy", "consent", "view")
    for action in ("view", "edit", "approve"):
        register_permission("privacy", "request", action)
    register_permission("privacy", "retention", "create")
    register_permission("privacy", "retention", "approve")
    for action in ("view", "create", "edit"):
        register_permission("privacy", "breach", action)
    register_permission("security", "audit", "export")

    _registered = True


# ---- Part 35.4b: plain English names (Settings > Roles > Edit permissions showed codes like "screening.view") ----
# The screens show the bundle text under "permission.<code>" (frontend/src/i18n/pages/permissionNames*.ts); the English
# bundle is generated from english_name() below by scripts/gen_setting_i18n.py, so the two never drift.

MODULE_NAMES = {
    "agency": "Agency portal", "agents": "Agents", "ai": "AI", "analytics": "Reports and analytics", "assets": "Assets",
    "compensation": "Compensation", "copilot": "HR assistant", "core_hr": "People", "helpdesk": "Helpdesk", "iam": "Access control",
    "onboarding": "Onboarding", "performance": "Performance", "platform": "Platform", "privacy": "Privacy", "recruitment": "Hiring",
    "security": "Security", "separation": "Exits", "separation_hr": "Exit interviews (HR only)", "workflow": "Approval workflows",
}

RESOURCE_NAMES = {
    ("agency", "portal"): "the agency portal", ("agents", "run"): "agent runs", ("agents", "suggestion"): "agent suggestions",
    ("ai", "decision_log"): "the AI decision log", ("ai", "governance"): "AI rules", ("analytics", "dashboard"): "dashboards",
    ("analytics", "metrics"): "metrics", ("analytics", "predictive"): "predictions", ("analytics", "report"): "reports",
    ("assets", "asset"): "assets", ("assets", "self"): "their own assets", ("compensation", "planning"): "pay reviews",
    ("copilot", "chat"): "the HR assistant", ("copilot", "knowledge"): "the HR assistant's knowledge",
    ("core_hr", "employee"): "employees", ("core_hr", "employment"): "employment records", ("core_hr", "import"): "employee imports",
    ("core_hr", "letter"): "letters", ("core_hr", "org"): "the org structure", ("helpdesk", "kb"): "help articles",
    ("helpdesk", "queue"): "helpdesk queues", ("helpdesk", "self"): "their own requests", ("helpdesk", "sla"): "response times (SLA)",
    ("helpdesk", "ticket"): "helpdesk requests", ("iam", "access_review"): "who can see what", ("iam", "delegations"): "delegations",
    ("iam", "field_security"): "private fields", ("iam", "impersonation"): "sign-in as another user", ("iam", "role_assignments"): "role assignments",
    ("iam", "roles"): "roles", ("onboarding", "assignment_rule"): "task assignment rules", ("onboarding", "bgv"): "background checks",
    ("onboarding", "dashboard"): "the onboarding dashboard", ("onboarding", "plan"): "onboarding plans", ("onboarding", "preboarding"): "new joiners",
    ("onboarding", "task"): "onboarding tasks", ("performance", "calibration"): "rating calibration", ("performance", "cycle"): "review cycles",
    ("performance", "feedback"): "feedback", ("performance", "goal"): "goals", ("performance", "marketplace"): "the internal job marketplace",
    ("performance", "one_on_one"): "one-on-ones", ("performance", "review"): "performance reviews", ("performance", "self"): "their own goals and reviews",
    ("performance", "succession"): "succession plans", ("performance", "talent"): "talent reviews", ("platform", "api_keys"): "API keys and webhooks",
    ("platform", "comms"): "emails and messages", ("platform", "connections"): "connected services", ("platform", "settings"): "settings",
    ("platform", "users"): "users", ("privacy", "breach"): "data breaches", ("privacy", "consent"): "consent records",
    ("privacy", "notice"): "the privacy notice", ("privacy", "request"): "privacy requests", ("privacy", "retention"): "data deletion",
    ("recruitment", "agency"): "agencies", ("recruitment", "application"): "applications", ("recruitment", "availability"): "interviewer availability",
    ("recruitment", "bgv"): "background checks", ("recruitment", "candidate"): "candidates", ("recruitment", "interview"): "interviews",
    ("recruitment", "job"): "jobs", ("recruitment", "offer"): "offers", ("recruitment", "pipeline"): "hiring stages",
    ("recruitment", "prompt"): "AI prompts", ("recruitment", "requisition"): "job requests", ("recruitment", "salary"): "salary details",
    ("recruitment", "screening"): "screening", ("recruitment", "shortlisting"): "shortlisting", ("security", "audit"): "the audit log",
    ("separation", "case"): "exits", ("separation", "clearance"): "exit clearance", ("separation", "self"): "their own resignation",
    ("separation_hr", "exit_interview"): "exit interview answers", ("workflow", "definitions"): "approval workflows",
    ("workflow", "instances"): "approval requests",
}

ACTION_NAMES = {
    "view": "See {r}", "create": "Add {r}", "edit": "Change {r}", "delete": "Delete {r}", "approve": "Approve {r}",
    "export": "Download {r}", "view_sensitive": "See private details in {r}", "configure": "Set up {r}", "manage": "Manage {r}",
}


# where "<action> <resource>" reads badly
NAME_OVERRIDES = {
    "agency.portal.create": "Submit candidates through the agency portal", "agents.run.create": "Run agents",
    "assets.self.create": "Ask for assets for themselves", "helpdesk.self.create": "Raise their own requests",
    "separation.self.create": "Resign (start their own exit)", "iam.impersonation.create": "Sign in as another user",
    "privacy.retention.create": "Plan data deletion", "recruitment.screening.create": "Run screening",
    "recruitment.screening.delete": "Delete screening results", "recruitment.shortlisting.create": "Shortlist candidates",
    "recruitment.shortlisting.delete": "Remove candidates from the shortlist", "onboarding.preboarding.approve": "Make new joiners employees",
    "onboarding.bgv.create": "Start background checks", "recruitment.bgv.create": "Start background checks",
    "performance.calibration.create": "Start rating calibration", "copilot.chat.view": "Use the HR assistant",
    "core_hr.import.create": "Import employees", "recruitment.requisition.create": "Raise job requests",
    "performance.marketplace.create": "Post to the internal job marketplace",
}


def english_name(p: PermissionDef) -> str:
    """"recruitment.job.create" -> "Add jobs"; a permission's own label wins."""
    if p.label:
        return p.label
    if p.code in NAME_OVERRIDES:
        return NAME_OVERRIDES[p.code]
    name = ACTION_NAMES[p.action].format(r=RESOURCE_NAMES.get((p.module, p.resource), p.resource.replace("_", " ")))
    return name[0].upper() + name[1:]
