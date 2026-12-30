import Link from "next/link";
import { Brand } from "@/components/brand";
import { PublicNavigation } from "@/components/public-navigation";

export default function PublicLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="flex min-h-dvh flex-col">
      <PublicNavigation />
      {children}
      <footer className="public-footer border-t border-line bg-surface">
        <div className="container-page flex flex-wrap items-center justify-between gap-4 py-7">
          <Brand />
          <nav aria-label="Footer" className="flex flex-wrap gap-x-5 text-sm font-medium text-muted">
            <Link className="inline-flex min-h-11 items-center hover:text-accent" href="/#how-it-works">How it works</Link>
            <Link className="inline-flex min-h-11 items-center hover:text-accent" href="/#features">Features</Link>
            <Link className="inline-flex min-h-11 items-center hover:text-accent" href="/#destinations">Destinations</Link>
            <Link className="inline-flex min-h-11 items-center hover:text-accent" href="/overview">Workspace preview</Link>
          </nav>
        </div>
      </footer>
    </div>
  );
}
