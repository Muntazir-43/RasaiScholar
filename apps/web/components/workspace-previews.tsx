"use client";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { ArrowRight, Check, ClipboardCheck, FileText, FileUp, LockKeyhole, Mail, Search } from "lucide-react";
import { Tabs } from "radix-ui";
import { Button } from "./ui/button";
import { DraftSample, EmptyState, EvidenceSummary, StatusTag } from "./preview-patterns";
import { ThemeSwitch } from "./theme-switch";

export function ProfilePreview() {
  const [step, setStep] = useState<"upload" | "review" | "confirmed">("upload");
  const heading = useRef<HTMLHeadingElement>(null);
  const focusNext = useRef(false);

  useEffect(() => {
    if (!focusNext.current) return;
    heading.current?.focus();
    focusNext.current = false;
  }, [step]);

  function goToStep(next: typeof step) {
    focusNext.current = true;
    setStep(next);
  }
  return (
    <div className="panel max-w-3xl p-5 sm:p-7">
      <div className="flex flex-wrap items-center gap-2 text-sm"><StatusTag kind={step === "upload" ? "positive" : "neutral"}>Choose a CV</StatusTag>
        <ArrowRight size={14} aria-hidden /><StatusTag kind={step !== "upload" ? "positive" : "neutral"}>Review profile</StatusTag></div>
      {step === "upload" && (
        <div className="mt-5 rounded-control border border-dashed border-control bg-canvas p-6 text-center">
          <FileUp size={27} aria-hidden className="mx-auto text-accent" />
          <h2 ref={heading} tabIndex={-1} className="mt-3 text-lg font-semibold">CV upload preview</h2>
          <p className="mx-auto mt-1 max-w-sm text-sm text-muted">A text-based PDF up to 5 MB will be supported. This preview opens a built-in example and accepts no files.</p>
          <Button className="mt-4" onClick={() => goToStep("review")}>Load sample CV <ArrowRight aria-hidden /></Button>
        </div>
      )}
      {step === "review" && (
        <div className="mt-5">
          <h2 ref={heading} tabIndex={-1} className="text-lg font-semibold">Review sample details</h2>
          <p className="mt-1 text-sm text-muted">Edits are temporary. Use example academic details only.</p>
          <div className="mt-4 grid gap-4 sm:grid-cols-2">
            <label className="label">Degree<input className="field mt-1.5" defaultValue="BS Computer Science" autoComplete="off" /></label>
            <label className="label">Research interest<input className="field mt-1.5" defaultValue="Multilingual NLP" autoComplete="off" /></label>
            <label className="label sm:col-span-2">Project experience<input className="field mt-1.5" defaultValue="Text classification project" autoComplete="off" /></label>
          </div>
          <div className="mt-5 flex flex-wrap gap-2">
            <Button onClick={() => goToStep("confirmed")}><ClipboardCheck aria-hidden /> Confirm sample profile</Button>
            <Button variant="outline" onClick={() => goToStep("upload")}>Reset example</Button>
          </div>
        </div>
      )}
      {step === "confirmed" && (
        <div className="mt-5 rounded-control bg-wash p-5" role="status">
          <h2 ref={heading} tabIndex={-1} className="flex items-center gap-2 font-semibold"><Check className="size-5 text-accent" aria-hidden /> Sample review complete</h2>
          <p className="mt-1 text-sm text-muted">Confirmation is demonstrated locally. No profile was saved.</p>
          <div className="mt-4 flex flex-wrap gap-2">
            <Button asChild><Link href="/discover">Preview discovery <ArrowRight aria-hidden /></Link></Button>
            <Button variant="outline" onClick={() => goToStep("upload")}>Restart example</Button>
          </div>
        </div>
      )}
    </div>
  );
}

