/**
 * lib/utils.ts
 * ---------------------------------------------------------------------
 * WHY THIS FILE EXISTS:
 *   `cn()` merges Tailwind class strings safely — clsx handles conditional
 *   classes (cn("p-4", isActive && "bg-blue-500")), tailwind-merge resolves
 *   conflicts (cn("p-2", "p-4") => "p-4" instead of both being applied).
 *   This is the standard utility used by every shadcn/ui-style component.
 */

import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}
