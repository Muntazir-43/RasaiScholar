"use client";

import { useRouter } from "next/navigation";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { ArrowRight, CheckCircle2, CircleDot, Clock3 } from "lucide-react";
import type { Accepted, Event, Events, History, Job } from "@/lib/profile-types";
import { request, sessionContext } from "@/lib/private-api";
import { Button } from "./ui/button";
import { EmptyState, StatusTag } from "./preview-patterns";
import { destinations } from "./discovery";
import { Shortlist } from "./shortlist";

const active=(job: Job)=>["running","queued"].includes(job.state);
const title=(job:Job)=>[job.objective.degree,destinations[job.objective.country],job.objective.term+" "+job.objective.year].join(" · ");
const stamp=(date:string)=>new Date(date).toLocaleString("en-GB",{dateStyle:"medium",timeStyle:"short"});
const readable=(s:string)=>s.replaceAll("_"," ").toLowerCase();
const reasons:Record<string,string>={
  INTERRUPTED:"An interrupted public request could not be confirmed. Its budget remains reserved.",
  IDENTITY_CONFLICT:"Some names differed for the same author ID. Those papers were excluded.",
  LIVE_DISABLED:"Live research is disabled.",
  UNAUTHORIZED:"The research workflow rejected the connection.",
  RATE_LIMIT:"The provider has limited requests. Review usage before retrying.",
  TIMEOUT:"The public source did not respond in time.",
  SOURCE_BLOCKED:"The source could not complete this request.",
  CLOCK_ERROR:"Could not verify the workflow clock. No lookup was attempted.",
  CONFIGURATION:"The live research connection is unavailable.",
  TIME_LIMIT:"The search reached its time limit.",
  BUDGET_STOP:"There was no budget for another check.",
  EVIDENCE_GAP:"Some affiliations or papers could not be checked.",
  WORKER_FAILED:"Processing stopped safely. Review the timeline before retrying.",
  RETRY_LIMIT:"The retry limit was reached. Some records may be incomplete.",
  SCHEMA_INVALID:"The tool returned an unsupported record.",
  TRANSIENT:"The worker will retry after a short delay.",
  DECISION_DENIED:"A proposed action was outside the permitted search.",
};

function Badge({job}:{job:Job}) {
  return <StatusTag kind={job.state==="completed"?"positive":active(job)?"neutral":"caution"}>{job.state}</StatusTag>;
}

export function ResearchActivity({id,match,view}:{id?:string;match?:string;view:"overview"|"runs"|"shortlist"}) {
  const [context]=useState(()=>typeof document==="undefined"?"":sessionContext());
  const [history,setHistory]=useState<History>();
  const [error,setError]=useState("");
  const [busy,setBusy]=useState(false);
  const compact=view==="overview";
  const list=view==="shortlist";
  useEffect(()=>{
    const controller=new AbortController();
    let timer: ReturnType<typeof setTimeout>;
    async function refresh(){
      if(controller.signal.aborted) return;
      if(document.hidden){timer=setTimeout(refresh,2000);return;}
      try {
        const data=await request<History>("runs?limit="+(compact?3:20),context,undefined,undefined,controller.signal);
        if(controller.signal.aborted) return;
        setHistory(data);setError("");
        if(data.items.some(active)) timer=setTimeout(refresh,2000);
      } catch (e) {
        if(!controller.signal.aborted){setError((e as Error).message);timer=setTimeout(refresh,10000);}
      }
    }
    void refresh();
    return ()=>{controller.abort();clearTimeout(timer);};
  },[context,compact]);

  const selected=id??history?.items[0]?.id;
  const href=list?"/shortlist":"/runs";
  const menu=<div className={compact?"":"panel p-5"}>
    <h2 className={compact?"text-sm font-medium text-muted":"text-lg font-semibold"}>
      {compact?"Research history":"Run history"}{history?" · "+history.total:""}</h2>
    {error&&<p role="alert" className="mt-2 text-sm text-danger">{error}</p>}
    {!history&&!error&&<p role="status" className="py-4 text-sm text-muted">Loading runs…</p>}
    {history?.total===0&&<EmptyState title="No research runs yet" detail="Choose study preferences and a research source."
      action={<Button variant="outline" asChild><Link href="/discover">Set preferences</Link></Button>}/>}
    {history?.items.map(row=><Link prefetch={false} key={row.id} href={href+"?id="+row.id}
      aria-current={!compact&&selected===row.id?"page":undefined}
      className="mt-2 block rounded-control border border-line p-3 text-sm hover:bg-wash aria-[current=page]:border-accent aria-[current=page]:bg-wash">
      <span className="block font-semibold">{title(row)}</span>
      <span className="mt-1 block text-xs text-muted">{row.mode==="live"?"OpenAlex · Live":"Fixture"} · {row.objective.topics.join(", ")}</span>
      <span className="mt-2 flex flex-wrap items-center justify-between gap-2 text-xs text-muted">
        {stamp(row.queued_at)}<Badge job={row}/></span>
    </Link>)}
    {history?.next_cursor&&<Button variant="outline" className="mt-4" disabled={busy} onClick={async()=>{
      setBusy(true);
      try{
        const next=await request<History>("runs?cursor="+history.next_cursor,context);
        setHistory({...next,items:[...history.items,...next.items]});
      }catch(e){setError((e as Error).message);}
      finally{setBusy(false);}
    }}>Older runs</Button>}
  </div>;
  if(compact||!selected) return menu;
  return <div className="grid items-start gap-5 xl:grid-cols-[minmax(0,1fr)_282px]">
    <div className="min-w-0">
      {list?<Shortlist key={selected} id={selected} match={match} context={context}/>:
        <Timeline key={selected} id={selected} context={context}/>}
    </div>
    {menu}
  </div>;
}

