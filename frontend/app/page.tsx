"use client";

/**
 * app/page.tsx
 * ---------------------------------------------------------------------
 * WHY THIS FILE EXISTS:
 *   The root URL ("/") needs to send people somewhere useful: logged-in
 *   users go to the dashboard, logged-out users go to login. This page
 *   has no UI of its own — it's a routing decision point.
 */

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuthStore } from "@/lib/stores/auth-store";

export default function RootPage() {
  const router = useRouter();
  const user = useAuthStore((s) => s.user);
  const isLoading = useAuthStore((s) => s.isLoading);

  useEffect(() => {
    if (isLoading) return;
    router.replace(user ? "/dashboard" : "/login");
  }, [user, isLoading, router]);

  return (
    <div className="flex h-screen items-center justify-center text-sm text-neutral-500">
      Loading…
    </div>
  );
}
