"use client";

import Link from "next/link";
import { ArrowRight, BookOpen, FileCheck2, LockKeyhole, Mail } from "lucide-react";
import { useState } from "react";
import { Button } from "./ui/button";

const stages = [
  { label: "Review your CV details", icon: FileCheck2 },
  { label: "Compare supervisors and sources", icon: BookOpen },
  { label: "Prepare a draft for Gmail", icon: Mail },
];

export function AccountAvailability({ title }: { title: "Get started" | "Sign in" }) {
  const registration = title === "Get started";
  const [showValidation, setShowValidation] = useState(false);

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
          <div className="mt-4 flex items-start gap-2 rounded-control bg-wash px-3 py-2.5 text-sm text-ink">
            <LockKeyhole className="mt-0.5 size-4 shrink-0 text-accent" aria-hidden />
            <p>Account preview. These fields are disabled while authentication is unavailable.</p>
          </div>
          <fieldset disabled className="mt-5 space-y-4">
            <legend className="sr-only">{registration ? "Example registration fields" : "Example sign-in fields"}</legend>
            {registration && (
              <div><label htmlFor="preview-name" className="label">Full name</label>
                <input id="preview-name" className="field mt-1.5" placeholder="Sample Student" autoComplete="off" /></div>
            )}
            <div><label htmlFor="preview-email" className="label">Email address</label>
              <input id="preview-email" type="email" className="field mt-1.5" placeholder="student@example.invalid"
                autoComplete="off" aria-invalid={showValidation || undefined}
                aria-describedby={showValidation ? "validation-email" : undefined} />
              {showValidation && <p id="validation-email" role="status" className="mt-1.5 text-sm text-danger">Example validation: Enter a valid email address.</p>}
            </div>
            <div><label htmlFor="preview-password" className="label">Password</label>
              <input id="preview-password" type="password" className="field mt-1.5" placeholder="••••••••" autoComplete="off" /></div>
            {registration && <label className="flex items-start gap-2 text-sm text-muted"><input type="checkbox" className="mt-1 accent-primary" /> I confirm I am 18 or older.</label>}
            <Button disabled className="w-full">{registration ? "Create account" : "Sign in"}</Button>
          </fieldset>
          <Button variant="ghost" className="mt-2 px-0 text-accent hover:bg-transparent hover:underline" aria-pressed={showValidation}
            onClick={() => setShowValidation(!showValidation)}>{showValidation ? "Hide validation example" : "Show validation example"}</Button>
          <div className="mt-2 border-t border-line pt-4">
            <Button asChild variant="outline" className="w-full"><Link href="/overview">Explore the workspace <ArrowRight aria-hidden /></Link></Button>
            <p className="mt-4 text-center text-sm text-muted">
              {registration ? "Already have an account?" : "New to RasaiScholar?"}{" "}
              <Link className="text-link" href={registration ? "/sign-in" : "/get-started"}>{registration ? "Sign-in preview" : "Registration preview"}</Link>
            </p>
          </div>
        </div>
      </div>
    </main>
  );
}
