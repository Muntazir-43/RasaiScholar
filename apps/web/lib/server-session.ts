import { cookies } from "next/headers";
import { redirect } from "next/navigation";

export const api = "http://127.0.0.1:8000";
export const auth = "http://127.0.0.1:9999";

export function localFetch(url: string, init: RequestInit = {}) {
  return fetch(url, { ...init, cache: "no-store", redirect: "error", signal: AbortSignal.timeout(16000) });
}

export async function requireAccount() {
  const jar = await cookies();
  const access = jar.get("rs-access")?.value;
  if (!access && !jar.has("rs-refresh")) redirect("/sign-in");
  if (!access) redirect("/renew");
  const verify = () => localFetch(api + "/account", { headers: { Authorization: "Bearer " + access } })
    .catch(() => null);
  let response = await verify();
  // A transient local outage can interrupt a protected navigation. Retry only this
  // idempotent read, never a rejected credential, rate limit or mutation.
  if (!response || response.status === 503) {
    await new Promise(resolve => setTimeout(resolve, 250));
    response = await verify();
  }
  if (response?.status === 401 && jar.has("rs-refresh")) redirect("/renew");
  if (!response?.ok) redirect("/sign-in?expired=1");
  const account = await response.json();
  if (!account.consent_version) redirect("/sign-in?consent=1");
  return { confirmed: !!account.current_revision_id, deleting: !!account.deleting };
}
