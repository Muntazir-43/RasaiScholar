"use client";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { Check, FileUp, History, Plus, ShieldCheck } from "lucide-react";
import { request, sessionContext } from "@/lib/private-api";
import type { Education, Facts, Proposal, Revision, Summary } from "@/lib/profile-types";
import { Button } from "./ui/button";

const education = {degree:"Degree",field:"Field of study",institution:"Institution",
  graduation:"Graduation year or date",grade:"Grade or CGPA",scale:"Original scale"};
const identity = {name:"Full name",email:"Contact email",country:"Country"};
const groups = {
  skills:"Technical skills", experience:"Roles and internships with dates", projects:"Projects",
  interests:"Research interests", thesis:"Thesis", publications:"Publications and DOIs",
  awards:"Awards", certifications:"Certifications", competitions:"Competitions",
  links:"Professional links (HTTPS without parameters)",
};
const keys = <T extends object>(record:T) => Object.keys(record) as (keyof T & string)[];
const blank = (): Education => ({degree:null,field:null,institution:null,graduation:null,grade:null,scale:null});
const empty = (): Facts => ({name:null,email:null,country:null,education:[blank()],skills:[],experience:[],
  projects:[],interests:[],thesis:[],publications:[],awards:[],certifications:[],competitions:[],links:[]});
const date = (s:string) => new Date(s).toLocaleDateString("en-GB",{year:"numeric",month:"short",day:"numeric"});

function ReviewForm({ draft, current, save, busy }: {
  draft: Proposal; current: Revision | null; busy:boolean;
  save:(facts:Facts, origins:Record<string,string>,key:string)=>Promise<void>;
}) {
  const initial = draft.facts;
  const [rows,setRows] = useState(initial.education.length ? initial.education : [blank()]);
  const [reviewed,setReviewed] = useState(false);
  const [changes,setChanges] = useState<Record<string,boolean>>({});
  const key = useRef("");
  function changed() { setReviewed(false); key.current = ""; }
  function hint(field:string, value:unknown) {
    if (field in changes) return changes[field] ? null : <span className="text-xs font-normal text-muted">Missing</span>;
    if (draft.uncertain.includes(field)) return <span className="text-xs text-caution">Check value</span>;
    if (!value) return <span className="text-xs font-normal text-muted">Missing</span>;
  }
  function collect(form:HTMLFormElement) {
    const data = new FormData(form);
    const facts = empty();
    const origins: Record<string,string> = {};
    function read(path:string, original?:string|null) {
      const value = String(data.get(path) ?? "").trim();
      if (value) origins[path] = value === original
        ? current?.facts === initial ? current.provenance[path] ?? "manual" : "local"
        : original ? "corrected" : "manual";
      return value || null;
    }
    for (const field of keys(identity)) facts[field] = read(field,initial[field]);
    facts.education = rows.map((row,index) => {
      const item = blank();
      for (const field of keys(education)) {
        item[field] = read(`education.${index}.${field}`,initial.education[index]?.[field]);
      }
      return item;
    });
    for (const field of keys(groups)) {
      const value = read(field,initial[field].join("\n"));
      facts[field] = value?.split(/\r?\n/).map(x=>x.trim()).filter(Boolean) ?? [];
    }
    key.current ||= crypto.randomUUID();
    void save(facts,origins,key.current);
  }
  return <form method="post" autoComplete="off" className="space-y-5" onInput={event=>{
    const target=event.target;
    if ((target instanceof HTMLInputElement || target instanceof HTMLTextAreaElement) && target.name) {
      setChanges({...changes,[target.name]:!!target.value.trim()});
    }
  }} onSubmit={event=>{
    event.preventDefault();
    if (reviewed) collect(event.currentTarget);
  }}>
    <section className="panel space-y-5 p-5 sm:p-7">
      <div><h2 className="text-xl font-semibold tracking-tight">Review your details</h2>
        <p className="mt-1 text-sm text-muted">Check each proposal against your CV. Leave unknown details blank. A degree is required.</p>
        {draft.warnings.map(w => <p className="mt-2 text-sm text-caution" key={w}>{w}</p>)}</div>
      <fieldset className="grid gap-4 sm:grid-cols-2" onChange={changed} disabled={busy}>
        <legend className="mb-3 font-semibold">Personal details</legend>
        {keys(identity).map(field=><label key={field} className="label">{identity[field]} {hint(field,initial[field])}
          <input type={field==="email"?"email":"text"} maxLength={180} name={field} defaultValue={initial[field]??""} className="field mt-1" /></label>)}
      </fieldset>
      {rows.map((row,index)=><fieldset key={index} disabled={busy} onChange={changed}
        className="grid gap-4 border-t border-line pt-4 sm:grid-cols-2">
        <legend className="pr-3 font-semibold">Education {index+1}</legend>
        {keys(education).map(field=>{
          const path = `education.${index}.${field}`;
          return <label key={path} className="label">{education[field]} {field==="degree"&&index===0?"*":""} {hint(path,row[field])}
            <input required={field==="degree"&&index===0} maxLength={180} name={path} defaultValue={row[field]??""} className="field mt-1" /></label>;
        })}
      </fieldset>)}
      <div className="flex flex-wrap gap-2">
        <Button disabled={busy||rows.length>=10} variant="outline" onClick={()=>{changed();setRows([...rows,blank()]);}}><Plus aria-hidden/>Add education</Button>
        {rows.length>1 && <Button disabled={busy} variant="ghost" onClick={()=>{
          changed();
          setChanges(Object.fromEntries(Object.entries(changes).filter(([k])=>!k.startsWith(`education.${rows.length-1}.`))));
          setRows(rows.slice(0,-1));
        }}>Remove last entry</Button>}
      </div>
    </section>
    <fieldset className="panel grid gap-4 p-5 sm:grid-cols-2 sm:p-7" disabled={busy} onChange={changed}>
      <legend className="sr-only">Academic experience</legend>
      <div className="sm:col-span-2"><h2 className="text-lg font-semibold">Experience and research</h2>
        <p className="mt-1 text-sm text-muted">One item per line, up to 30 per group. Leave out identifiers and private contact details.</p></div>
      {keys(groups).map(field=><label key={field} className="label">{groups[field]} {hint(field,initial[field].length)}
        <textarea name={field} defaultValue={initial[field].join("\n")} rows={3} className="field mt-1 resize-y" /></label>)}
    </fieldset>
    <div className="panel space-y-4 p-5">
      <label className="flex gap-3 text-sm leading-relaxed"><input required type="checkbox" className="mt-1 size-4 shrink-0 accent-primary"
        checked={reviewed} onChange={event=>setReviewed(event.target.checked)} />
        I reviewed these details and agree to save them as a new, permanent revision until account deletion.</label>
      <Button type="submit" disabled={busy||!reviewed}><Check aria-hidden />{busy?"Please wait…":"Confirm profile"}</Button>
    </div>
  </form>;
}

