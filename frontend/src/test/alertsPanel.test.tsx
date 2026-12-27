import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { AlertsPanel } from "@/components/dashboard/AlertsPanel";
import type { UserRole } from "@/contexts/RoleContext";
import { mockApi } from "./mockApi";

const current = vi.hoisted(() => ({ role: "supervisor" as UserRole }));
vi.mock("@/contexts/RoleContext", () => ({ useRole: () => current }));

const alert = { id: 1, title: "Prolonged inactivity detected", time: "9:00 AM", severity: "high", confidence: 0.92 };

describe("AlertsPanel", () => {
  afterEach(() => vi.unstubAllGlobals());

  it("lets a supervisor approve an alert", async () => {
    current.role = "supervisor";
    const fetchMock = mockApi({ "/alerts": { body: [alert] }, "/alerts/action": {} });
    render(<AlertsPanel />);

    fireEvent.click(await screen.findByRole("button", { name: "Approve" }));
    await waitFor(() => expect(screen.queryByText(alert.title)).not.toBeInTheDocument());

    const [, init] = fetchMock.mock.calls.find(([path]) => path === "/alerts/action")!;
    expect(JSON.parse(init?.body as string)).toEqual({ alert_id: 1, action: "approve" });
  });

  it("gives a caregiver no approve or reject buttons", async () => {
    current.role = "caregiver";
    mockApi({ "/alerts": { body: [alert] } });
    render(<AlertsPanel />);

    expect(await screen.findByText(alert.title)).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Approve" })).not.toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Reject" })).not.toBeInTheDocument();
  });

  it("says so when there are no alerts", async () => {
    mockApi({ "/alerts": { body: [] } });
    render(<AlertsPanel />);
    expect(await screen.findByText("No active alerts right now.")).toBeInTheDocument();
  });
});
