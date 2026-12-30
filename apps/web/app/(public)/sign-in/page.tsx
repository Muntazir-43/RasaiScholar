import { AccountAvailability } from "@/components/account-availability";

export const metadata = { title: "Sign in" };

export default async function Page({ searchParams }: { searchParams: Promise<{ expired?: string }> }) {
  return <AccountAvailability title="Sign in" expired={(await searchParams).expired === "1"} />;
}