export function ProfileEditor() {
  const [context] = useState(()=>typeof document === "undefined" ? "" : sessionContext());
  const [current,setCurrent] = useState<Revision|null>(null);
  const [view,setView] = useState<Revision|null>(null);
  const [draft,setDraft] = useState<Proposal|null>(null);
  const [generation,setGeneration] = useState(0);
  const [history,setHistory] = useState<Summary[]>([]);
  const [busy,setBusy] = useState(true);
  const [ready,setReady] = useState(false);
  const [error,setError] = useState("");
  const [status,setStatus] = useState("Loading your profile…");
  const upload = useRef<HTMLInputElement>(null);
  const heading = useRef<HTMLHeadingElement>(null);

  useEffect(()=>{
    let active = true;
    Promise.all([request<Revision|null>("profile",context),request<Summary[]>("profile/revisions",context)])
      .then(([profile,revisions])=>{
        if(!active) return;
        setHistory(revisions); setCurrent(profile); setView(profile); setReady(true);
      }).catch(reason=>{if(active)setError(reason.message);})
      .finally(()=>{if(active){setStatus("");setBusy(false);}});
    return ()=>{active=false;};
  },[context]);

  function review(proposal:Proposal) {
    setView(null);setError("");setGeneration(x=>x+1);setDraft(proposal);
    setStatus("Review all fields. Nothing has been saved yet.");
  }

  async function perform(message:string,action:()=>Promise<void>) {
    setBusy(true);setError("");setStatus(message);
    try { await action(); }
    catch(reason) {setError((reason as Error).message);setStatus("");}
    finally {setBusy(false); requestAnimationFrame(()=>heading.current?.focus());}
  }

  return <div className="grid items-start gap-5 xl:grid-cols-[minmax(0,1fr)_260px]">
    <div className="min-w-0 space-y-5">
      <section className="panel p-5 sm:p-7">
        <h2 className="flex items-center gap-2 text-lg font-semibold" tabIndex={-1} ref={heading}><FileUp className="size-5 text-accent" aria-hidden/>Academic CV</h2>
        <p className="mt-2 text-sm leading-relaxed text-muted">Text-based PDF · 5 MB maximum · 20 pages. Your file is read locally and discarded. Only confirmed details are stored.</p>
        <input className="hidden" type="file" aria-label="CV file" ref={upload} accept=".pdf,application/pdf" onChange={event=>{
          const file=event.target.files?.[0]; event.target.value="";
          if (!file) return;
          if (file.size>5000000 || !/\.pdf$/i.test(file.name)) {setStatus("");setError("Choose a PDF up to 5 MB or enter details manually.");return;}
          void perform("Reading your CV locally…",async()=>{
            const data = new FormData(); data.set("file",file);
            review(await request<Proposal>("profile/extract",context,data));
          });
        }}/>
        {ready && <div className="mt-5 flex flex-wrap gap-2">
          <Button disabled={busy} onClick={()=>upload.current?.click()}>{current||draft?"Replace CV":"Upload CV"}</Button>
          <Button disabled={busy} variant="outline" onClick={()=>review({facts:empty(),missing:[],uncertain:[],warnings:[]})}>Enter manually</Button>
          {draft&&<Button disabled={busy} variant="ghost" onClick={()=>{setDraft(null);setView(current);setStatus("");setError("");}}>Discard edits</Button>}
        </div>}
        {draft&&<p className="mt-3 text-xs text-muted">Replacing the CV or starting manual entry resets unsaved fields.</p>}
        <p role="status" className="mt-3 text-sm text-accent">{status}</p>
        {error && <p role="alert" className="mt-2 text-sm text-danger">{error} {!ready&&<Link href="/sign-in" className="text-link">Sign in again</Link>}</p>}
      </section>
      {draft && <ReviewForm key={generation} current={current} draft={draft} busy={busy} save={async(facts,origins,key)=>{
        await perform("Saving revision…",async()=>{
          const saved=await request<Revision>("profile/confirm",context,{facts,origins,reviewed:true,base_revision_id:current?.id??null},key);
          setCurrent(saved);setView(saved);setDraft(null);setHistory(previous=>[saved,...previous]);
          setStatus("Profile confirmed. Revision "+saved.revision_number+" saved.");
        });
      }}/>}
      {view && <section className="panel space-y-5 p-5 sm:p-7">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h2 className="flex items-center gap-2 font-semibold"><ShieldCheck className="size-5 text-accent" aria-hidden/>
            {view.id===current?.id?"Current":"Previous"} revision {view.revision_number}</h2>
          {view.id===current?.id&&<Button variant="outline" disabled={busy} onClick={()=>review({facts:view.facts,missing:[],uncertain:[],warnings:[]})}>Edit profile</Button>}
        </div>
        <dl className="grid gap-4 text-sm wrap-anywhere sm:grid-cols-2">
          {keys(identity).map(k=><div key={k}><dt className="text-muted">{identity[k]}</dt><dd>{view.facts[k]??"Not provided"}</dd></div>)}
          {view.facts.education.map((entry,i)=><div key={i} className="sm:col-span-2"><dt className="text-muted">Education {i+1}</dt>
            <dd>{keys(education).filter(k=>entry[k]).map(k=>education[k]+" · "+entry[k]).join(" / ")}</dd></div>)}
          {keys(groups).map(k=>view.facts[k].length>0&&<div key={k}><dt className="text-muted">{groups[k]}</dt>
            <dd className="whitespace-pre-line">{view.facts[k].join("\n")}</dd></div>)}
        </dl>
      </section>}
    </div>
    <aside className="panel p-5">
      <h2 className="flex items-center gap-2 font-semibold"><History className="size-4 text-accent" aria-hidden />Revision history</h2>
      {ready&&!history.length&&<p className="mt-3 text-sm text-muted">Your first revision will appear here after confirmation.</p>}
      {history.map(row=><Button key={row.id} variant="ghost" disabled={busy||!!draft} className="mt-2 w-full justify-between text-left"
        aria-pressed={row.id===view?.id} onClick={()=>perform("Loading revision…",async()=>{
          setView(await request<Revision>("profile/revisions/"+row.id,context));setStatus("");
        })}>Revision {row.revision_number} <span className="text-xs font-normal text-muted">{date(row.confirmed_at)}</span></Button>)}
      {(history.at(-1)?.revision_number??0)>1 && <Button variant="outline" disabled={busy||!!draft} onClick={()=>perform("Loading history…",async()=>{
        const page=await request<Summary[]>("profile/revisions?before="+history.at(-1)?.revision_number,context);
        setHistory([...history,...page]);setStatus("");
      })}>Older revisions</Button>}
    </aside>
  </div>;
}
