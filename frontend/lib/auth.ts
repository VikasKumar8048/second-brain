/**
 * lib/auth.ts
 * ---------------------------------------------------------------------
 * WHY THIS FILE EXISTS:
 *   Centralizes how/where the JWT is stored on the client. Right now
 *   that's localStorage — simple and fine for a learning project. If you
 *   later want httpOnly cookies (more secure against XSS), THIS is the
 *   only file you'd need to change; every caller just calls getToken()/
 *   setToken()/clearToken() without knowing the storage mechanism.
 *
 * WHY NOT httpOnly COOKIES NOW:
 *   httpOnly cookies require the token to be set by the SERVER (FastAPI)
 *   via a Set-Cookie header, plus CSRF protection. That's a meaningful
 *   architecture change we're deliberately deferring — localStorage is
 *   the pragmatic choice while learning fundamentals first.
 */

const TOKEN_KEY = "second_brain_token";

export function getToken(): string | null {
  if (typeof window === "undefined") return null; // SSR safety
  return localStorage.getItem(TOKEN_KEY);
}

export function setToken(token: string): void {
  if (typeof window === "undefined") return;
  localStorage.setItem(TOKEN_KEY, token);
}

export function clearToken(): void {
  if (typeof window === "undefined") return;
  localStorage.removeItem(TOKEN_KEY);
}