function Timeline({id,context}:{id:string;context:string}){
  const [job,setJob]=useState<Job>();
  const [events,setEvents]=useState<Event[]>([]);
  const [error,setError]=useState("");
  const [busy,setBusy]=useState(false);
  const [observed,setObserved]=useState(0);
  const [refresh,setRefresh]=useState(0);
  const router = useRouter();
  const commandKey=useRef("");
  useEffect(()=>{
    const controller=new AbortController();
    let timer:ReturnType<typeof setTimeout>;
    let cursor=0, wait=2000;
    const timeline:Event[]=[];
    async function poll(){
      if(document.hidden){timer=setTimeout(poll,2000);return;}
      try {
        const current=await request<Job>("runs/"+id,context,undefined,undefined,controller.signal);
        for (;;) {
          const page=await request<Events>(`runs/${id}/events?limit=50&after_seq=${cursor}`,context,undefined,undefined,controller.signal);
          timeline.push(...page.items.filter(entry=>entry.seq>cursor));
          cursor=page.next_seq;
          if(page.items.length<50) break;
        }
        if(controller.signal.aborted) return;
        setJob(current);setEvents([...timeline]);setObserved(Date.now());setError("");wait=2000;
        if(active(current)) timer=setTimeout(poll,wait);
      } catch(e) {
        if(controller.signal.aborted)return;
        setError((e as Error).message);
        wait=Math.min(10000,wait*2+Math.random()*250);
        timer=setTimeout(poll,wait);
      }
    }
    void poll();
    return ()=>{controller.abort();clearTimeout(timer);};
  },[id,context,refresh]);

  async function change(action:"cancel"|"retry"){
    setBusy(true);
    commandKey.current ||= crypto.randomUUID();
    try {
      const result=await request<Accepted>(`runs/${id}/${action}`,context,{},commandKey.current);
      commandKey.current="";
      if(action==="retry") router.push("/runs?id="+result.run_id);
      else setRefresh(n=>n+1);
    } catch(e){setError((e as Error).message);}
    finally{setBusy(false);}
  }
  const warning=error&&<p role="alert" className="text-sm text-danger">{error} Reconnecting…</p>;
  if(!job) return <section className="panel p-5">{warning||<p role="status">Loading activity…</p>}</section>;
  const elapsed=Math.max(0,((job.finished_at?Date.parse(job.finished_at):observed)-Date.parse(job.queued_at))/1000);
  return <div className="space-y-5">
    <section className="panel space-y-4 p-5 sm:p-6">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 className="text-xl font-semibold tracking-tight">{title(job)}</h2>
        <span role="status"><Badge job={job}/></span>
      </div>
      <p className="text-sm text-muted">{job.mode==="live"?"OpenAlex · Live":"Fixture · Fictional data"} · {job.objective.topics.join(", ")} · Profile revision {job.revision_number} · Funding {job.objective.funding}</p>
      <dl className="grid grid-cols-2 gap-4 rounded-control bg-wash p-4 sm:grid-cols-4">
        {Object.entries({"Screened":job.budget.screened+" / 20","Tool calls":job.budget.tools+" / 16",
          "Refinements":job.budget.refinements+" / 2","Elapsed":elapsed.toFixed(1)+" s"}).map(([label,value])=>
          <div key={label}><dt className="text-xs text-muted">{label}</dt><dd className="mt-1 font-semibold tabular-nums">{value}</dd></div>)}
      </dl>
      <p className="flex items-center gap-2 text-xs text-muted"><Clock3 size={16} aria-hidden/>
        Last checked {new Date(observed).toLocaleTimeString()} · {job.budget.retries} of 2 retries · 15 min limit</p>
      {job.mode==="live"&&<p className="text-sm leading-6 text-muted">
        {job.budget.dispatches} workflow reservations · {job.budget.external_requests} OpenAlex requests reserved · {job.budget.official_requests} official reads reserved · {job.budget.credits} reported credits · {job.budget.cache_hits} cache hits
      </p>}
      {job.error_code&&<p className="text-sm text-caution">{reasons[job.error_code]??readable(job.error_code)}</p>}
      {warning}
      <div className="flex flex-wrap gap-2">
        {active(job)&&<Button disabled={busy} variant="outline" onClick={()=>void change("cancel")}>Cancel run</Button>}
        {job.can_retry&&<Button disabled={busy} variant="outline" onClick={()=>void change("retry")}>Retry within budget</Button>}
        {["completed","partial"].includes(job.state)&&<Button asChild><Link prefetch={false} href={"/shortlist?id="+id}>View shortlist ({job.count})<ArrowRight aria-hidden/></Link></Button>}
        <Button asChild variant="ghost"><Link href="/discover">New search</Link></Button>
      </div>
    </section>
    <section className="panel p-5 sm:p-6">
      <h2 className="mb-4 text-lg font-semibold">Agent activity</h2>
      <ol className="divide-y divide-line">{events.map(row=>{
        const Icon=row.error_code?CircleDot:CheckCircle2;
        return <li key={row.seq} className="flex items-start gap-3 py-3 text-sm">
          <Icon aria-hidden className="mt-1 size-4 shrink-0 text-accent"/>
          <div className="min-w-0 flex-1">
            <div className="flex flex-wrap justify-between gap-2">
              <span className="font-semibold capitalize">{row.stage}</span>
              <span className="text-xs text-muted">{row.outcome} · {row.elapsed_ms} ms</span>
            </div>
            <p className="mt-1 text-xs leading-5 text-muted">{row.tool&&row.tool+" · "}{readable(row.purpose_code)}
              {row.error_code&&" · "+readable(row.error_code)}</p>
          </div>
        </li>;
      })}</ol>
    </section>
  </div>;
}
