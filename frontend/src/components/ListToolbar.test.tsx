// Part 34.3: the list toolbar read "Views / Columns / Export" in English on Hindi and Tamil pages.
import { render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

vi.mock("../api/client", () => ({ experienceApi: { views: () => Promise.resolve([]), saveView: () => Promise.resolve({}) } }));

import { I18nProvider } from "../i18n";
import ListToolbar from "./ListToolbar";

const props = { listKey: "jobs", columns: [{ key: "title", label: "Title" }], state: { columns: ["title"], filters: {} }, onStateChange: () => undefined, rows: [], loading: false, onRefresh: () => undefined };

afterEach(() => localStorage.removeItem("hrms.locale"));

describe("ListToolbar", () => {
  it.each([
    ["hi", "कॉलम"],
    ["ta", "நெடுவரிசைகள்"],
  ])("speaks the page's language (%s)", async (locale, columns) => {
    localStorage.setItem("hrms.locale", locale);
    render(<I18nProvider><ListToolbar {...props} selectedCount={2} /></I18nProvider>);
    expect(await screen.findByRole("button", { name: columns })).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Columns" })).toBeNull();
    expect(screen.queryByRole("button", { name: "Export" })).toBeNull();
    expect(screen.queryByText("2 selected")).toBeNull();
  });
});
