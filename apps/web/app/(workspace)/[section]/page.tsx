import type { Metadata } from "next";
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

type Props = { params: Promise<{ section: string }> };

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

export default async function Page({ params }: Props) {
  const page = getSection((await params).section);
  if (!page) notFound();
  const session = await requireAccount();
  if (session.deleting && page.title !== "Settings") redirect("/settings");
  const { title, description, Component } = page;
  return <WorkspacePage current={title} description={description}><Component /></WorkspacePage>;
}
