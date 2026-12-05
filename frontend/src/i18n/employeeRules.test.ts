// Part 34.3: Settings > Employee rules showed "Example: Kishore Gunda -> asha.verma@yourcompany.com" to every company
// (a real person's name, and not the person the address is made from). The example name must be the one
// EmployeeRulesSettings builds the address from (asha / verma).
import { describe, expect, it } from "vitest";

import { en, hi, ta } from "./pages/employeeRules";

describe("employee e-mail rule example", () => {
  it.each([["en", en], ["hi", hi], ["ta", ta]] as const)("%s names the person the address is made from", (_, bundle) => {
    expect(bundle["er.email.example"]).toContain("Asha Verma -> {address}");
  });
});
