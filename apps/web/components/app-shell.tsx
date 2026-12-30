import Link from "next/link";
import {
  ArrowUpRight, Bookmark, Compass, History, LayoutDashboard,
  Mail, Menu, Settings2, UserRound,
} from "lucide-react";
import { workspaceNavigation, type WorkspacePage } from "@/lib/navigation";
import { cn } from "@/lib/utils";
import { Brand } from "./brand";
import { ThemeSwitch } from "./theme-switch";
import { Button } from "./ui/button";
import { Sheet, SheetClose } from "./ui/sheet";

const icons = {
  Overview: LayoutDashboard, Discover: Compass, Runs: History, Shortlist: Bookmark,
  Drafts: Mail, Profile: UserRound, Settings: Settings2,
};

function WorkspaceNavigation({ current, mobile = false }: { current: WorkspacePage; mobile?: boolean }) {
  const groups = [
    { title: "Research", items: workspaceNavigation.slice(0,5) },
    { title: "Account", items: workspaceNavigation.slice(5) },
  ];
  return (
    <nav aria-label="Workspace" className="space-y-6">
      {groups.map(({ title, items }) => (
        <div key={title}>
          <p className="mb-2 px-3 text-xs font-semibold text-muted">{title}</p>
          <ul className="space-y-1">
            {items.map(({ label, href }) => {
              const Icon = icons[label];
              const link = <Link href={href} aria-current={label === current ? "page" : undefined}
                className={cn("flex min-h-11 items-center gap-3 rounded-control px-3 py-2 text-sm font-medium transition-colors hover:bg-wash hover:text-ink",
                  label === current ? "bg-wash font-semibold text-accent" : "text-muted")}>
                <Icon className="size-[17px] shrink-0" aria-hidden />{label}
              </Link>;
              return <li key={href}>{mobile ? <SheetClose asChild>{link}</SheetClose> : link}</li>;
            })}
          </ul>
        </div>
      ))}
      <div className="border-t border-line pt-3">
        {mobile ? <SheetClose asChild><Link href="/" className="text-link flex min-h-11 items-center gap-2 px-3 text-sm">Back to home <ArrowUpRight size={15} aria-hidden /></Link></SheetClose> :
          <Link href="/" className="text-link flex min-h-11 items-center gap-2 px-3 text-sm">Back to home <ArrowUpRight size={15} aria-hidden /></Link>}
      </div>
    </nav>
  );
}

export function AppShell({ current, children }: { current: WorkspacePage; children: React.ReactNode }) {
  return (
    <div className="min-h-dvh bg-canvas lg:grid lg:grid-cols-[228px_minmax(0,1fr)]">
      <aside className="sticky top-0 hidden h-dvh overflow-y-auto border-r border-line bg-surface px-4 py-5 lg:block">
        <div className="mb-8 px-2"><Brand /></div>
        <WorkspaceNavigation current={current} />
      </aside>
      <div className="min-w-0">
        <header className="border-b border-line bg-surface">
          <div className="mx-auto flex min-h-[68px] max-w-[1280px] items-center justify-between gap-2 px-4 sm:px-6 lg:px-9">
            <div className="flex min-w-0 items-center gap-2 sm:gap-3">
              <div className="lg:hidden">
                <Sheet label="Workspace navigation" trigger={
                  <Button variant="ghost" className="w-11 px-0" aria-label="Open workspace menu"><Menu aria-hidden /></Button>
                }><WorkspaceNavigation current={current} mobile /></Sheet>
              </div>
              <span className="hidden text-sm text-muted sm:inline">Workspace</span>
              <span className="hidden text-muted sm:inline" aria-hidden>/</span>
              <span className="truncate text-sm font-semibold">{current}</span>
            </div>
            <div className="flex shrink-0 items-center gap-1">
              <ThemeSwitch />
              <Button asChild variant="ghost" className="w-11 px-0">
                <Link href="/settings" aria-label="Workspace settings"><Settings2 aria-hidden /></Link>
              </Button>
            </div>
          </div>
        </header>
        {children}
      </div>
    </div>
  );
}
