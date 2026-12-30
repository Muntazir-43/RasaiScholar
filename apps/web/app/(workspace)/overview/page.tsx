import { requireAccount } from "@/lib/server-session";
import { redirect } from "next/navigation";
import Link from "next/link";
import { ArrowRight, Bookmark, ClipboardCheck, Compass, FileUp, History, Mail } from "lucide-react";
import { WorkspacePage } from "@/components/workspace-page";
import { Button } from "@/components/ui/button";
import { EmptyState } from "@/components/preview-patterns";

export const metadata = { title: "Overview" };

const actions = [
  { label: "Confirm a profile", detail: "Review education, interests and project experience.", href: "/profile", icon: ClipboardCheck },
  { label: "Set discovery preferences", detail: "Choose a destination, degree and research topic.", href: "/discover", icon: Compass },
  { label: "Review a shortlist", detail: "Check research fit and the evidence behind it.", href: "/shortlist", icon: Bookmark },
];

export default async function Page() {
  const session = await requireAccount();
  if (session.deleting) redirect("/settings");
  return (
    <WorkspacePage current="Overview" description="Prepare your profile, review your shortlist and keep track of outreach.">
      <div className="grid gap-5 xl:grid-cols-[1.18fr_.82fr]">
        <div className="dark-surface relative isolate overflow-hidden rounded-panel bg-evergreen p-5 text-[#fafafa] sm:p-7">
          <div className="hero-grid pointer-events-none absolute inset-0 -z-10" aria-hidden />
          <span className="grid size-11 place-items-center rounded-control border border-white/25 bg-white/10 text-mint"><FileUp size={21} aria-hidden /></span>
          <h2 className="mt-5 max-w-[23ch] text-2xl leading-tight font-semibold tracking-tight sm:text-3xl">{session.confirmed ? "Your profile is confirmed" : "Start with an academic profile"}</h2>
          <p className="mt-2 max-w-md text-sm leading-relaxed text-mint-muted">{session.confirmed ? "Review your saved details or confirm an updated version." : "Upload your CV or enter details manually. Research requires a confirmed profile."}</p>
          <Button asChild variant="mint" className="mt-5"><Link href="/profile">{session.confirmed ? "Review profile" : "Set up your profile"} <ArrowRight aria-hidden /></Link></Button>
        </div>
        <section className="panel p-5 sm:p-6" aria-labelledby="onboarding-steps">
          <h2 id="onboarding-steps" className="text-lg font-semibold tracking-tight">Your first research run</h2>
          <ol className="mt-3 divide-y divide-line">
            {actions.map(({label,detail,href,icon:Icon}) => (
              <li key={href}>
                <Link href={href} className="flex min-h-14 items-center gap-3 rounded-control py-3 hover:text-accent">
                  <span className="grid size-9 shrink-0 place-items-center rounded-control bg-wash text-accent"><Icon size={17} aria-hidden /></span>
                  <span className="min-w-0 flex-1"><span className="block text-sm font-semibold">{label}</span><span className="mt-0.5 block text-xs text-muted">{detail}</span></span>
                  <ArrowRight className="size-4 shrink-0 text-accent" aria-hidden />
                </Link>
              </li>
            ))}
          </ol>
        </section>
      </div>
      <div className="mt-5 grid gap-5 lg:grid-cols-2">
        <section className="panel p-5" aria-labelledby="overview-runs">
          <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
            <h2 id="overview-runs" className="flex items-center gap-2 text-lg font-semibold"><History className="size-5 text-accent" aria-hidden /> Recent runs</h2>
            <Link href="/runs" className="text-link inline-flex min-h-11 items-center text-sm">View runs preview</Link>
          </div>
          <EmptyState title="No research runs yet" detail="A run will appear here after you submit research preferences." />
        </section>
        <section className="panel p-5" aria-labelledby="overview-drafts">
          <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
            <h2 id="overview-drafts" className="flex items-center gap-2 text-lg font-semibold"><Mail className="size-5 text-accent" aria-hidden /> Gmail drafts</h2>
            <Link href="/drafts" className="text-link inline-flex min-h-11 items-center text-sm">View draft preview</Link>
          </div>
          <EmptyState title="No drafts yet" detail="Drafts follow your explicit professor selection. Sending stays in Gmail." />
        </section>
      </div>
    </WorkspacePage>
  );
}
