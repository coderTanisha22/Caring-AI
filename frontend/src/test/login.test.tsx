import { fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import App from "@/App";
import { getToken, setToken } from "@/lib/api";
import { mockApi } from "./mockApi";

// The family page only asks for the activity status, which keeps these tests small.
const emily = { id: "user_family_001", name: "Emily Johnson", role: "family" };
const activity = { "/activity": { body: { timeline: [], status: "normal" } } };

describe("login", () => {
  beforeEach(() => localStorage.clear());
  afterEach(() => vi.unstubAllGlobals());

  it("logs in with a demo account and logs out again", async () => {
    const fetchMock = mockApi({ ...activity, "/auth/login": { body: { token: "abc", user: emily } } });
    render(<App />);

    fireEvent.click(await screen.findByRole("button", { name: "Family" }));
    expect(await screen.findByText("Emily Johnson")).toBeInTheDocument();
    expect(getToken()).toBe("abc");
    expect(JSON.parse(fetchMock.mock.calls[0][1]?.body as string).email).toBe("emily@example.com");

    fireEvent.click(screen.getByRole("button", { name: "Log out" }));
    expect(await screen.findByLabelText("Email")).toBeInTheDocument();
    expect(getToken()).toBeNull();
  });

  it("shows an error for a wrong password", async () => {
    mockApi({ "/auth/login": { status: 401 } });
    render(<App />);

    fireEvent.change(await screen.findByLabelText("Email"), { target: { value: "a@example.com" } });
    fireEvent.change(screen.getByLabelText("Password"), { target: { value: "wrong" } });
    fireEvent.click(screen.getByRole("button", { name: "Log in" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("Invalid email or password");
    expect(getToken()).toBeNull();
  });

  it("restores the session from a saved token", async () => {
    setToken("abc");
    mockApi({ ...activity, "/auth/current-user": { body: emily } });
    render(<App />);
    expect(await screen.findByText("Emily Johnson")).toBeInTheDocument();
  });

  it("returns to the login page when the saved token is rejected", async () => {
    vi.spyOn(console, "error").mockImplementation(() => {});
    setToken("expired");
    mockApi({ "/auth/current-user": { status: 401 } });
    render(<App />);
    expect(await screen.findByLabelText("Email")).toBeInTheDocument();
    expect(getToken()).toBeNull();
  });
});
