"use client";

import { useState, type ReactNode } from "react";
import Link from "next/link";
import { ArrowUpRight, BadgeCheck, BookOpen, GraduationCap, ShieldQuestion } from "lucide-react";
import type { Job, Match, Matches, Scholarship, Selection } from "@/lib/profile-types";
import { request } from "@/lib/private-api";
import { Button } from "./ui/button";
import { StatusTag } from "./preview-patterns";
import { destinations } from "./discovery";

function Source({url,children}:{url:string;children:ReactNode}){
  return <a className="text-link inline-flex max-w-full items-center gap-1 py-2 wrap-anywhere" target="_blank"
    href={url} rel="noopener noreferrer">{children}<ArrowUpRight className="size-3.5 shrink-0" aria-hidden/></a>;
}

function Identity({row}:{row:Match}){
  const labels={professor:"Verified professor",author:"Publication author",conflict:"Identity conflict",
    stale:"Stale evidence",unavailable:"Source unavailable"};
  const verified=row.identity==="professor";
  const Icon=verified?BadgeCheck:ShieldQuestion;
  return <div className="flex flex-wrap items-center gap-2 text-xs font-medium">
    <StatusTag kind={verified?"positive":row.identity==="author"?"neutral":"caution"}>
      <span className="inline-flex items-center gap-1"><Icon className="size-3.5" aria-hidden/>{labels[row.identity]}</span>
    </StatusTag>
    <span className="text-muted">{row.contact==="verified"?"Official email verified":"Email unverified"}</span>
  </div>;
}

function Routes({rows}:{rows:Scholarship[]}){
  return <section className="panel space-y-3 p-5">
    <h3 className="flex items-center gap-2 font-semibold"><GraduationCap className="size-5 text-accent" aria-hidden/>Scholarship routes</h3>
    <p className="text-sm text-muted">Country planning only. Confirm your intake and eligibility with the sponsor. These awards do not establish a lab vacancy.</p>
    {rows.map(r=><details key={r.url} className="border-t border-line text-sm">
      <summary className="cursor-pointer py-4 font-semibold">{r.name} · {r.status}</summary>
      <dl className="space-y-3 leading-6">
        {Object.entries({"Funding":r.funding,"Eligibility":r.eligibility,"How to apply":r.method,
          "Letters":r.letter,"Intake":r.intake,"Deadline":r.deadline??"Unknown"}).map(([key,value])=>
          <div key={key}><dt className="text-xs font-medium text-muted">{key}</dt><dd>{value}</dd></div>)}
      </dl>
      <Source url={r.url}>{r.publisher} · Checked {r.checked}</Source>
    </details>)}
  </section>;
}

function Sources({row}:{row:Match}){
  const ev=row.evidence;
  return <section className="panel space-y-4 p-5 text-sm leading-6 wrap-anywhere">
    <h3 className="font-semibold">Identity and contact</h3>
    {ev?<div>
      <p>{ev.role} · {ev.publisher}</p>
      <p data-professional-contact={ev.email?"yes":"no"}>{ev.email??"Professional email unavailable"}</p>
      <p className="mt-3 rounded-control bg-wash p-3">{ev.snippet}</p>
      <p className="mt-2 text-xs text-muted">{ev.basis}</p>
      <Source url={ev.url}>Official profile · Checked {ev.checked_at.slice(0,10)}</Source>
    </div>:<p>OpenAlex reports an affiliation on a publication. A current faculty appointment has not been confirmed.</p>}
    <div className="flex flex-wrap gap-x-4">
      <Source url={"https://openalex.org/"+row.professor_id}>Author {row.professor_id}</Source>
      <Source url={"https://openalex.org/"+row.institution_id}>Institution</Source>
      <Source url={"https://openalex.org/"+row.source_work}>Source work</Source>
    </div>
    <p className="text-xs text-muted">OpenAlex · Checked {row.checked_at.slice(0,10)}</p>
    <h3 className="flex items-center gap-2 font-semibold"><BookOpen className="size-4" aria-hidden/>Recent publications</h3>
    {!row.papers.length&&<p>Recent evidence unavailable.</p>}
    <ol className="divide-y divide-line">{row.papers.map(p=><li className="py-3" key={p.work_id}>
      {p.work_id===row.supporting_work&&<p className="text-xs font-semibold text-accent">Supports research fit</p>}
      <Source url={"https://openalex.org/"+p.work_id}>{p.title}</Source>
      <p className="text-xs text-muted">{p.published} · {p.access} · {p.work_id}</p>
      {!!p.context?.length&&<p className="mt-1 text-xs leading-5 text-muted">Abstract terms · {p.context.join(", ")}</p>}
      {p.doi&&<Source url={p.doi}>DOI {p.doi.slice(16)}</Source>}
    </li>)}</ol>
  </section>;
}

