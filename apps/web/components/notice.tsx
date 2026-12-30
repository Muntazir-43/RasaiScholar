import type { ReactNode } from "react";
import { Info } from "lucide-react";

export function Notice({ children }: { children: ReactNode }) {
  return (
    <div className="flex items-start gap-3 rounded-lg border border-line bg-wash px-4 py-3 text-sm text-ink">
      <Info className="mt-0.5 size-4 shrink-0 text-link" aria-hidden />
      <div>{children}</div>
    </div>
  );
}
