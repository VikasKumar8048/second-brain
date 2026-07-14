/**
 * hooks/use-auth.ts
 * ---------------------------------------------------------------------
 * WHY THIS FILE EXISTS:
 *   Wraps all authentication API calls + token/state management behind
 *   one hook. Components call `const { login, logout, user } = useAuth()`
 *   instead of knowing about axios, localStorage, or the Zustand store
 *   directly. This is the standard "custom hook as a service boundary"
 *   pattern in React apps.
 */

import { useRouter } from "next/navigation";
import { apiClient } from "@/lib/api-client";
import { setToken, clearToken } from "@/lib/auth";
import { useAuthStore } from "@/lib/stores/auth-store";
import type { User } from "@/types";

export function useAuth() {
  const router = useRouter();
  const user = useAuthStore((s) => s.user);
  const isLoading = useAuthStore((s) => s.isLoading);
  const setUser = useAuthStore((s) => s.setUser);

  async function login(email: string, password: string) {
    // Backend's /auth/login expects OAuth2 form data (username/password
    // fields), not JSON — see app/routers/auth.py for why.
    const formData = new URLSearchParams();
    formData.append("username", email);
    formData.append("password", password);

    const { data } = await apiClient.post("/api/v1/auth/login", formData, {
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
    });

    setToken(data.access_token);
    const me = await apiClient.get<User>("/api/v1/auth/me");
    setUser(me.data);
    router.push("/dashboard");
  }

  async function register(fullName: string, email: string, password: string) {
    await apiClient.post("/api/v1/auth/register", {
      full_name: fullName,
      email,
      password,
    });
    // After successful registration, log the user in immediately so they
    // don't have to fill the login form again — better first-run UX.
    await login(email, password);
  }

  function logout() {
    clearToken();
    setUser(null);
    router.push("/login");
  }

  return { user, isLoading, login, register, logout };
}
