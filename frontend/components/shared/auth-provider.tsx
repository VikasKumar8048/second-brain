"use client";

/**
 * components/shared/auth-provider.tsx
 * ---------------------------------------------------------------------
 * WHY THIS FILE EXISTS:
 *   On a full page refresh, React state is wiped but the JWT is still in
 *   localStorage. This provider runs ONCE at app root, checks if a token
 *   exists, and if so calls GET /auth/me to restore the user into the
 *   Zustand store — so the app "remembers" you're logged in across
 *   refreshes without asking you to log in again.
 *
 * HOW THIS CONNECTS:
 *   Wrapped around {children} in app/layout.tsx (the root layout), so it
 *   runs for every single page before anything else renders.
 */

import { useEffect } from "react";
import { apiClient } from "@/lib/api-client";
import { getToken } from "@/lib/auth";
import { useAuthStore } from "@/lib/stores/auth-store";
import type { User } from "@/types";

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const setUser = useAuthStore((s) => s.setUser);
  const setLoading = useAuthStore((s) => s.setLoading);

  useEffect(() => {
    async function restoreSession() {
      const token = getToken();
      if (!token) {
        setLoading(false);
        return;
      }
      try {
        const { data } = await apiClient.get<User>("/api/v1/auth/me");
        setUser(data);
      } catch {
        // Token invalid/expired — the axios interceptor already clears it.
      } finally {
        setLoading(false);
      }
    }
    restoreSession();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return <>{children}</>;
}
