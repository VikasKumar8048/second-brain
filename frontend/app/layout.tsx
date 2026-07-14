import type { Metadata } from "next";
import "./globals.css";
import { AuthProvider } from "@/components/shared/auth-provider";

/**
 * app/layout.tsx
 * ---------------------------------------------------------------------
 * WHY THIS FILE EXISTS:
 *   The root layout wraps EVERY page in the app (auth pages, dashboard
 *   pages, everything). This is where app-wide providers belong —
 *   AuthProvider is mounted here so the "restore session on refresh"
 *   logic (see components/shared/auth-provider.tsx) runs no matter which
 *   page the user lands on first.
 *
 * NOTE ON FONTS:
 *   We use the system font stack (defined in globals.css) instead of
 *   next/font/google, since that requires fetching from Google Fonts at
 *   build time — unnecessary network dependency for a learning project.
 *   Swap in next/font/google later if you want a custom typeface; it's a
 *   two-line change isolated to this file and globals.css.
 */

export const metadata: Metadata = {
  title: "Second Brain — Your Personal AI Knowledge Operating System",
  description: "Organize subjects, notes, tasks, and documents in one connected workspace.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="antialiased bg-neutral-50">
        <AuthProvider>{children}</AuthProvider>
      </body>
    </html>
  );
}