export function VerifiedShortlist({job,records,detail,context}:{job:Job;records:Matches;detail?:Match;context:string}){
  const [filter,setFilter]=useState("all");
  const [order,setOrder]=useState("fit");
  const [chosen,setChosen]=useState(()=>records.items.filter(m=>m.selected).map(m=>m.id));
  const [busy,setBusy]=useState(false);
  const [error,setError]=useState("");
  const root="/shortlist?id="+job.id;
  const rows=records.items.filter(m=>filter==="all"||(filter==="verified"&&m.identity==="professor")||
    (filter==="eligible"&&!m.block_reason)||(filter==="selected"&&chosen.includes(m.id))||
    (filter==="recruiting"&&m.recruitment==="recruiting")||
    (filter==="opening"&&m.funding==="funded opening")||(filter==="grant"&&m.funding==="active grant")||
    (filter==="unverified"&&m.identity!=="professor"));
  if(order==="name")rows.sort((a,b)=>a.name.localeCompare(b.name));
  if(order==="verified")rows.sort((a,b)=>Number(b.identity==="professor")-Number(a.identity==="professor"));
  async function save(ids:string[]){
    setBusy(true);setError("");
    try{
      const updated=await request<Selection>("runs/"+job.id+"/selection",context,
        {revision_id:job.revision_id,match_ids:ids});
      setChosen(updated.match_ids);
    }catch(e){setError((e as Error).message);}
    finally{setBusy(false);}
  }
  const list=detail?[detail]:rows;
  const eligible=records.items.filter(m=>!m.block_reason).length;
  const verified=records.items.filter(m=>m.identity==="professor").length;
  return <div className="min-w-0 space-y-4">
    <section className="panel space-y-3 p-4 sm:p-5">
      <Link className="text-link inline-block py-2 text-sm" prefetch={false}
        href={detail?root:"/runs?id="+job.id}>{detail?"← Back to shortlist":"View activity"}</Link>
      <h2 className="text-lg font-semibold">{destinations[job.objective.country]} · {job.objective.topics.join(", ")}</h2>
      <p className="text-sm leading-6 text-muted"><strong className="text-accent">OpenAlex · Live discovery</strong> · Profile revision {job.revision_number}
        {job.state==="partial"&&" · Partial results"}</p>
      <p className="text-sm text-muted">Research fit uses topic alignment (65%) and confirmed experience (35%). Funding and recruitment are assessed separately.</p>
      {!detail&&<dl className="grid grid-cols-3 gap-2 border-y border-line py-3">
        {([["Leads",records.items.length],["Faculty verified",verified],["Can select",eligible]] as const)
          .map(([label,count])=><div key={label} className="flex flex-col-reverse gap-1">
            <dt className="text-xs text-muted">{label}</dt>
            <dd className="text-xl font-semibold tabular-nums">{count}</dd></div>)}
      </dl>}
      {!detail&&<div className="grid gap-3 sm:grid-cols-2">
        <label className="label">Filter leads<select className="field mt-1" value={filter} onChange={e=>setFilter(e.target.value)}>
          <option value="all">All leads</option><option value="verified">Verified professors</option>
          <option value="eligible">Eligible to select</option><option value="selected">Selected</option>
          <option value="unverified">Needs verification</option><option value="recruiting">Recruiting</option>
          <option value="opening">Funded opening</option><option value="grant">Active grant</option>
        </select></label>
        <label className="label">Order by<select className="field mt-1" value={order} onChange={e=>setOrder(e.target.value)}>
          <option value="fit">Research fit</option><option value="verified">Verified first</option><option value="name">Name</option>
        </select></label>
      </div>}
      <div className="flex flex-wrap items-center justify-between gap-2 border-t border-line pt-3 text-sm">
        <p role="status">{detail?"Lead details":rows.length+" of "+records.total+" leads"} · {chosen.length} of 5 selected{busy?" · Saving…":""}</p>
        {chosen.length>0&&<Button variant="outline" disabled={busy} onClick={()=>void save([])}>Clear selection</Button>}
      </div>
      {error&&<p role="alert" className="text-sm text-danger">{error}</p>}
      <p className="text-xs text-muted">Selections are saved to this run. Review each message before creating a draft.</p>
      {chosen.length>0&&!busy&&<Link href={"/drafts?id="+job.id} className="inline-flex min-h-11 items-center gap-2 rounded-control bg-primary px-4 text-sm font-semibold text-on-primary">Review outreach <ArrowUpRight className="size-4" aria-hidden/></Link>}
    </section>
    {!list.length&&<div className="panel space-y-3 p-5 text-sm" role="status">
      <p>{records.items.length?"No leads match this view.":"No results were returned for this search."}</p>
      {filter==="eligible"&&<p className="text-muted">Selection requires a verified role, an official email and recent research evidence.</p>}
      {records.items.length?<Button variant="outline" onClick={()=>setFilter("all")}>Show all leads</Button>:
        <Link className="text-link inline-block py-2" href="/discover">Adjust search preferences</Link>}
    </div>}
    {list.map(row=>{
      const checked=chosen.includes(row.id);
      const work=row.papers.find(p=>p.work_id===row.supporting_work);
      return <article key={row.id} className="panel space-y-3 p-4 wrap-anywhere sm:p-5">
        <Identity row={row}/>
        <div className="flex items-start justify-between gap-3">
          <div><h3 className="text-lg font-semibold tracking-tight">{row.name}</h3>
            <p className="text-sm text-muted">{row.institution}</p></div>
          <div className="shrink-0 text-right"><p className="text-xs text-muted">Research fit</p>
            <span className="text-xl font-semibold tabular-nums">{work?row.fit+" / 100":"Unrated"}</span></div>
        </div>
        <div className="rounded-control bg-wash px-3 py-2 text-sm leading-6">
          <p>{row.reason}</p>
          {work&&<><div className="mt-2 grid gap-2 sm:grid-cols-2">
              {([["Topic",row.topic_grade],["Experience",row.experience_grade]] as const).map(([name,value])=>
                <div key={name} className="text-xs text-muted">
                  <p className="mb-1 flex justify-between"><span>{name}</span><span className="tabular-nums">{value}/100</span></p>
                  <div aria-hidden className="h-1 overflow-hidden rounded-full bg-line"><div className="h-full bg-primary" style={{width:value+"%"}}/></div>
                </div>)}
            </div>
            <Source url={"https://openalex.org/"+work.work_id}>{work.title}</Source></>}
        </div>
        <dl className="grid grid-cols-2 gap-2 sm:grid-cols-3">
          {Object.entries({Funding:row.funding,Recruitment:row.recruitment,Eligibility:row.eligibility}).map(([k,v])=>
            <div key={k}><dt className="text-xs text-muted">{k}</dt><dd className="text-sm font-medium capitalize">{v}</dd></div>)}
        </dl>
        <div className="flex flex-wrap items-center justify-between gap-x-4 border-t border-line text-sm">
          <label className="flex min-h-11 items-center gap-2 font-medium">
            <input className="size-4 accent-[var(--accent)]" type="checkbox" aria-label={"Select "+row.name}
              checked={checked} disabled={busy||!!row.block_reason||(!checked&&chosen.length>=5)}
              onChange={()=>void save(checked?chosen.filter(x=>x!==row.id):[...chosen,row.id])}/>Select</label>
          {!detail&&<Link prefetch={false} className="text-link inline-flex min-h-11 items-center gap-1"
            href={root+"&match="+row.id}>View evidence <ArrowUpRight className="size-4" aria-hidden/></Link>}
        </div>
        {row.block_reason&&<p className="text-xs text-muted">{row.block_reason}</p>}
      </article>;
    })}
    {detail&&<Sources row={detail}/>}
    <Routes rows={records.routes.filter(r=>!detail||!r.institution_id||r.institution_id===detail.institution_id)}/>
  </div>;
}
