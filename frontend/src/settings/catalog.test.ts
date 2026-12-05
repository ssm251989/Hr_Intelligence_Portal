// Part 34.3: Settings > Data & privacy > System health sends "Email links" to Company > Profile (where the public
// addresses are set) and "File storage" to Integrations > Connections (where the storage account is connected).
// Searching Settings for those words must find the same pages; the crawl flagged both links as "wrong page"
// because nothing on the target page mentioned them.
import { describe, expect, it } from "vitest";

import { CATEGORIES } from "./catalog";

const find = (word: string) =>
  CATEGORIES.flatMap((c) => c.pages.filter((p) => (p.keywords ?? "").toLowerCase().includes(word)).map((p) => `${c.id}/${p.id}`));

describe("Settings search words", () => {
  it("'public address' finds Company > Profile", () => {
    expect(find("public address")).toContain("company/profile");
  });
  it("'file storage' finds Integrations > Connections", () => {
    expect(find("file storage")).toContain("integrations/connections");
  });
});
