/**
 * app/(auth)/layout.tsx
 * Simple centered layout for login/register — deliberately no sidebar,
 * since the user isn't authenticated yet.
 */

import { Brain } from "lucide-react";

export default function AuthGroupLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center gap-8 bg-neutral-50 px-4">
      <div className="flex items-center gap-2">
        <Brain className="h-7 w-7 text-neutral-900" strokeWidth={1.75} />
        <span className="text-lg font-semibold text-neutral-900">Second Brain</span>
      </div>
      {children}
    </div>
  );
}
