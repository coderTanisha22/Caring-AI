const TOKEN_KEY = "caring-ai-token";

/** Fired when the server rejects our token, so the app can return to the login page. */
export const SESSION_EXPIRED_EVENT = "caring-ai:session-expired";

export const getToken = () => localStorage.getItem(TOKEN_KEY);
export const setToken = (token: string) => localStorage.setItem(TOKEN_KEY, token);
export const clearToken = () => localStorage.removeItem(TOKEN_KEY);

/** fetch() with the login token attached. Throws if the response is not OK. */
export async function apiFetch(path: string, init: RequestInit = {}): Promise<Response> {
  const token = getToken();
  const headers = new Headers(init.headers);
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const response = await fetch(path, { ...init, headers });

  // Ignore a late 401 for an old token if the user has since logged in again.
  if (response.status === 401 && token && token === getToken()) {
    clearToken();
    window.dispatchEvent(new Event(SESSION_EXPIRED_EVENT));
  }
  if (!response.ok) {
    throw new Error(`${path} failed with status ${response.status}`);
  }
  return response;
}
