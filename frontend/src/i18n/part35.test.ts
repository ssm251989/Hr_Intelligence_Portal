// Part 35: settings, permissions, roles, server messages and dates follow the person's language; anything without a
// translation shows the server's English, never a name made from its key.
import { afterEach, describe, expect, it, vi } from "vitest";

async function inLocale(locale: string) {
  localStorage.setItem("hrms.locale", locale);
  vi.resetModules();
  const i18n = await import(".");
  const panel = await import("../components/PlatformSettingsPanel");
  const access = await import("../components/AccessControlPanel");
  const roles = await import("./roleNames");
  const server = await import("./serverText");
  const dt = await import("../utils/datetime");
  return { i18n, panel, access, roles, server, dt };
}

afterEach(() => localStorage.clear());

const def = { key: "branding.logo_url", help: "English help", help_i18n_key: "settingHelp.org.display_name", affects: "Somewhere",
  affects_i18n_key: "settingAffects.org.display_name", group: "Organization", group_i18n_key: "settingGroup.organization" } as never;

describe("Part 35 in Hindi", () => {
  it("uses the stored language", async () => {
    const { i18n } = await inLocale("hi");
    expect(i18n.currentLocale()).toBe("hi");
  }, 60_000); // the first import loads every language bundle

  it("names settings, groups and history in Hindi, and falls back to the server's English", async () => {
    const { panel } = await inLocale("hi");
    expect(panel.settingName(def)).not.toBe("English help");
    expect(panel.settingName(def)).toMatch(/[ऀ-ॿ]/);
    expect(panel.settingAffects(def)).toMatch(/[ऀ-ॿ]/);
    const unknown = { key: "x.y", help: "Server English", help_i18n_key: "settingHelp.not.a.real.key", affects: "Where", affects_i18n_key: "settingAffects.nope" } as never;
    expect(panel.settingName(unknown)).toBe("Server English");
    expect(panel.settingAffects(unknown)).toBe("Where");
    expect(panel.whoChanged("asha@example.com (revert to v3)")).toMatch(/^asha@example\.com \(v3 [ऀ-ॿ ]+\)$/);
    expect(panel.whoChanged("asha@example.com")).toBe("asha@example.com");
  });

  it("names permissions and roles in Hindi", async () => {
    const { access, roles } = await inLocale("hi");
    const name = access.permissionName({ code: "recruitment.job.create", name: "Add jobs" } as never);
    expect(name).toMatch(/[ऀ-ॿ]/);
    expect(access.permissionName({ code: "made.up.code", name: "Made up" } as never)).toBe("Made up");
    expect(roles.roleLabel("Recruiter")).toMatch(/[ऀ-ॿ]/);
    expect(roles.roleLabel("Our custom role")).toBe("Our custom role");
  });

  it("shows server health text in Hindi with its values, and English when there is no key", async () => {
    const { server } = await inLocale("hi");
    expect(server.serverText("syshealth.mailbox.ok", null, "English", { count: 4 })).toContain("4");
    expect(server.serverText("syshealth.mailbox.ok", null, "English", { count: 4 })).toMatch(/[ऀ-ॿ]/);
    // a purpose with its own line, and the shared "fix" line for every unconnected service
    expect(server.serverText("health.unrouted.llm_copilot", "fix", "English fix")).toMatch(/[ऀ-ॿ]/);
    expect(server.serverText("health.unrouted.some_new_purpose", "message", "New English")).toMatch(/[ऀ-ॿ]/);
    expect(server.serverText("no.such.key", null, "Server English")).toBe("Server English");
    expect(server.serverText(undefined, null, "Server English")).toBe("Server English");
    expect(server.serverText("health.admin_without_2fa", "message", "x", { count: 1 })).toContain("1 एडमिन");
    // an English-only "_one" line never beats the Hindi line (autopilot.sum.stale_approvals has no Hindi _one)
    expect(server.serverText("autopilot.sum.stale_approvals", null, "x", { count: 1, hours: 48 })).toMatch(/^1 [ऀ-ॿ]/);
    expect(server.serverText("syshealth.jobs.attention.late", null, "x", { late: ["reminders"] })).toContain("रिमाइंडर");
  });

  it("words the server's screening remarks and activity lines in Hindi, keeping skills and names as data", async () => {
    const { server } = await inLocale("hi");
    const { screeningRemarksText } = await import("../utils/screeningScore");
    const r = screeningRemarksText("Strong fit (Match score 98/100) -- missing required: Kafka, Go; missing preferred: AWS");
    expect(r).toMatch(/^[ऀ-ॿ ]+ \(.*98\) -- [ऀ-ॿ ]+: Kafka, Go; [ऀ-ॿ ]+: AWS$/);
    expect(screeningRemarksText("Something a person typed")).toBe("Something a person typed");
    const line = server.activityText({ message: "Job created: Backend Developer", action: "job_role_created", entity_type: "job_role", subject: { title: "Backend Developer" } });
    expect(line).toContain("Backend Developer");
    expect(line).toMatch(/[ऀ-ॿ]/);
    expect(server.activityText({ message: "Old English line" })).toBe("Old English line");
    expect(server.auditActionLabel("offer_sent")).toMatch(/[ऀ-ॿ]/);
    expect(server.auditActionLabel("brand_new_code")).toBe("Brand new code");
  });

  it("writes month names in Hindi", async () => {
    const { dt } = await inLocale("hi");
    expect(dt.dateLocale()).toBe("hi-IN");
    expect(dt.formatDate("2026-03-15T10:00:00Z", { year: "always" })).not.toMatch(/Mar/);
  });

  it("writes a job's experience range in Hindi", async () => {
    await inLocale("hi");
    const { formatExperienceRange } = await import("../utils/experience");
    expect(formatExperienceRange(2, 7)).toBe("2-7 वर्ष");
    expect(formatExperienceRange(5, null)).toBe("5+ वर्ष");
    expect(formatExperienceRange(null, null)).toBeNull();
  });
});

describe("Part 35 in English", () => {
  it("keeps the English", async () => {
    const { panel, dt, server } = await inLocale("en");
    expect(dt.dateLocale()).toBe("en-IN");
    expect(panel.whoChanged("a@b.c (revert to v2)")).toBe("a@b.c (went back to v2)");
    expect(server.serverText("syshealth.database.ok", null, "x", { ms: 12 })).toBe("Database answers in 12 ms.");
    const { formatExperienceRange } = await import("../utils/experience");
    expect(formatExperienceRange(3, 5)).toBe("3-5 yrs");
    expect(formatExperienceRange(null, 4)).toBe("Up to 4 yrs");
  });
});
