"use client";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { ArrowUpRight, BookOpen, Check, FilePenLine, Mail, RefreshCw, ShieldCheck } from "lucide-react";
import { Button } from "./ui/button";
import { request, sessionContext } from "@/lib/private-api";
import type { Connection, Review, Job, History, OutreachStatus, AcceptedOutreach } from "@/lib/profile-types";

function useContextId(){
  const [context]=useState(()=>typeof document==="undefined"?"":sessionContext());
  return context;
}
function navigate(url:string,host:string){
  if(new URL(url).origin!=="https://"+host)throw Error("Check your Gmail connection.");
  window.location.assign(url);
}

export function Mailbox({onChange,workspace=false}:{onChange?:(box:Connection)=>void;workspace?:boolean}){
  const context=useContextId();
  const [box,setBox]=useState<Connection>();
  const [error,setError]=useState("");
  const [busy,setBusy]=useState(false);
  useEffect(()=>{
    let active=true;
    request<Connection>("oauth/gmail",context).then(b=>{
      if(active){setBox(b);onChange?.(b);
        if(new URLSearchParams(location.search).get("gmail")==="failed")setError("Connection wasn’t completed. Check the Google account and try again.");}
    }).catch(e=>{if(active)setError(e.message);});
    return ()=>{active=false;};
  },[context,onChange]);
  async function change(){
    setBusy(true);setError("");
    try{
      if(box?.version){
        const next=await request<Connection>("oauth/gmail",context,{});
        setBox(next);onChange?.(next);
      }else{
        if(location.origin!=="http://127.0.0.1:3000")throw Error("Use the approved local OAuth address on port 3000.");
        const result=await request<{url:string}>("oauth/gmail/start",context,{return_to:workspace?"drafts":"settings"});
        navigate(result.url,"accounts.google.com");
      }
    }catch(e){setError((e as Error).message);}
    finally{setBusy(false);}
  }
  return <section className="panel space-y-3 p-5 text-sm leading-6">
    <h2 className="flex items-center gap-2 text-lg font-semibold"><Mail aria-hidden className="size-5 text-accent"/>Gmail connection</h2>
    <p className="font-semibold wrap-anywhere">{box?.label??(box?"No mailbox connected":"Checking connection…")}</p>
    {box?.reason==="REVOCATION_PENDING"&&<p>Access disabled. Retry disconnect before reconnecting.</p>}
    <p className="text-muted">Connect a Google test account separately from sign-in. Google’s compose permission includes sending. RasaiScholar only creates drafts.</p>
    {box?.available?<Button variant={box.version?"outline":"default"} disabled={busy} onClick={change}>
      {box.version?"Disconnect Gmail":"Connect Gmail"}</Button>:box&&<p className="rounded-control bg-wash p-3">Gmail is disabled on this stack.</p>}
    {error&&<p role="alert" className="text-danger">{error}</p>}
    <p className="text-xs text-muted">Disconnecting or deleting your account leaves existing Gmail drafts in your control.</p>
  </section>;
}

function ReviewCard({row,update,regenerate,disabled}:{row:Review;update:(change:Partial<Review>)=>void;regenerate:()=>void;disabled:boolean}){
  const count=row.body.trim().split(/\s+/).length;
  return <article className="panel min-w-0 space-y-4 p-4 sm:p-6">
    <div className="flex flex-wrap items-center justify-between gap-2">
      <h3 className="text-lg font-semibold wrap-anywhere">{row.professor}</h3>
      <Button variant="outline" onClick={regenerate} disabled={disabled||row.regenerated}><RefreshCw aria-hidden/>{row.regenerated?"Regenerated":"Regenerate once"}</Button>
    </div>
    <p className="text-sm wrap-anywhere"><span className="mr-3 text-muted">To</span>{row.recipient}</p>
    <div className="rounded-control bg-wash p-4 text-sm leading-6">
      <p className="flex items-center gap-2 font-semibold"><BookOpen className="size-4" aria-hidden/>Research connection</p>
      <a href={"https://openalex.org/"+row.source} className="text-link wrap-anywhere" target="_blank" rel="noreferrer">{row.paper} ↗</a>
      <p className="mt-1 text-muted">Shared topic · {row.basis} · {row.method}</p>
    </div>
    <label className="label">Subject
      <select className="field mt-1 w-full min-w-0" disabled={disabled} value={row.subject} onChange={e=>update({subject:e.target.value})}>
        {row.alternates.map(value=><option key={value}>{value}</option>)}
      </select>
    </label>
    <label className="label">Message
      <textarea disabled={disabled} className="field mt-1 min-h-96 resize-y py-3 text-sm leading-6 font-normal" maxLength={2500}
        value={row.body} onChange={e=>update({body:e.target.value})}/>
    </label>
    <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-muted">
      <span>{count} words · Target 120–200</span>
      <Button variant="ghost" disabled={disabled} onClick={()=>{
        const i=row.signoffs.findIndex(line=>row.body.includes(line));
        if(i!==-1)update({body:row.body.replace(row.signoffs[i],row.signoffs[1-i])});
      }}>Change closing</Button>
    </div>
    <p className="text-xs leading-5 text-muted">Edit spacing, subject or closing here. Changes to checked claims require a new review. Make further edits and attach your CV manually in Gmail.</p>
  </article>;
}

