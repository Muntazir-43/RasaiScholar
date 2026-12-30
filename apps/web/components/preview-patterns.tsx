import type { ReactNode } from "react";
import { BookOpen, CircleAlert, FileText, Mail, ShieldCheck } from "lucide-react";
import { cn } from "@/lib/utils";

export function StatusTag({ children, kind = "neutral" }: {
  children: ReactNode;
  kind?: "neutral" | "positive" | "caution";
}) {
  return <span className={cn(
    "inline-flex max-w-full items-center rounded-md px-2 py-1 text-xs font-semibold leading-4",
    kind === "positive" ? "bg-wash text-accent" :
      kind === "caution" ? "bg-canvas text-caution" : "bg-canvas text-muted",
  )}>{children}</span>;
}

export function SourceRow({ type, detail }: { type: string; detail: string }) {
  return (
    <div className="flex items-start gap-3 border-t border-line py-3">
      <BookOpen aria-hidden className="mt-0.5 size-4 shrink-0 text-accent" />
      <div className="min-w-0"><p className="text-sm font-semibold">{type}</p><p className="mt-0.5 text-sm text-muted">{detail}</p></div>
    </div>
  );
}

export function EvidenceSummary({ compact = false }: { compact?: boolean }) {
  return (
    <div className="min-w-0">
      <div className="mb-4 flex flex-wrap items-start justify-between gap-2">
        <div><p className="text-base font-semibold">Multilingual language models</p>
          <p className="mt-0.5 text-sm text-muted">Example research group · South Korea</p></div>
        {!compact && <StatusTag>Sample record</StatusTag>}
      </div>
      <dl className="grid grid-cols-2 gap-x-3 gap-y-3 rounded-control bg-canvas p-3 text-sm">
        <div><dt className="text-xs text-muted">Research fit</dt><dd className="mt-0.5 font-semibold text-accent">Topic overlap</dd></div>
        <div><dt className="text-xs text-muted">Funding</dt><dd className="mt-0.5 font-semibold text-caution">Unconfirmed</dd></div>
        <div><dt className="text-xs text-muted">Recruitment</dt><dd className="mt-0.5 font-semibold">Needs checking</dd></div>
        <div><dt className="text-xs text-muted">Contact</dt><dd className="mt-0.5 font-semibold">Needs verification</dd></div>
      </dl>
      <div className="mt-4">
        <SourceRow type="Recent publication" detail="Example: evaluation for multilingual retrieval" />
        {!compact && <SourceRow type="Official faculty page" detail="Example source type for affiliation, contact and recruitment." />}
      </div>
    </div>
  );
}

export function ProfileSample() {
  return (
    <div>
      <div className="mb-4 flex items-center gap-3">
        <span className="grid size-10 shrink-0 place-items-center rounded-control bg-wash text-accent"><FileText size={19} aria-hidden /></span>
        <div><p className="text-sm font-semibold">CV review</p><p className="text-xs text-muted">Sample academic profile</p></div>
      </div>
      <dl className="divide-y divide-line border-y border-line text-sm">
        <div className="flex flex-wrap justify-between gap-1 py-3"><dt className="text-muted">Education</dt><dd className="font-medium">BS Computer Science</dd></div>
        <div className="flex flex-wrap justify-between gap-1 py-3"><dt className="text-muted">Interest</dt><dd className="font-medium">Multilingual NLP</dd></div>
        <div className="flex flex-wrap justify-between gap-1 py-3"><dt className="text-muted">Experience</dt><dd className="font-medium">Text classification project</dd></div>
      </dl>
      <p className="mt-4 flex gap-2 text-sm text-muted"><ShieldCheck className="mt-0.5 size-4 shrink-0 text-accent" aria-hidden /> Confirm each detail before research starts.</p>
    </div>
  );
}

export function DraftSample({ compact = false }: { compact?: boolean }) {
  return (
    <div className="min-w-0">
      <div className="flex items-center justify-between gap-2">
        <span className="inline-flex items-center gap-2 text-sm font-semibold"><Mail size={17} aria-hidden /> Example email</span>
        <StatusTag>Preview only</StatusTag>
      </div>
      <div className="mt-4 rounded-control border border-line bg-canvas p-3 text-sm">
        <p className="font-semibold">MS supervision inquiry · multilingual NLP</p>
        <p className="mt-3 leading-relaxed text-muted">Dear Professor, I’m interested in your lab’s work on evaluating multilingual retrieval. My text classification project introduced me to similar challenges in Urdu datasets.</p>
        {!compact && <p className="mt-3 leading-relaxed text-muted">Are you considering MS students for your next intake? I’d appreciate any guidance on supervision and funding routes.</p>}
      </div>
      <p className="mt-3 text-sm text-muted">Review and send manually from your own Gmail account.</p>
    </div>
  );
}

export function EmptyState({ title, detail, action, error = false }: {
  title: string; detail: string; action?: ReactNode; error?: boolean;
}) {
  const Icon = error ? CircleAlert : FileText;
  return (
    <div className="rounded-control border border-dashed border-control bg-canvas px-4 py-8 text-center" role={error ? "alert" : undefined}>
      <Icon className={cn("mx-auto mb-3", error ? "text-danger" : "text-accent")} aria-hidden size={23} />
      <p className="font-semibold">{title}</p>
      <p className="mx-auto mt-1 max-w-md text-sm text-muted">{detail}</p>
      {action && <div className="mt-4">{action}</div>}
    </div>
  );
}
