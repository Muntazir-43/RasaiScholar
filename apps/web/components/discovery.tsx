"use client";

import { useRouter } from "next/navigation";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { ArrowRight, BookOpen, Check, Save } from "lucide-react";
import type { Accepted, Objective } from "@/lib/profile-types";
import { request, sessionContext } from "@/lib/private-api";
import { Button } from "./ui/button";

export const destinations = {CN:"China", KR:"South Korea", JP:"Japan"};
const subjects: Objective["topics"] = ["NLP","ML","AI","Computer vision","Software engineering","Systems","Security","Databases"];

export function Discovery() {
  const [context] = useState(()=>typeof document==="undefined"?"":sessionContext());
  const [data,setData] = useState<{revision:string|null; saved:Objective|null}>();
  const [live,setLive]=useState(false);
  const [enabled,setEnabled]=useState(false);
  const [busy,setBusy] = useState(false);
  const [error,setError] = useState("");
  const [notice,setNotice] = useState("");
  const [topics,setTopics] = useState<Objective["topics"]>([]);
  const key = useRef("");
  const router = useRouter();
  const form = useRef<HTMLFormElement>(null);

  useEffect(()=>{
    const controller = new AbortController();
    Promise.all([
      request<{current_revision_id:string|null}>("account",context,undefined,undefined,controller.signal),
      request<Objective|null>("preferences",context,undefined,undefined,controller.signal),
      request<{live:boolean}>("runs/config",context,undefined,undefined,controller.signal)
    ]).then(([account,saved,config])=>{
      if (controller.signal.aborted) return;
      setEnabled(config.live);
      setTopics(saved?.topics??[]);
      setData({revision:account.current_revision_id,saved});
    }).catch(e=>{if(!controller.signal.aborted)setError(e.message);});
    return ()=>controller.abort();
  },[context]);

  async function submit(start:boolean) {
    if (!form.current?.reportValidity() || !data || busy) return;
    if (!topics.length) {setError("Select at least one research topic.");return;}
    const values=Object.fromEntries(new FormData(form.current));
    const objective={...values,year:Number(values.year),topics} as Objective;
    setBusy(true);setError("");setNotice("");
    try {
      await request("preferences",context,objective);
      if (start && data.revision) {
        key.current ||= crypto.randomUUID();
        const job=await request<Accepted>("runs",context,{revision_id:data.revision,objective,mode:live?"live":"fixture"},key.current);
        router.push("/runs?id="+job.run_id);
        return;
      }
      setNotice("Preferences saved to your account.");
    } catch(e) {setError((e as Error).message);}
    setBusy(false);
  }

  if (!data) return <p className="panel p-6" role={error?"alert":"status"}>{error||"Loading preferences…"}</p>;
  const {saved,revision} = data;
  const select = (key:Exclude<keyof Objective,"topics">,label:string,items:Record<string,string>)=>
    <label className="label">{label}
      <select className="field mt-2" name={key} defaultValue={saved?.[key]??""} required>
        <option value="" disabled>Choose {label.toLowerCase()}</option>
        {Object.entries(items).map(([value,name])=><option value={value} key={value}>{name}</option>)}
      </select>
    </label>;

  return <div className="grid items-start gap-5 xl:grid-cols-[minmax(0,1fr)_300px]">
    <form ref={form} className="panel space-y-6 p-5 sm:p-7" onChange={()=>{key.current="";setNotice("");setError("");}}
      onSubmit={e=>{e.preventDefault();void submit(false);}}>
      <h2 className="text-xl font-semibold tracking-tight">Research preferences</h2>
      {enabled&&<fieldset disabled={busy} className="space-y-2">
        <legend className="text-sm font-semibold">Research source</legend>
        <div className="flex flex-wrap gap-2">{[false,true].map(value=>
          <Button key={String(value)} variant={live===value?"default":"outline"} aria-pressed={live===value}
            onClick={()=>{key.current="";setLive(value);setNotice("");setError("");}}>
            {live===value&&<Check aria-hidden/>}{value?"OpenAlex · Live":"Local fixtures"}
          </Button>)}</div>
        <p className="text-xs leading-5 text-muted">{live?"Public queries use the selected country and research topics. Your CV stays local.":"Fictional faculty and papers. No external requests."}</p>
      </fieldset>}
      <fieldset disabled={busy} className="grid gap-5 sm:grid-cols-2">
        <legend className="sr-only">Study plans</legend>
        {select("country","Country",destinations)}
        {select("degree","Degree",{MS:"MS",PhD:"PhD"})}
        {select("term","Intake",{Spring:"Spring",Autumn:"Autumn"})}
        <label className="label">Intake year<input className="field mt-2" type="number" required min="2026" max="2040"
          placeholder="2028" name="year" defaultValue={saved?.year??""}/></label>
        <div className="sm:col-span-2">{select("funding","Funding",{required:"Required",preferred:"Preferred",open:"Open to all options"})}</div>
      </fieldset>
      <fieldset disabled={busy}>
        <legend className="text-sm font-semibold">Research topics</legend>
        <p className="mt-1 text-sm text-muted">Choose one or more. Only these topics guide the search.</p>
        <div className="mt-4 flex flex-wrap gap-2">{subjects.map(topic=>{
          const active=topics.includes(topic);
          return <Button key={topic} variant={active?"default":"outline"} aria-pressed={active}
            onClick={()=>{key.current="";setNotice("");setError("");setTopics(active?topics.filter(x=>x!==topic):[...topics,topic]);}}>
            {active&&<Check aria-hidden/>}{topic}</Button>;
        })}</div>
      </fieldset>
      <div className="flex flex-wrap gap-3 border-t border-line pt-5">
        <Button disabled={busy||!revision} onClick={()=>void submit(true)}>{live?"Start live search":"Start fixture run"} <ArrowRight aria-hidden/></Button>
        <Button type="submit" disabled={busy} variant="outline"><Save aria-hidden/>Save preferences</Button>
      </div>
      <p role="status" className="text-sm text-accent">{busy?"Saving preferences…":notice}</p>
      {error&&<p role="alert" className="text-sm text-danger">{error}</p>}
    </form>
    <aside className="panel space-y-4 p-5 text-sm leading-relaxed">
      <BookOpen className="text-accent" aria-hidden/>
      <h2 className="text-lg font-semibold">{live?"OpenAlex · Live search":"Local fixture run"}</h2>
      {live?<><p className="text-muted">Search recent publications at five universities in the selected country. Each author must list a matching affiliation on the work.</p>
        <p className="text-muted">Only official evidence can verify a professor or email. Research activity and grants do not establish vacancies.</p></>:<>
      <p className="text-muted">The worker ranks fictional faculty and papers. No external search, AI service or email is used.</p>
      <p className="text-muted">Research fit weighs topic alignment at 65% and documented experience at 35%. Funding remains separate.</p></>}
      <div className="border-t border-line pt-4">
        {revision?"Your confirmed profile will be used.":"Confirm your profile to start a run. You can save preferences now."}
        <Link className="text-link mt-2 flex min-h-11 items-center" href="/profile">Review profile</Link>
      </div>
    </aside>
  </div>;
}
