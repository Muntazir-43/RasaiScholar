"use client";

import { BookOpen, FileText, Mail, ChevronRight } from "lucide-react";
import { Tabs } from "radix-ui";
import { DraftSample, EvidenceSummary, ProfileSample } from "./preview-patterns";
import { Slide } from "./workflow-demo";

const features = [
  { value: "profile", label: "Profile", title: "Your confirmed experience", detail: "Review what came from your CV. Correct gaps before you use a project as evidence.", icon: FileText, panel: ProfileSample },
  { value: "research", label: "Research", title: "Papers, openings and funding", detail: "Read the work behind a match. A relevant paper alone can’t tell you whether a lab is hiring.", icon: BookOpen, panel: EvidenceSummary },
  { value: "draft", label: "Draft", title: "An email with a reason to write", detail: "Connect one of your projects to a specific paper and ask a question the professor can answer.", icon: Mail, panel: DraftSample },
];

export function FeatureShowcase() {
  return (
    <Tabs.Root defaultValue="research" orientation="vertical" className="features">
      <Tabs.List aria-label="Explore the workflow">
        {features.map(({ value, label, title, detail, icon: Icon }) => (
          <Tabs.Trigger key={value} value={value} className="feature">
            <Icon size={21} className="mt-1 text-accent" aria-hidden />
            <span><span className="sr-only">{label} · </span><span className="font-semibold">{title}</span>
              <span className="mt-1.5 block text-sm leading-relaxed text-muted">{detail}</span></span>
            <ChevronRight aria-hidden className="mt-1 size-5" />
          </Tabs.Trigger>
        ))}
      </Tabs.List>
      <div className="example">
        <p className="mb-4 text-center text-xs font-medium text-muted">Workspace preview · Illustrative data</p>
        {features.map(({value, panel: Panel}) => (
          <Tabs.Content value={value} key={value}>
            <Slide><div className="panel p-4 shadow-panel sm:p-6"><Panel /></div></Slide>
          </Tabs.Content>
        ))}
      </div>
    </Tabs.Root>
  );
}
