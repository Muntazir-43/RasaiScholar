"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowLeft, ArrowUpRight, BookOpen } from "lucide-react";
import { request } from "@/lib/private-api";
import type { Match, Matches, Job } from "@/lib/profile-types";
import { Button } from "./ui/button";
import { EmptyState, StatusTag } from "./preview-patterns";
import { destinations } from "./discovery";

export function Shortlist({id,match,context}:{id:string;match?:string;context:string}){
  const [data,setData]=useState<{job:Job;records:Matches;detail?:Match}>();
  const [error,setError]=useState("");
  const [filter,setFilter]=useState("all");
  const [order,setOrder]=useState("desc");
  const root="runs/"+id;
  useEffect(()=>{
    const controller=new AbortController();
    const read=<T,>(path:string)=>request<T>(path,context,undefined,undefined,controller.signal);
    Promise.all([read<Job>(root),read<Matches>(root+"/matches"),match?read<Match>(root+"/matches/"+match):undefined])
      .then(([job,records,detail])=>{if(!controller.signal.aborted)setData({job,records,detail});})
      .catch(e=>{if(!controller.signal.aborted)setError(e.message);});
    return ()=>controller.abort();
  },[context,root,match]);
  const back=<Link prefetch={false} className="text-link inline-flex min-h-11 items-center gap-2 text-sm" href={"/shortlist?id="+id}>
    <ArrowLeft size={16} aria-hidden/>Back to shortlist</Link>;
  if(error)return <section className="panel p-5"><p role="alert">{error}</p>{match&&back}</section>;
  if(!data)return <p role="status" className="panel p-5">Loading the shortlist…</p>;
  const {job,records,detail}=data;
  const live=job.mode==="live";
  const rows=records.items.filter(m=>filter==="all"||
    (filter==="contact"&&m.contact==="fixture verified")||
    (filter==="recruiting"&&m.recruitment==="recruiting")||
    (filter==="grant"&&m.funding==="active grant"));
  if(live)rows.sort((a,b)=>b.papers.length-a.papers.length);
  if(order==="asc")rows.reverse();
  const run=<Link className="text-link inline-flex min-h-11 items-center gap-2 text-sm" href={"/runs?id="+id}>View activity <ArrowUpRight size={16} aria-hidden/></Link>;
  if(!["completed","partial"].includes(job.state))return <section className="panel p-5">
    <p>This run is {job.state}. No shortlist is available yet.</p>{run}</section>;
  if(match)return <section className="panel p-5 sm:p-7">{back}
    {detail?.id===match?<Details row={detail}/>:<p role="status">Loading record…</p>}</section>;
  return <div className="space-y-4">
    <section className="panel p-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-lg font-semibold">{destinations[job.objective.country]} · {job.objective.degree} · {job.objective.term} {job.objective.year}</h2>
        {run}
      </div>
      {live?<p className="text-sm leading-6 text-muted"><strong className="text-accent">OpenAlex · Live discovery</strong> · {job.objective.topics.join(", ")} · Profile revision {job.revision_number}. {job.state==="partial"&&"Partial results. "}These are publication authors. Faculty roles, openings and contacts remain unverified.</p>:<p className="text-sm leading-6 text-muted">Fictional faculty and papers · Profile revision {job.revision_number} · {job.objective.topics.join(", ")}.
        {job.state==="partial"&&" Some checks were incomplete."} Scores reflect research fit only. A grant does not establish an opening.</p>}
      <div className="mt-4 grid gap-4 sm:grid-cols-2">
        {!live&&<label className="label">Evidence filter<select className="field mt-1" value={filter} onChange={e=>setFilter(e.target.value)}>
          <option value="all">All matches</option><option value="contact">Fixture contact checked</option>
          <option value="recruiting">Recruiting</option><option value="grant">Active grant</option>
        </select></label>}
        <label className="label">{live?"Order by papers":"Order by fit"}<select className="field mt-1" value={order} onChange={e=>setOrder(e.target.value)}>
          <option value="desc">Highest first</option><option value="asc">Lowest first</option>
        </select></label>
      </div>
      <p role="status" className="mt-4 text-sm font-medium">{rows.length} of {records.total} {live?"author leads":"matches"}</p>
    </section>
    {!rows.length&&<EmptyState title="No matching records" detail="Try another filter or change the topics in Discover."/>}
    {rows.map(row=><article className="panel space-y-4 p-5" key={row.id}>
      <Heading row={row}/>
      <p className="text-sm">{row.reason}</p>
      {live?<p className="text-sm text-muted">OpenAlex · {row.professor_id} · Role unverified</p>:<Evidence row={row}/>}
      <Link prefetch={false} className="text-link inline-flex min-h-11 items-center gap-2 text-sm"
        href={`/shortlist?id=${id}&match=${row.id}`}>View {row.name} <ArrowUpRight size={16} aria-hidden/></Link>
    </article>)}
  </div>;
}

