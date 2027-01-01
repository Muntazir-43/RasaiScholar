import { workspaceRead } from "@/lib/workspace-read";
import { NextRequest, NextResponse } from "next/server";
import { api, auth, localFetch } from "@/lib/server-session";

type Session = { access_token: string; refresh_token: string; expires_in: number };
type Route = { params: Promise<{ path: string[] }> };
const access = "rs-access", refresh = "rs-refresh";
const headers = { "Cache-Control": "private, no-store", "Referrer-Policy": "no-referrer" };
const error = (code: string, status = 400) => NextResponse.json({error:{code}}, {status, headers});

function withSession(result: NextResponse, session: Session | null, fresh = false) {
  const opts = { httpOnly: true, secure: process.env.RS_SECURE_COOKIE === "1",
    sameSite: "lax" as const, path: "/" };
  if (session) {
    result.cookies.set(access, session.access_token, {...opts, maxAge: session.expires_in});
    result.cookies.set(refresh, session.refresh_token, opts);
    if (fresh) result.cookies.set("rs-context", crypto.randomUUID(), {...opts, httpOnly:false});
  } else {
    for (const name of [access,refresh,"rs-context"]) result.cookies.delete(name);
  }
  return result;
}

async function exchange(endpoint: string, data: object): Promise<Session | null> {
  const res = await localFetch(auth + endpoint, {
    method: "POST", body: JSON.stringify(data), headers: {"Content-Type":"application/json"},
  });
  if (res.status === 429) throw new Error("RATE_LIMIT");
  if (res.status >= 500) throw new Error("UNAVAILABLE");
  if (!res.ok) return null;
  const result = await res.json();
  return result.access_token && result.refresh_token ? result : null;
}

async function limitedBody(req: NextRequest, max: number) {
  const stream = req.body?.getReader();
  if (!stream) return new ArrayBuffer(0);
  let size = 0;
  const chunks: Uint8Array[] = [];
  while (true) {
    const { value, done } = await stream.read();
    if (done) break;
    size += value.length;
    if (size > max) { await stream.cancel(); return null; }
    chunks.push(value);
  }
  const bytes = new Uint8Array(size);
  let offset = 0;
  for (const chunk of chunks) { bytes.set(chunk, offset); offset += chunk.length; }
  return bytes.buffer;
}

