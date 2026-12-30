"use client";

import { useState, type ReactNode } from "react";
import { LazyMotion, MotionConfig, domAnimation, useReducedMotion } from "motion/react";
import * as m from "motion/react-m";
import { ArrowLeft, ArrowRight, BookOpenCheck, Check, FileUp, ListChecks, Mail, PenLine, RotateCcw, Search, UserRound } from "lucide-react";
import { Button } from "./ui/button";

const ease = [0.22, 1, 0.36, 1] as const;

export function JourneyMotion({ children }: { children: ReactNode }) {
  return (
    <MotionConfig reducedMotion="user" transition={{ duration: 0.44, ease }}>
      <LazyMotion features={domAnimation} strict>{children}</LazyMotion>
    </MotionConfig>
  );
}

// Server-rendered content stays readable before hydration or if scripts fail.
export function Reveal({ children, delay = 0 }: { children: ReactNode; delay?: number }) {
  const reduce = useReducedMotion();
  return (
    <m.div initial={false} whileInView={reduce ? undefined : { y: [16, 0], opacity: [0.72, 1] }}
      viewport={{ once: true, margin: "0px 0px -4% 0px" }} transition={{ duration: 0.62, delay, ease }}>
      {children}
    </m.div>
  );
}

export function Slide({ children }: { children: ReactNode }) {
  const reduce = useReducedMotion();
  return <m.div initial={reduce ? false : { opacity: 0.6, y: 9 }} animate={{ opacity: 1, y: 0 }}>{children}</m.div>;
}

const stages = [
  { icon: FileUp, label: "CV upload", title: "Start with your CV", body: "Use a text-based PDF or enter your details manually. This tour uses a fictional student’s CV.",
    heading: "Sample CV.pdf", lines: ["BS Computer Science", "Final project · Urdu text classification", "Research interest · Multilingual NLP"] },
  { icon: UserRound, label: "Profile", title: "Review your profile", body: "Correct the extracted details. Confirm your profile, then choose a degree, destination and topic.",
    heading: "Profile review", lines: ["Degree · BS Computer Science", "Interest · Multilingual NLP", "Preference · MS in South Korea"] },
  { icon: Search, label: "Discovery", title: "Find potential supervisors", body: "Look for professors working on similar problems. See which recent papers connect to your interests.",
    heading: "Professor Han · Example lab", lines: ["Language technology · South Korea", "Paper · Evaluating multilingual retrieval", "Overlap · Low-resource languages"] },
  { icon: BookOpenCheck, label: "Verification", title: "Check the evidence", body: "Compare the paper with the lab’s own notices. Keep funding, recruitment and contact details separate.",
    heading: "Source review", lines: ["Faculty directory · Contact listed", "Lab notice · MS inquiries welcome", "Student funding · Unconfirmed"] },
  { icon: ListChecks, label: "Selection", title: "Choose who to contact", body: "Only professors you select with a verified faculty email can enter the draft step.",
    heading: "Selected for outreach", lines: ["Professor Han · Example lab", "Contact · Verified in sample directory", "Topic · Multilingual retrieval"] },
  { icon: PenLine, label: "Writing", title: "Personalize your question", body: "AI connects a confirmed project to the professor’s paper. Check the claims and ask about any gaps.",
    heading: "MS supervision inquiry", lines: ["Dear Professor Han,", "Your paper on multilingual retrieval relates to my Urdu classification project. Are you considering MS students, and is funding available?"] },
  { icon: Mail, label: "Gmail draft", title: "Review before you send", body: "Edit and send the email yourself in Gmail. This example never connects to a mailbox.",
    heading: "Gmail · Draft preview", lines: ["To · Professor Han", "Subject · MS supervision inquiry", "Draft only · Nothing sent"] },
];

export function WorkflowDemo() {
  const [step, setStep] = useState(0);
  const active = stages[step];
  const last = step === stages.length - 1;
  const reduce = useReducedMotion();
  return (
    <div className="journey">
      <p className="mt-4 text-sm text-muted">Interactive tour · Illustrative data only</p>
      <div className="rail" role="group" aria-label="Choose a tour step">
        <div className="track" aria-hidden>
          <m.div initial={false} animate={{ scaleX: step / (stages.length - 1) }} transition={{ duration: reduce ? 0 : 0.5, ease }} />
        </div>
        {stages.map(({ icon: Icon, label }, index) => (
          <button key={label} type="button" aria-label={`Step ${index + 1} · ${label}`}
            aria-current={step === index ? "step" : undefined} onClick={() => setStep(index)}>
            <span className="node">{index < step ? <Check aria-hidden /> : <Icon aria-hidden />}</span>
            <span className="hidden md:block">{label}</span>
          </button>
        ))}
      </div>
      <div className="tour-panel">
        <div aria-live="polite" aria-atomic className="tour-content">
          <Slide key={step}>
            <p className="kicker">0{step + 1} / 07 · {active.label}</p>
            <h3 className="mt-3 text-2xl font-semibold tracking-tight sm:text-3xl">{active.title}</h3>
            <p className="mt-3 max-w-[44ch] leading-relaxed text-muted">{active.body}</p>
          </Slide>
          <div className="document">
            <Slide key={active.label}>
              <div className="flex items-center gap-3 border-b border-line pb-4 font-semibold">
                <active.icon className="shrink-0 text-accent" size={21} aria-hidden />{active.heading}
              </div>
              {active.lines.map(line => <p className="mt-3 text-sm leading-relaxed text-muted" key={line}>{line}</p>)}
            </Slide>
          </div>
        </div>
        <div className="tour-controls">
          <Button variant="outline" aria-label="Previous step" className="w-11 px-0" disabled={!step} onClick={() => setStep(step - 1)}><ArrowLeft aria-hidden /></Button>
          <Button onClick={() => setStep(last ? 0 : step + 1)}>
            {last ? <>Restart tour <RotateCcw aria-hidden /></> : <>Next step <ArrowRight aria-hidden /></>}
          </Button>
        </div>
      </div>
    </div>
  );
}
