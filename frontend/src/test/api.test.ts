import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { apiFetch, getToken, SESSION_EXPIRED_EVENT, setToken } from "@/lib/api";

const respond = (status: number) =>
  vi.stubGlobal("fetch", vi.fn().mockImplementation(async () => new Response("{}", { status })));

const sentHeaders = () => vi.mocked(fetch).mock.calls[0][1]?.headers as Headers;

describe("apiFetch", () => {
  const onExpired = vi.fn();

  beforeEach(() => {
    localStorage.clear();
    onExpired.mockClear();
    window.addEventListener(SESSION_EXPIRED_EVENT, onExpired);
  });

  afterEach(() => {
    window.removeEventListener(SESSION_EXPIRED_EVENT, onExpired);
    vi.unstubAllGlobals();
  });

  it("sends the login token and keeps other headers", async () => {
    respond(200);
    setToken("abc");
    await apiFetch("/alerts", { headers: { "Content-Type": "application/json" } });
    expect(sentHeaders().get("Authorization")).toBe("Bearer abc");
    expect(sentHeaders().get("Content-Type")).toBe("application/json");
  });

  it("sends no Authorization header when logged out", async () => {
    respond(200);
    await apiFetch("/health");
    expect(sentHeaders().has("Authorization")).toBe(false);
  });

  it("ends the session on 401", async () => {
    respond(401);
    setToken("expired");
    await expect(apiFetch("/alerts")).rejects.toThrow("401");
    expect(getToken()).toBeNull();
    expect(onExpired).toHaveBeenCalledOnce();
  });

  it("keeps the session on other errors", async () => {
    respond(500);
    setToken("abc");
    await expect(apiFetch("/alerts")).rejects.toThrow("500");
    expect(getToken()).toBe("abc");
    expect(onExpired).not.toHaveBeenCalled();
  });
});
