import { ProfilePreview } from "@/components/workspace-previews";

export default function Preview() {
  return <main id="main-content" className="container-page py-10">
    <h1 className="mb-2 text-3xl font-semibold tracking-tight">Profile preview</h1>
    <p className="mb-6 text-muted">Try a fictional CV before signing up. Nothing is saved.</p>
    <ProfilePreview />
  </main>;
}
