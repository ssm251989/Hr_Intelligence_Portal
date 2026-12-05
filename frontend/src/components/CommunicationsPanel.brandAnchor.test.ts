// Part 34.0: the Branding page's "Logo & colours" step scrolls to this element id -- keep them in step.
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { describe, expect, it } from "vitest";

import { BRAND_EDITOR_ANCHOR } from "./settings/BrandingGuideCard";

describe("CommunicationsPanel brand tab", () => {
  it("carries the anchor the Branding guide scrolls to", () => {
    const src = readFileSync(resolve(__dirname, "CommunicationsPanel.tsx"), "utf-8");
    expect(src).toContain(`id="${BRAND_EDITOR_ANCHOR}"`);
  });
});
