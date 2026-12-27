import { vi } from "vitest";

type Reply = { status?: number; body?: unknown };

/** Replace fetch with fixed replies, keyed by path. Unknown paths fail the test. */
export function mockApi(replies: Record<string, Reply | ((init?: RequestInit) => Reply)>) {
  const mock = vi.fn(async (path: string, init?: RequestInit) => {
    const entry = replies[path];
    if (!entry) {
      throw new Error(`Unexpected request to ${path}`);
    }
    const { status = 200, body = {} } = typeof entry === "function" ? entry(init) : entry;
    return new Response(JSON.stringify(body), { status });
  });
  vi.stubGlobal("fetch", mock);
  return mock;
}
