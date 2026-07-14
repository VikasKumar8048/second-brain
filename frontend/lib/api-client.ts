/**
 * lib/api-client.ts
 * ---------------------------------------------------------------------
 * WHY THIS FILE EXISTS:
 *   ONE configured axios instance for the entire app, instead of every
 *   component writing its own fetch() calls with repeated boilerplate
 *   (base URL, headers, auth token, error shape).
 *
 * WHY AN INTERCEPTOR FOR THE AUTH TOKEN:
 *   Instead of manually attaching `Authorization: Bearer <token>` to
 *   every single request, the interceptor does it automatically for
 *   every outgoing request. This is the standard pattern in production
 *   React/Next.js apps talking to a JWT-protected API.
 *
 * HOW THIS CONNECTS:
 *   - lib/auth.ts reads/writes the token this interceptor uses
 *   - Every hook in hooks/ (useSubjects, useNotes, etc.) imports
 *     `apiClient` from here instead of raw axios
 */

import axios from "axios";
import { getToken, clearToken } from "@/lib/auth";

// NEXT_PUBLIC_ prefix is required for Next.js to expose an env var to
// the browser bundle (server-only env vars are NOT prefixed this way).
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

// Attach the JWT to every outgoing request, if we have one.
apiClient.interceptors.request.use((config) => {
  const token = getToken();
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// If the backend ever returns 401 (expired/invalid token), clear the
// stored token and redirect to login — keeps the whole app from getting
// stuck in a broken "logged in but every request fails" state.
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      clearToken();
      if (typeof window !== "undefined") {
        window.location.href = "/login";
      }
    }
    return Promise.reject(error);
  }
);
