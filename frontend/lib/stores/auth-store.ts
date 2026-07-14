/**
 * lib/stores/auth-store.ts
 * ---------------------------------------------------------------------
 * WHY THIS FILE EXISTS:
 *   The current user needs to be accessible from many components at once
 *   (sidebar, navbar, profile page) without prop-drilling through every
 *   layout level. Zustand gives us global state with far less boilerplate
 *   than Redux — a single `create()` call, no providers/reducers/actions
 *   ceremony, which is why it's become a common choice in modern Next.js apps.
 *
 * HOW THIS CONNECTS:
 *   - AuthProvider (components/shared/auth-provider.tsx) populates this
 *     store on app load by calling GET /auth/me if a token exists.
 *   - Any component calls `useAuthStore((s) => s.user)` to read the user.
 */

import { create } from "zustand";
import type { User } from "@/types";

interface AuthState {
  user: User | null;
  isLoading: boolean; // true while we're checking for an existing session
  setUser: (user: User | null) => void;
  setLoading: (loading: boolean) => void;
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  isLoading: true,
  setUser: (user) => set({ user }),
  setLoading: (isLoading) => set({ isLoading }),
}));
