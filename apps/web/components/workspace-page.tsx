import type { ReactNode } from "react";
import { FlaskConical, ShieldCheck } from "lucide-react";
import { AppShell } from "./app-shell";
import type { WorkspacePage as WorkspaceRoute } from "@/lib/navigation";

export function WorkspacePage({ current, description, children, fixture, sample }: {
  fixture?: boolean; sample?: boolean; current: WorkspaceRoute; description: string; children: ReactNode;
}) {
  return (
    <AppShell current={current}>
      <main id="main-content" tabIndex={-1} className="mx-auto max-w-[1280px] px-4 py-6 sm:px-6 sm:py-8 lg:px-9">
        <div className="mb-6 flex flex-wrap items-start justify-between gap-x-6 gap-y-3">
          <div>
            <h1 className="text-3xl font-semibold tracking-[-.045em] sm:text-[2.2rem]">{current}</h1>
            <p className="mt-1.5 max-w-2xl text-sm leading-relaxed text-muted sm:text-base">{description}</p>
          </div>
          <p className="inline-flex items-center gap-2 rounded-control border border-line bg-surface px-3 py-2 text-xs font-medium text-muted">
            {["Profile","Settings","Overview","Drafts"].includes(current) && !sample
              ? <><ShieldCheck className="size-4 text-accent" aria-hidden />Private workspace</>
              : <><FlaskConical className="size-4 shrink-0 text-accent" aria-hidden /> {fixture?"Research workspace":"Preview · sample data only"}</>}
          </p>
        </div>
        {children}
      </main>
    </AppShell>
  );
}
