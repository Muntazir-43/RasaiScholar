export const workspaceNavigation = [
  { label: "Overview", href: "/overview" },
  { label: "Discover", href: "/discover" },
  { label: "Runs", href: "/runs" },
  { label: "Shortlist", href: "/shortlist" },
  { label: "Drafts", href: "/drafts" },
  { label: "Profile", href: "/profile" },
  { label: "Settings", href: "/settings" },
] as const;

export type WorkspacePage = typeof workspaceNavigation[number]["label"];