function Heading({row}:{row:Match}) {
  return <div className="flex flex-wrap items-center justify-between gap-3">
    <div className="min-w-0 wrap-anywhere"><h3 className="text-xl font-semibold tracking-tight">{row.name}</h3>
      <p className="text-sm text-muted">{row.institution} · {row.topic}</p></div>
    <div className="rounded-control bg-wash px-4 py-2 text-accent">
      {row.institution_id?<p className="text-sm font-semibold">{row.papers.length} recent {row.papers.length===1?"paper":"papers"}</p>:<><p className="text-xs font-semibold">Research fit</p>
      <span className="text-2xl font-semibold">{row.fit}</span><span className="text-sm"> / 100</span></>}
    </div>
  </div>;
}

function Evidence({row}:{row:Match}){
  return <dl className="grid grid-cols-2 gap-4 border-y border-line py-4 text-sm sm:grid-cols-4">
    {Object.entries({Funding:row.funding,Recruitment:row.recruitment,Eligibility:row.eligibility,
      Contact:row.contact}).map(([name,value])=><div key={name}><dt className="text-xs text-muted">{name}</dt>
      <dd className="mt-1 font-medium capitalize">{value}</dd></div>)}
  </dl>;
}

function Source({id,children}:{id:string;children:React.ReactNode}) {
  return <a className="text-link inline-flex min-h-11 items-center gap-1 wrap-anywhere" rel="noopener noreferrer"
    target="_blank" href={"https://openalex.org/"+id}>{children}<ArrowUpRight className="size-4 shrink-0" aria-hidden/></a>;
}

function Details({row}:{row:Match}){
  if(row.institution_id && row.source_work)return <div className="mt-3 space-y-5 wrap-anywhere">
    <h2 className="text-sm font-semibold text-accent">OpenAlex · Author lead</h2>
    <Heading row={row}/>
    <div className="rounded-control bg-wash p-4 text-sm leading-6">
      <p>Affiliation reported on a published work. A current position has not been verified.</p>
      <div className="flex flex-wrap gap-x-5">
        <Source id={row.professor_id}>Author {row.professor_id}</Source>
        <Source id={row.institution_id}>Institution {row.institution_id}</Source>
        <Source id={row.source_work}>Source work</Source>
      </div>
      <p className="text-xs text-muted">Checked {new Date(row.checked_at).toLocaleString()} · OpenAlex</p>
    </div>
    <h3 className="flex items-center gap-2 font-semibold"><BookOpen className="size-4" aria-hidden/>Recent publications</h3>
    {!row.papers.length&&<p className="text-sm text-muted">No qualifying papers were returned for this author and institution.</p>}
    <ol className="divide-y divide-line">{row.papers.map(p=><li className="py-3 text-sm leading-6" key={p.work_id}>
      <Source id={p.work_id}>{p.title}</Source>
      <p className="text-xs leading-5 text-muted">{p.published} · {p.access} · {p.work_id}</p>
      {p.doi&&<a href={p.doi} target="_blank" rel="noopener noreferrer" className="text-link inline-block min-h-11 py-3">DOI {p.doi.slice(16)}</a>}
    </li>)}</ol>
    <Evidence row={row}/>
    <p className="text-sm text-muted">Contact and eligibility have not been checked. Outreach is unavailable.</p>
    <Button disabled variant="outline">Select for outreach</Button>
  </div>;
  return <div className="mt-3 space-y-5">
    <h2 className="text-sm font-semibold text-accent">Fictional professor · Fixture record</h2>
    <Heading row={row}/>
    <div className="rounded-control bg-wash p-4 text-sm leading-relaxed">
      <p className="font-semibold">{row.reason}</p>
      Topic alignment {row.topic_grade} × 65% + experience {row.experience_grade} × 35%, rounded to {row.fit}.
      This is a research fit score, not an admission estimate.
    </div>
    <Evidence row={row}/>
    <h3 className="flex items-center gap-2 font-semibold"><BookOpen className="size-4 text-accent" aria-hidden/>Sample publications</h3>
    {row.papers.length===0&&<p>No qualifying publication was available.</p>}
    {row.papers.map(p=><div key={p.work_id} className="text-sm"><p>{p.title}</p>
      <p className="mt-1 text-muted">{p.published} · {p.access} · {p.work_id}</p></div>)}
    <p className="text-xs text-muted">{row.source} · Checked locally {new Date(row.checked_at).toLocaleDateString()}</p>
    <div className="border-t border-line pt-4">
      <StatusTag kind="caution">Outreach unavailable</StatusTag>
      <p className="mt-2 text-sm leading-6 text-muted">{row.block_reason&&row.block_reason+". "}This record is fictional.
        No official contact, scholarship route or deadline has been verified. Gmail is disconnected.</p>
      <Button disabled className="mt-4">Select for outreach</Button>
    </div>
  </div>;
}
