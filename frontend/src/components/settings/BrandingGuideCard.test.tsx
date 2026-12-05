// Part 34.0: Settings > Company > Branding & logo -- each "Open" lands where that thing is really edited.
// Before: "Logo & colours" opened Email templates and "Company name & contact email" opened All settings.
import { ThemeProvider } from "@mui/material/styles";
import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

vi.mock("../../bootstrap/BootstrapContext", () => ({ useBootstrap: () => ({ productName: "Acme HR", logoMark: "A" }) }));

import { I18nProvider } from "../../i18n";
import { CATEGORIES, LEGACY } from "../../settings/catalog";
import { createAppTheme } from "../../theme/createAppTheme";
import BrandingGuideCard, { BRAND_EDITOR_ANCHOR, BRANDING_STEPS } from "./BrandingGuideCard";

function page(path: string) {
  const [cat, id] = path.split("/");
  return CATEGORIES.find((c) => c.id === cat)?.pages.find((p) => p.id === id);
}

function setup() {
  localStorage.setItem("hrms.locale", "en");
  const onOpen = vi.fn();
  render(
    <ThemeProvider theme={createAppTheme("light")}>
      <I18nProvider>
        <BrandingGuideCard onOpen={onOpen} />
        <div id={BRAND_EDITOR_ANCHOR} tabIndex={-1}>logo and colour editor</div>
      </I18nProvider>
    </ThemeProvider>,
  );
  return onOpen;
}

describe("BrandingGuideCard", () => {
  it("opens the company profile (org.display_name, org.support_email) for the name & contact email step", () => {
    const onOpen = setup();
    fireEvent.click(screen.getAllByRole("button", { name: "Open" })[0]);
    expect(onOpen).toHaveBeenCalledWith("company");
    expect(LEGACY.company).toBe("company/profile");
    expect(page("company/profile")?.prefixes).toContain("org.");
  });

  it("scrolls to the logo & colours editor on the same page instead of opening Email templates", () => {
    const onOpen = setup();
    const editor = document.getElementById(BRAND_EDITOR_ANCHOR)!;
    editor.scrollIntoView = vi.fn();
    fireEvent.click(screen.getAllByRole("button", { name: "Open" })[1]);
    expect(onOpen).not.toHaveBeenCalled();
    expect(editor.scrollIntoView).toHaveBeenCalled();
    expect(document.activeElement).toBe(editor);
  });

  it("opens the welcome video & tours page for the media step", () => {
    const onOpen = setup();
    fireEvent.click(screen.getAllByRole("button", { name: "Open" })[2]);
    expect(onOpen).toHaveBeenCalledWith("media");
    expect(LEGACY.media).toBe("company/media");
    expect(page("company/media")).toBeTruthy();
  });

  it("never points a step at a page that does not exist or at Email templates", () => {
    for (const s of BRANDING_STEPS) {
      if (!s.to) continue;
      expect(page(LEGACY[s.to])).toBeTruthy();
      expect(LEGACY[s.to]).not.toBe("communication/templates");
    }
  });
});
