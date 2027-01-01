import type { Metadata } from "next";
import { DraftWorkspace } from "@/components/draft-workspace";
import { Discovery } from "@/components/discovery";
import { ResearchActivity } from "@/components/research-activity";
import { requireAccount } from "@/lib/server-session";
import { ProfileEditor } from "@/components/profile-editor";
import { notFound, redirect } from "next/navigation";
import { WorkspacePage } from "@/components/workspace-page";
import { DiscoverPreview, DraftsPreview, RunsPreview, SettingsPreview, ShortlistPreview } from "@/components/workspace-previews";

const sections = {
  discover: { title: "Discover", description: "Set the objective you would use to look for supervisors.", Component: DiscoverPreview },
  runs: { title: "Runs", description: "See how research stages and source issues will appear.", Component: RunsPreview },
  shortlist: { title: "Shortlist", description: "Compare research fit, funding, recruitment and contact evidence.", Component: ShortlistPreview },
  drafts: { title: "Drafts", description: "Review what a personalized supervisor inquiry could look like.", Component: DraftsPreview },
  profile: { title: "Profile", description: "Confirm the details you want to use for research.", Component: ProfileEditor },
  settings: { title: "Settings", description: "Manage your appearance, session and account privacy.", Component: SettingsPreview },
} as const;

type Props = { searchParams: Promise<{id?:string;match?:string;sample?:string}>; params: Promise<{ section: string }> };

function getSection(section: string) {
  return Object.hasOwn(sections, section) ? sections[section as keyof typeof sections] : null;
}

export const dynamicParams = false;

export function generateStaticParams() {
  return Object.keys(sections).map(section => ({ section }));
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const page = getSection((await params).section);
  return page ? { title: page.title } : {};
}

export default async function Page({ params, searchParams }: Props) {
  const page = getSection((await params).section);
  if (!page) notFound();
  const session = await requireAccount();
  if (session.deleting && page.title !== "Settings") redirect("/settings");
  const { title, description, Component } = page;
  const query = await searchParams;
  const valid = (value?:string) => typeof value==="string" && /^[a-f0-9-]{36}$/.test(value) ? value : undefined;
  if (query.sample!=="1") {
    if (title==="Drafts") return <WorkspacePage current={title} description="Review an inquiry, check its sources and save it to your Gmail drafts.">
      <DraftWorkspace runId={valid(query.id)} />
    </WorkspacePage>;
    if (title==="Discover") return <WorkspacePage current={title} description="Choose where and what you want to study." fixture>
      <Discovery />
    </WorkspacePage>;
    if (title==="Runs"||title==="Shortlist") {
      const view=title==="Runs"?"runs":"shortlist";
      const id=valid(query.id), match=valid(query.match);
      return <WorkspacePage current={title} fixture description={view==="runs"
        ?"Review saved progress, decisions and resource limits."
        :"Review authors, institutions and publication evidence."}>
        <ResearchActivity key={[view,id,match].join("-")} view={view} id={id} match={match}/>
      </WorkspacePage>;
    }
  }
  return <WorkspacePage sample={title==="Drafts"&&query.sample==="1"} current={title} description={description}><Component /></WorkspacePage>;
}
