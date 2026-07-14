"use client";

/**
 * app/(dashboard)/profile/page.tsx
 * Simple read-only profile view for now. Editing profile fields (name,
 * password change) is a natural next feature — the backend would need a
 * PUT /api/v1/users/me endpoint + UserService, following the same
 * Router -> Service -> Repository pattern as everything else.
 */

import { useAuth } from "@/hooks/use-auth";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";

export default function ProfilePage() {
  const { user, logout } = useAuth();

  return (
    <div className="max-w-lg space-y-6">
      <div>
        <h1 className="text-2xl font-semibold text-neutral-900">Profile</h1>
        <p className="mt-1 text-sm text-neutral-500">Your account details.</p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Account</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex h-16 w-16 items-center justify-center rounded-full bg-neutral-900 text-xl font-semibold text-white">
            {user?.full_name?.charAt(0).toUpperCase() ?? "?"}
          </div>
          <div>
            <p className="text-xs font-medium uppercase tracking-wide text-neutral-400">Full name</p>
            <p className="text-sm text-neutral-900">{user?.full_name}</p>
          </div>
          <div>
            <p className="text-xs font-medium uppercase tracking-wide text-neutral-400">Email</p>
            <p className="text-sm text-neutral-900">{user?.email}</p>
          </div>
          <div>
            <p className="text-xs font-medium uppercase tracking-wide text-neutral-400">Member since</p>
            <p className="text-sm text-neutral-900">
              {user ? new Date(user.created_at).toLocaleDateString() : "—"}
            </p>
          </div>
        </CardContent>
      </Card>

      <Button variant="outline" onClick={logout}>
        Log out
      </Button>
    </div>
  );
}