export function DraftWorkspace({runId}:{runId?:string}){
  const context=useContextId();
  const [box,setBox]=useState<Connection>();
  const [run,setRun]=useState<Job>();
  const [reviews,setReviews]=useState<Review[]>([]);
  const [history,setHistory]=useState<OutreachStatus[]>([]);
  const [error,setError]=useState("");
  const [approved,setApproved]=useState(false);
  const [busy,setBusy]=useState(false);
  const [version,refresh]=useState(0);
  const key=useRef("");
  const lock=useRef(false);
  const active=history.some(j=>["queued","running"].includes(j.state));
  useEffect(()=>{
    let mounted=true;
    if(runId)request<Job>("runs/"+runId,context).then(j=>{if(mounted)setRun(j);}).catch(e=>setError(e.message));
    const poll=async()=>{
      try{
        const list=await request<History>("outreach?limit=10",context);
        const jobs=await Promise.all(list.items.filter(j=>j.mode==="live").map(j=>request<OutreachStatus>("outreach/"+j.id,context)));
        if(mounted)setHistory(jobs);
      }catch(e){if(mounted)setError((e as Error).message);}
    };
    void poll();
    const timer=active?setInterval(poll,3000):undefined;
    return ()=>{mounted=false;clearInterval(timer);};
  },[context,runId,active,version]);

  async function act(fn:()=>Promise<void>){
    if(lock.current)return;
    lock.current=true;setBusy(true);setError("");
    try{await fn();}catch(e){setError((e as Error).message);}
    finally{lock.current=false;setBusy(false);}
  }
  function edit(next:Review[]){
    setApproved(false);key.current="";setReviews(next);
  }
  function prepare(regenerate?:string){
    return act(async()=>{
      if(!run)return;
      const result=await request<Review[]>("reviews/"+run.id,context,{revision_id:run.revision_id,regenerate});
      edit(result);
    });
  }
  function save(){
    return act(async()=>{
      if(!run||!approved||!box?.connected)return;
      key.current ||= crypto.randomUUID();
      await request<AcceptedOutreach>("outreach",context,{
        run_id:run.id,revision_id:run.revision_id,match_ids:reviews.map(r=>r.match_id),
        approvals:reviews.map(r=>({review_id:r.id,subject:r.subject,body:r.body})),
        approved:true,connection_version:box.version,destination:box.target,
      },key.current);
      edit([]);refresh(v=>v+1);
    });
  }
  const test=box?.target==="self";
  return <div className="grid min-w-0 items-start gap-5 lg:grid-cols-[minmax(0,1fr)_310px]">
    <div className="min-w-0 space-y-4">
      <section className="panel space-y-3 p-5 text-sm leading-6">
        <h2 className="flex items-center gap-2 text-lg font-semibold"><FilePenLine className="size-5 text-accent" aria-hidden/>Outreach review</h2>
        {run?<><p>Profile revision {run.revision_number} · {run.objective.topics.join(", ")} · {run.objective.degree}</p>
          <p className="text-muted">Use the verified contacts saved on this run. An inquiry asks about supervision and funding without assuming a vacancy.</p>
          <div className="flex flex-wrap items-center gap-4">
            <Button disabled={busy||!box?.available} onClick={()=>prepare()}>{reviews.length?"Restore checked copy":"Prepare review"}</Button>
            <Link className="text-link" href={"/shortlist?id="+run.id}>Back to shortlist</Link>
          </div></>:<><p className="text-muted">Choose a verified professor from your saved shortlist, then open Review outreach. You can check the email before creating a draft.</p>
          <Button asChild variant="outline"><Link href="/shortlist">Open shortlist <ArrowUpRight aria-hidden/></Link></Button></>}
        {test&&<p className="rounded-control bg-wash p-3 font-medium">Controlled test · One draft addressed only to your connected mailbox. No professor will receive it.</p>}
        {box?.target==="off"&&<p>Gmail writes are disabled.</p>}
      </section>
      {reviews.map(r=><ReviewCard key={r.id} row={r} disabled={busy} regenerate={()=>prepare(r.match_id)}
        update={change=>edit(reviews.map(x=>x.id===r.id?{...x,...change}:x))}/>)}
      {reviews.length>0&&<section className="panel space-y-4 p-5 text-sm leading-6">
        <p className="flex items-center gap-2 font-semibold"><ShieldCheck className="size-5 text-accent" aria-hidden/>Final check</p>
        <label className="flex items-start gap-3"><input type="checkbox" className="mt-1 size-4 shrink-0 accent-[var(--accent)]" checked={approved}
          onChange={e=>setApproved(e.target.checked)} disabled={busy||!box?.connected}/>
          I reviewed every recipient, source and message. I approve saving {reviews.length} unsent {reviews.length===1?"draft":"drafts"} in {box?.label??"my connected mailbox"}.</label>
        {!box?.connected&&<p>Connect Gmail, then return to this run to approve the checked copy.</p>}
        <Button disabled={!approved||busy||!box?.connected||box.target==="off"||reviews.length>box.remaining||(test&&reviews.length!==1)} onClick={save}>
          <Check aria-hidden/>{test?"Create self-addressed test draft":"Save to Gmail drafts"}</Button>
      </section>}
      {error&&<p role="alert" className="panel p-4 text-sm text-danger">{error}</p>}
      <section aria-live="polite" className="panel space-y-4 p-5 text-sm leading-6">
        <h2 className="text-lg font-semibold">Draft activity</h2>
        {!history.length&&<p className="text-muted">No live draft requests yet.</p>}
        {history.map(j=><div key={j.id} className="space-y-3 border-t border-line pt-3">
          <p className="text-xs text-muted">{new Date(j.queued_at).toLocaleString()} · Revision {j.revision_number}</p>
          {j.items.map(i=><div key={i.id} className="space-y-1 wrap-anywhere">
            <p className="font-semibold">{i.professor} · {i.state==="created"?"Draft created":i.state.replaceAll("_"," ")}</p>
            <p>{i.mailbox}</p>
            {i.state==="reconciliation_required"&&<p>Creation is uncertain. Check Gmail manually. Another write is blocked.</p>}
            {i.state==="blocked"&&<p>Check your selection and reconnect Gmail if needed. No write was authorized.</p>}
            {i.version===box?.version&&box?.connected&&["created","reconciliation_required"].includes(i.state)&&
              <Button variant="outline" disabled={busy} onClick={()=>act(async()=>{
                const link=await request<{url:string}>("oauth/gmail/open",context,{version:i.version});
                navigate(link.url,"mail.google.com");
              })}>Open Gmail <ArrowUpRight aria-hidden/></Button>}
          </div>)}
          {["queued","running"].includes(j.state)&&!j.items.some(i=>i.state==="writing")&&
          <Button variant="outline" disabled={busy} onClick={()=>act(async()=>{
            await request("outreach/"+j.id+"/cancel",context,{},crypto.randomUUID());refresh(v=>v+1);
          })}>Cancel pending drafts</Button>}
        </div>)}
      </section>
    </div>
    <aside className="min-w-0 space-y-4">
      <Mailbox key={version} onChange={setBox} workspace/>
      <section className="panel space-y-2 p-5 text-sm leading-6">
        <h2 className="font-semibold">Daily allowance</h2>
        <p className="text-2xl font-semibold tabular-nums">{box?.available?box.remaining:"–"} of 5 left</p>
        <p className="text-muted">Resets at midnight in Pakistan. Reserved and uncertain drafts count toward this limit.</p>
      </section>
    </aside>
  </div>;
}