async function route(req: NextRequest, context: Route) {
  const path = (await context.params).path.join("/");
  const method = req.method;
  const login = method === "POST" && ["signup","signin"].includes(path);
  const upload = path === "profile/extract";
  const contextId = req.cookies.get("rs-context")?.value;
  if (method !== "GET") {
    // Next's internal URL can use localhost even for a 127.0.0.1 listener.
    // Require the exact incoming Host and allow only a loopback origin.
    const origin = "http://" + req.headers.get("host");
    if (req.headers.get("origin") !== origin || req.headers.get("x-rs-request") !== "1"
        || !/^https?:\/\/(127\.0\.0\.1|localhost)(:\d+)?$/.test(origin)) return error("BAD_ORIGIN",403);
  }
  const callback=path==="oauth/gmail/callback" && method==="GET" && req.headers.get("host")==="127.0.0.1:3000";
  if (!login && !callback && (!contextId || req.headers.get("x-rs-context") !== contextId)) return error("INVALID_SESSION",401);
  const body = method === "GET" ? undefined : await limitedBody(req, upload ? 5008192 : 65536);
  if (body === null) return error("TOO_LARGE",413);

  if (login) {
    const input = JSON.parse(new TextDecoder().decode(body));
    if (typeof input.email !== "string" || typeof input.password !== "string"
        || input.email.length > 254 || input.password.length < 10 || input.password.length > 128
        || new TextEncoder().encode(input.password).length > 72) return error("INVALID_INPUT",422);
    if (path === "signup" && (input.adult !== true || input.consent !== true)) return error("CONSENT_REQUIRED",403);
    const session = await exchange(path === "signup" ? "/signup" : "/token?grant_type=password",
      {email:input.email.trim(),password:input.password});
    if (!session) return error(path === "signup" ? "SIGNUP_FAILED" : "INVALID_CREDENTIALS",401);
    const consent = input.adult === true && input.consent === true;
    const response = await localFetch(api + (consent ? "/account/consent" : "/account"), {
      method:consent ? "POST" : "GET",
      headers: {Authorization:"Bearer " + session.access_token, "Content-Type":"application/json"},
      body:consent ? JSON.stringify({adult:true,consent:true,version:"privacy-v1"}) : undefined,
    });
    if (!response.ok) return error("UNAVAILABLE",503);
    const account = await response.json();
    if (!account.consent_version) return error("CONSENT_REQUIRED",403);
    return withSession(NextResponse.json({deleting:account.deleting}, {headers}), session, true);
  }

  let token = req.cookies.get(access)?.value;
  const renewal = req.cookies.get(refresh)?.value;
  let updated: Session | null = null;
  const renew = async () => {
    updated = renewal ? await exchange("/token?grant_type=refresh_token", {refresh_token:renewal}) : null;
    return updated?.access_token;
  };
  if (!token || path === "renew") token = await renew();
  if (!token) return withSession(error("INVALID_SESSION",401), null);
  if (path === "renew" && method === "POST") {
    const checked = await localFetch(api + "/account", {headers:{Authorization:"Bearer " + token}});
    if (!checked.ok) return withSession(error("INVALID_SESSION",401), null);
    return withSession(NextResponse.json({ok:true},{headers}),updated);
  }
  if (path === "signout" && method === "POST") {
    const result = await localFetch(auth + "/logout?scope=local", {method,headers:{Authorization:"Bearer " + token}});
    return withSession(result.ok ? NextResponse.json({ok:true},{headers}) : error("SIGNOUT_FAILED",503),null);
  }
  if(callback){
    // Top-level OAuth navigation has no custom CSRF header. The API consumes
    // one-time state bound to this same verified GoTrue session and owner.
    const dest="http://127.0.0.1:3000";
    const query=new URLSearchParams();
    for(const field of ["state","code"]){
      const values=req.nextUrl.searchParams.getAll(field);
      if(values.length===1 && values[0].length<=2048)query.set(field,values[0]);
    }
    const res=contextId? await fetch(api+"/oauth/gmail/callback?"+query,{
      headers:{Authorization:"Bearer "+token},redirect:"manual",cache:"no-store",
      signal:AbortSignal.timeout(30000)
    }).catch(()=>null):null;
    const back=res?.headers.get("location")??"";
    const result=NextResponse.redirect(dest+(res?.status===303 && /^\/(drafts|settings)\?gmail=(connected|failed)$/.test(back)?back:"/drafts?gmail=failed"),{status:303,headers});
    return updated?withSession(result,updated):result;
  }
  const id = "[a-f0-9-]{36}";
  const reads = new RegExp(`^(?:preferences|oauth/gmail|runs/config|runs(?:/${id}(?:/events|/matches(?:/${id})?)?)?|outreach(?:/${id})?)$`);
  const writes = new RegExp(`^(?:runs|outreach)(?:/${id}/(?:cancel|retry))?$`);
  const allowed = method === "GET" ? reads.test(path) || /^(account|profile|profile\/revisions(\/[a-f0-9-]{36})?)$/.test(path)
    : method === "POST" ? writes.test(path) || new RegExp(`^reviews/${id}$`).test(path) || ["profile/confirm","profile/extract","oauth/gmail/start","oauth/gmail/open"].includes(path)
    : method === "PUT" ? path === "preferences" || new RegExp(`^runs/${id}/selection$`).test(path)
    : method === "DELETE" && ["account","oauth/gmail"].includes(path);
  if (!allowed) return error("NOT_FOUND",404);
  const query = new URLSearchParams();
  for (const field of ["before","after_seq","cursor","limit","funding","contact","eligibility","recruitment","order"]) {
    const value = req.nextUrl.searchParams.get(field);
    if (value && value.length <= 64) query.set(field,value);
  }
  const url = api + "/" + path + (query.size ? "?" + query : "");
  const forward = (value:string) => localFetch(url, { method, body,
    headers:{Authorization:"Bearer " + value, "Content-Type":req.headers.get("content-type") ?? "",
      "Idempotency-Key":req.headers.get("idempotency-key") ?? ""} });
  const initialToken = token;
  let response = await workspaceRead(method, () => forward(initialToken), reason => {
    if (process.env.RS_LOCAL_AUTH_TESTS === "1") console.warn("Workspace read retry", reason);
  });
  if (response.status === 401 && !updated) {
    token = await renew();
    if (token) response = await forward(token);
  }
  if (response.status === 401) return withSession(error("INVALID_SESSION",401), null);
  const result = new NextResponse(await response.arrayBuffer(), {status:response.status,
    headers:{...headers,"Content-Type":"application/json",...(response.status===429?{"Retry-After":"60"}:{})}});
  const location = response.headers.get("location");
  if (location && /^\/(runs|outreach)\/[a-f0-9-]{36}$/.test(location)) result.headers.set("Location","/api"+location);
  if (method === "DELETE" && path==="account" && response.ok) return withSession(result,null);
  return updated ? withSession(result,updated) : result;
}

async function handle(req: NextRequest, context: Route) {
  try { return await route(req,context); }
  catch (err) {
    if (err instanceof SyntaxError) return error("INVALID_INPUT",422);
    if (err instanceof Error && err.message === "RATE_LIMIT") return error("RATE_LIMIT",429);
    return error("UNAVAILABLE",503);
  }
}

export { handle as GET, handle as POST, handle as PUT, handle as DELETE };