export function DiscoverPreview() {
  const [country, setCountry] = useState("South Korea");
  const [degree, setDegree] = useState("MS");
  const [topic, setTopic] = useState("Multilingual NLP");
  const [review, setReview] = useState(false);
  return (
    <div className="grid gap-5 lg:grid-cols-[1.15fr_.85fr]">
      <section className="panel p-5 sm:p-6" aria-labelledby="discovery-preferences">
        <h2 id="discovery-preferences" className="text-lg font-semibold">Research preferences</h2>
        <div className="mt-4 grid gap-4 sm:grid-cols-2">
          <label className="label">Country
            <select className="field mt-1.5" value={country} onChange={e => {setCountry(e.target.value); setReview(false);}}>
              {["China", "South Korea", "Japan"].map(choice => <option key={choice}>{choice}</option>)}
            </select>
          </label>
          <label className="label">Degree
            <select className="field mt-1.5" value={degree} onChange={e => {setDegree(e.target.value); setReview(false);}}>
              <option>MS</option><option>PhD</option>
            </select>
          </label>
          <label className="label sm:col-span-2">Research topic
            <select className="field mt-1.5" value={topic} onChange={e => {setTopic(e.target.value); setReview(false);}}>
              <option>Multilingual NLP</option><option>Computer vision</option><option>Human–computer interaction</option>
            </select>
          </label>
        </div>
        <Button className="mt-5" onClick={() => setReview(true)}><Search aria-hidden /> Review preferences</Button>
      </section>
      <section className="panel p-5 sm:p-6" aria-labelledby="search-review">
        <h2 id="search-review" className="mb-4 text-lg font-semibold">Search review</h2>
        {review ? (
          <div className="rounded-control bg-wash p-4" role="status">
            <p className="text-sm font-semibold">{degree} · {country}</p><p className="mt-1 text-sm text-muted">{topic}</p>
            <p className="mt-3 text-sm text-muted">These preferences stay in this preview. The shortlist example uses a fixed sample.</p>
            <Button asChild variant="outline" className="mt-4"><Link href="/shortlist">View sample shortlist <ArrowRight aria-hidden /></Link></Button>
          </div>
        ) : <EmptyState title="Review your objective" detail="Choose a destination, degree and topic. Review the example before opening the shortlist preview." />}
      </section>
    </div>
  );
}

const runStates = ["Sample", "Empty", "Loading", "Error"] as const;

export function RunsPreview() {
  return (
    <section className="panel max-w-3xl p-5 sm:p-6" aria-labelledby="run-states">
      <h2 id="run-states" className="text-lg font-semibold">Research status patterns</h2>
      <p className="mt-1 text-sm text-muted">Choose a UI state to preview. No public sources are queried.</p>
      <Tabs.Root defaultValue="Sample" className="mt-4">
        <Tabs.List aria-label="Run preview states" className="flex flex-wrap gap-1 rounded-control bg-canvas p-1">
          {runStates.map(state => <Tabs.Trigger value={state} key={state}
            className="min-h-11 rounded-md px-3 text-sm font-semibold text-muted hover:text-ink data-[state=active]:bg-surface data-[state=active]:text-ink data-[state=active]:shadow-sm">{state}</Tabs.Trigger>)}
        </Tabs.List>
        <div className="mt-4">
          <Tabs.Content value="Sample">
            <ul className="divide-y divide-line rounded-control border border-line">
              {[["Preferences confirmed", "Country, degree and topic recorded"], ["Source review", "Research and recruitment evidence shown independently"], ["Shortlist preparation", "Save selected candidates for later review"]].map(([title, detail]) => (
                <li key={title} className="flex items-start gap-3 p-3">
                  <FileText className="mt-0.5 size-4 shrink-0 text-accent" aria-hidden />
                  <div><p className="text-sm font-semibold">{title}</p><p className="mt-0.5 text-sm text-muted">{detail}</p></div>
                </li>
              ))}
            </ul>
          </Tabs.Content>
          <Tabs.Content value="Empty"><EmptyState title="No runs yet" detail="New research runs would appear here." action={<Button asChild variant="outline"><Link href="/discover">Preview discovery</Link></Button>} /></Tabs.Content>
          <Tabs.Content value="Loading"><div className="space-y-3 rounded-control border border-line p-4" role="status"><p className="text-sm font-semibold">Loading example</p>
            <div className="h-3 w-3/4 rounded bg-wash motion-safe:animate-pulse" aria-hidden />
            <div className="h-3 w-1/2 rounded bg-wash motion-safe:animate-pulse" aria-hidden />
          </div></Tabs.Content>
          <Tabs.Content value="Error"><EmptyState error title="Source temporarily unavailable" detail="Example error state. Existing source evidence remains visible in the shortlist." action={<Button asChild variant="outline"><Link href="/shortlist">View shortlist example</Link></Button>} /></Tabs.Content>
        </div>
      </Tabs.Root>
    </section>
  );
}

