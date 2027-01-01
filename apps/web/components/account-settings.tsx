"use client";

import { useEffect, useState } from "react";
import { LogOut, ShieldCheck } from "lucide-react";
import { request, sessionContext } from "@/lib/private-api";
import { Button } from "./ui/button";

type Info = { consented_at: string; deleting: boolean };
export function AccountSettings() {
  const [info, setInfo] = useState<Info>();
  const [busy, setBusy] = useState(false);
  const [context] = useState(() => typeof document !== "undefined" ? sessionContext() : "");
  const [error, setError] = useState("");
  useEffect(() => {
    request<Info>("account",context).then(setInfo).catch(reason => setError(reason.message));
  },[context]);

  async function submit(form?: FormData) {
    setBusy(true);
    setError("");
    try {
      await request(form ? "account" : "signout", context, form ? Object.fromEntries(form) : {});
      location.replace(form ? "/?deleted=1" : "/sign-in");
    } catch (reason) {
      setError((reason as Error).message);
      setBusy(false);
    }
  }
  return <section className="panel p-5" aria-labelledby="account-settings">
    <h2 id="account-settings" className="text-lg font-semibold">Account</h2>
    {info && <p className="mt-3 flex gap-2 text-sm text-muted">
      <ShieldCheck aria-hidden className="size-5 shrink-0 text-accent" />
      {info.deleting ? "Deletion pending. Retry below." :
        "Age and privacy consent recorded " + new Date(info.consented_at).toLocaleDateString() + "."}</p>}
    <Button variant="outline" disabled={busy||(!info&&!error)} className="mt-4" onClick={() => submit()}><LogOut aria-hidden />Sign out</Button>
    <details className="mt-6 border-t border-line pt-4">
      <summary className="min-h-11 cursor-pointer font-semibold text-danger">Delete account</summary>
      <p className="text-sm leading-relaxed text-muted">This permanently deletes your sign-in, consent and every profile revision. It cannot be undone. Drafts stored outside RasaiScholar remain yours.</p>
      <form method="post" className="mt-4 grid gap-4" onSubmit={event => {
        event.preventDefault();
        void submit(new FormData(event.currentTarget));
      }}>
        <label className="label">Current password<input className="field mt-1" type="password" autoComplete="current-password" name="password" required /></label>
        <label className="label">Type DELETE to confirm<input className="field mt-1" name="confirmation" required pattern="DELETE" autoComplete="off" /></label>
        <Button variant="outline" className="text-danger" type="submit" disabled={busy}>Permanently delete account</Button>
      </form>
    </details>
    {error && <p role="alert" className="mt-4 text-sm text-danger">{error}</p>}
  </section>;
}
