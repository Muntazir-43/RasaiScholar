"use client";

import { request } from "@/lib/private-api";
import Link from "next/link";
import { ArrowRight, BookOpen, FileCheck2, LockKeyhole, Mail } from "lucide-react";
import { useState } from "react";
import { Button } from "./ui/button";

const stages = [
  { label: "Review your CV details", icon: FileCheck2 },
  { label: "Compare supervisors and sources", icon: BookOpen },
  { label: "Prepare a draft for Gmail", icon: Mail },
];

export function AccountAvailability({ title, expired }: { title: "Get started" | "Sign in"; expired?: boolean }) {
  const registration = title === "Get started";
  const [error, setError] = useState("");
  const [pending, setPending] = useState(false);
  const [consent, setConsent] = useState(registration);

  return (
    <main id="main-content" tabIndex={-1} className="container-page flex flex-1 items-center py-8 sm:py-12">
      <div className="panel mx-auto grid w-full max-w-[980px] overflow-hidden shadow-panel lg:grid-cols-[.88fr_1.12fr]">
        <aside className="relative isolate overflow-hidden bg-evergreen px-5 py-6 text-[#fafafa] sm:px-8 lg:p-10" aria-label="What the workspace helps you do">
          <div className="hero-grid pointer-events-none absolute inset-0 -z-10" aria-hidden />
          <span className="grid size-11 place-items-center rounded-control border border-white/25 bg-white/10 text-mint"><BookOpen size={21} aria-hidden /></span>
          <p className="mt-4 max-w-sm text-2xl leading-tight font-semibold tracking-tight lg:mt-8 lg:text-4xl">From academic profile to supervisor outreach</p>
          <ol className="mt-5 hidden gap-2 lg:grid">
            {stages.map(({ label, icon: Icon }) => (
              <li key={label} className="flex items-center gap-3 rounded-control border border-white/20 px-3 py-3 text-sm text-[#e4e4e7]">
                <Icon className="size-4 shrink-0 text-mint" aria-hidden />{label}
              </li>
            ))}
          </ol>
        </aside>
        <div className="p-5 sm:p-9 lg:p-10">
          <h1 className="text-3xl font-semibold tracking-[-.045em] sm:text-4xl">{title}</h1>
          {expired && <p role="status" className="mt-3 text-sm text-caution">We couldn’t verify your session. Please sign in again.</p>}
          <div className="mt-4 flex items-start gap-2 rounded-control bg-wash px-3 py-2.5 text-sm text-ink">
            <LockKeyhole className="mt-0.5 size-4 shrink-0 text-accent" aria-hidden />
            <p>Controlled development access. Use a test email and unique password. CV processing stays local.</p>
          </div>
          <form method="post" className="my-5 space-y-4" onSubmit={async event => {
            event.preventDefault();
            const data = new FormData(event.currentTarget);
            setPending(true);
            setError("");
            try {
              const result = await request<{deleting:boolean}>(registration ? "signup" : "signin", "", {
                email:data.get("email"), password:data.get("password"),
                adult:data.has("adult"), consent:data.has("consent"),
              });
              location.replace(result.deleting ? "/settings" : registration ? "/profile" : "/overview");
            } catch (reason) {
              const message = (reason as Error).message;
              setError(message);
              if (message.includes("age and consent")) setConsent(true);
              setPending(false);
            }
          }}>
            <label className="label block">Email address
              <input name="email" required type="email" maxLength={254} className="field mt-1.5" autoComplete="email" /></label>
            <label className="label block">Password
              <input name="password" required type="password" minLength={10} maxLength={72}
                className="field mt-1.5" autoComplete={registration ? "new-password" : "current-password"} /></label>
            <p className="text-xs text-muted">Use at least 10 characters and at most 72 UTF-8 bytes.</p>
            {consent && <>
              <label className="flex gap-3 text-sm"><input required name="adult" type="checkbox" className="mt-1 size-4 shrink-0 accent-primary"/>I confirm I am 18 or older.</label>
              <label className="flex gap-3 text-sm leading-relaxed"><input required name="consent" type="checkbox" className="mt-1 size-4 shrink-0 accent-primary"/>I agree to local processing and storage of my account and confirmed revisions until deletion. Raw CVs and unconfirmed edits are discarded. I can delete my data in Settings.</label>
            </>}
            {error && <p role="alert" className="text-sm text-danger">{error}</p>}
            <Button type="submit" disabled={pending} className="w-full">{pending ? "Please wait…" : registration ? "Create account" : "Sign in"}</Button>
          </form>
          <div className="mt-2 border-t border-line pt-4">
            <Button asChild variant="outline" className="w-full"><Link href="/preview">Try a sample CV <ArrowRight aria-hidden /></Link></Button>
            <p className="mt-4 text-center text-sm text-muted">
              {registration ? "Already have an account?" : "New to RasaiScholar?"}{" "}
              <Link className="text-link" href={registration ? "/sign-in" : "/get-started"}>{registration ? "Sign in" : "Create account"}</Link>
            </p>
          </div>
        </div>
      </div>
    </main>
  );
}