export function ShortlistPreview() {
  const [selected, setSelected] = useState(false);
  return (
    <div className="max-w-3xl space-y-4">
      <section className="panel p-5 sm:p-6" aria-labelledby="example-match">
        <h2 id="example-match" className="mb-4 text-lg font-semibold">Example match</h2>
        <EvidenceSummary />
        <label className="mt-3 flex min-h-11 items-center gap-2 rounded-control bg-canvas px-3 text-sm font-semibold">
          <input type="checkbox" checked={selected} onChange={e => setSelected(e.target.checked)} className="size-4 shrink-0 accent-primary" />
          Select for practice
        </label>
        <p className="mt-2 text-xs leading-relaxed text-muted">Live drafts require verified contact information. This checkbox opens a separate fictional draft example.</p>
      </section>
      <div aria-live="polite" className="flex flex-wrap items-center gap-3">
        {selected ? <Button asChild><Link href="/drafts">Open draft example <ArrowRight aria-hidden /></Link></Button> :
          <p className="text-sm text-muted">Select the sample to preview the outreach step.</p>}
      </div>
    </div>
  );
}

export function DraftsPreview() {
  return (
    <div className="grid gap-5 lg:grid-cols-[1.15fr_.85fr]">
      <section className="panel p-5 sm:p-6" aria-labelledby="draft-content">
        <h2 id="draft-content" className="mb-4 text-lg font-semibold">Personalized outreach</h2>
        <DraftSample />
      </section>
      <section className="panel p-5 sm:p-6" aria-labelledby="draft-mailbox">
        <h2 id="draft-mailbox" className="text-lg font-semibold">Gmail drafts</h2>
        <p className="mt-2 flex gap-2 text-sm text-muted"><Mail className="mt-0.5 size-4 shrink-0 text-accent" aria-hidden /> Gmail connection is unavailable in this preview.</p>
        <Button disabled variant="outline" className="mt-4">Connect Gmail</Button>
        <p className="mt-4 text-sm text-muted">With a connected account, a validated email will be saved as a draft for your review.</p>
      </section>
    </div>
  );
}

export function SettingsPreview() {
  return (
    <div className="grid max-w-4xl gap-5 lg:grid-cols-2">
      <section className="panel p-5" aria-labelledby="appearance">
        <h2 id="appearance" className="text-lg font-semibold">Appearance</h2>
        <p className="mt-1 text-sm text-muted">Your theme preference is saved in this browser.</p>
        <div className="mt-4"><ThemeSwitch labeled /></div>
      </section>
      <section className="panel p-5" aria-labelledby="account-settings">
        <h2 id="account-settings" className="text-lg font-semibold">Account</h2>
        <p className="mt-2 flex gap-2 text-sm text-muted"><LockKeyhole className="mt-0.5 size-4 shrink-0 text-accent" aria-hidden /> Account settings are unavailable in this preview.</p>
        <Button asChild variant="outline" className="mt-4"><Link href="/sign-in">View sign-in preview</Link></Button>
      </section>
    </div>
  );
}
