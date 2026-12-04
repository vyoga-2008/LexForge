import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import { StatusBadge, ErrorMessage, DataTable, InputField } from "./components/ui";
import { validateAnalysis, isAllowedFile, parseJurisdictions } from "./validation";
describe("validation", () => {
  it("flags empty form", () => expect(Object.keys(validateAnalysis({ product: "", feature: "", jurisdictions: "" }))).toHaveLength(3));
  it("accepts valid form", () => expect(validateAnalysis({ product: "App", feature: "Stores chat messages", jurisdictions: "EU, XX" })).toEqual({}));
  it("parses jurisdictions", () => expect(parseJurisdictions(" EU, ,XX ")).toEqual(["EU", "XX"]));
  it("rejects bad file types", () => { expect(isAllowedFile("a.exe")).toBe(false); expect(isAllowedFile("A.PDF")).toBe(true); });
});
describe("components", () => {
  it("badge shows text, not colour only", () => { render(<StatusBadge status="rejected" />); expect(screen.getByText("rejected")).toBeTruthy(); });
  it("error message is an alert", () => { render(<ErrorMessage message="Boom" />); expect(screen.getByRole("alert").textContent).toBe("Boom"); });
  it("table has captions and column headers", () => {
    render(<DataTable caption="T" empty="none" rows={[{ a: 1 }]} columns={[{ header: "A", render: (r) => r.a }]} />);
    expect(screen.getByRole("columnheader", { name: "A" })).toBeTruthy(); });
  it("field links error to input", () => { render(<InputField label="Name" value="" onChange={() => {}} error="Required" />);
    expect(screen.getByLabelText("Name").getAttribute("aria-invalid")).toBe("true"); });
});
