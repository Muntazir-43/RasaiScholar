import { test, expect as base, type Page } from "@playwright/test";
import { writeFileSync } from "node:fs";
import { resolve } from "node:path";
import AxeBuilder from "@axe-core/playwright";
import type { Match, Event } from "../../lib/profile-types";
import { register } from "./users";

const expect=base.configure({timeout:18000});
const countries=["JP","CN","KR"] as const;

async function audit(page:Page,label:string){
  expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);
  const report=await new AxeBuilder({page}).withTags(["wcag2a","wcag2aa","wcag21a","wcag21aa"]).analyze();
  expect(report.violations.map(v=>[v.id,v.nodes.map(n=>n.target)])).toEqual([]);
  if(process.env.RASAISCHOLAR_SCREENSHOTS){
    await page.evaluate(()=>scrollTo(0,0));
    await page.screenshot({path:resolve(process.env.RASAISCHOLAR_SCREENSHOTS,label+".png"),
      fullPage:true,animations:"disabled",mask:[page.locator('[data-professional-contact="yes"]')]});
  }
}

const cases = [
  ["JP","Computer vision","Visual recognition and object detection in street scenes","Benchmarking computer vision for traffic image segmentation"],
  ["CN","Software engineering","Software testing and defect prediction","Software engineering project on regression test selection"],
  ["KR","NLP","Multilingual language models for text classification","Natural language processing for bilingual retrieval and translation"],
] as const;

function record(name:string, job:{state:string; budget:unknown; finished_at:string; queued_at:string},
  matches:{items:Match[]}, events:{items:Event[]}) {
  const root=process.env.RS_AUDIT_DIR;
  if(!root)return;
  const rows=matches.items.map(m=>({
    author:m.professor_id,name:m.name,institution:m.institution_id,topic:m.topic,source:m.source_work,
    work:m.supporting_work,papers:m.papers,fit:m.fit,topicGrade:m.topic_grade,experience:m.experience_grade,
    identity:m.identity,contact:m.contact,eligible:!m.block_reason,funding:m.funding,
  }));
  const summary={state:job.state,budget:job.budget,
    seconds:(Date.parse(job.finished_at)-Date.parse(job.queued_at))/1000,
    events:events.items.map(({tool,stage,elapsed_ms,outcome})=>({tool,stage,elapsed_ms,outcome})),rows};
  writeFileSync(resolve(root,name+".json"),JSON.stringify(summary),{flag:"wx"});
}

// Deliberately absent from the ordinary offline suite. One real job per country.
if(process.env.RS_OPENALEX_TESTS==="approved"){
  test("bounded public discovery, country evidence and reload",async({page})=>{
    test.setTimeout(720000);
    const errors:string[]=[];
    page.on("pageerror",e=>errors.push(e.name));
    page.on("request",r=>{
      if(/^https?:/.test(r.url())&&new URL(r.url()).hostname!=="127.0.0.1")errors.push("unexpected host");
    });
    await register(page);
    await page.goto("/profile");
    await page.getByRole("button",{name:"Enter manually"}).click();
    await page.getByLabel(/^Degree/).fill("BS Computing");
    await page.getByLabel(/^Field of study/).fill("Computer science");
    await page.getByLabel(/^Research interests/).fill("Machine learning for materials and chemistry. Natural language processing for clinical notes.");
    await page.getByLabel(/^Projects/).fill("Synthetic clinical text classification project using natural language processing.");
    await page.getByLabel(/^Technical skills/).fill("Machine learning, natural language processing");
    await page.getByRole("checkbox",{name:/I reviewed/}).check();
    await page.getByRole("button",{name:"Confirm profile"}).click();
    await expect(page.getByText("Current revision 1")).toBeVisible();
    for(const country of countries){
      await page.goto("/discover");
      await page.getByRole("button",{name:"OpenAlex · Live"}).press("Space");
      await page.getByRole("combobox",{name:"Country",exact:true}).selectOption(country);
      await page.getByRole("combobox",{name:"Degree",exact:true}).selectOption("PhD");
      await page.getByRole("combobox",{name:"Intake",exact:true}).selectOption("Autumn");
      await page.getByLabel("Intake year").fill("2028");
      await page.getByRole("combobox",{name:"Funding",exact:true}).selectOption("preferred");
      const wanted=country==="CN"?"NLP":"ML";
      const previous=page.getByRole("button",{name:country==="CN"?"ML":"NLP",exact:true});
      if(await previous.getAttribute("aria-pressed")==="true")await previous.press("Space");
      const topic=page.getByRole("button",{name:wanted,exact:true});
      if(await topic.getAttribute("aria-pressed")==="false")await topic.press("Space");
      if(country==="JP")await audit(page,"live-preferences");
      const accepted=page.waitForResponse(r=>r.url().endsWith("/api/runs")&&r.request().method()==="POST");
      await page.getByRole("button",{name:"Start live search"}).click();
      expect((await accepted).status()).toBe(202);
      await expect(page).toHaveURL(/\/runs\?id=/);
      await expect(page.getByText("Agent activity")).toBeVisible({timeout:30000});
      await page.reload();
      const button=page.getByRole("link",{name:/View shortlist/});
      await expect(button.or(page.getByText("failed",{exact:true}).first())).toBeVisible({timeout:160000});
      const run=new URL(page.url()).searchParams.get("id");
      const read=async(suffix:string)=>page.evaluate(async ({run,suffix})=>{
        const response=await fetch("/api/runs/"+run+suffix,{headers:{"X-RS-Request":"1",
          "X-RS-Context":document.cookie.split("; ").find(s=>s.startsWith("rs-context="))?.slice(11)??""}});
        return response.json();
      },{run,suffix});
      const job=await read("");
      const matches=await read("/matches");
      const events=await read("/events?limit=50");
      record("development-"+country,job,matches,events);
      const ids=new Set<string>();
      let papers=0;
      for(const m of matches.items){
        if(m.contact==="verified"){
          expect(m.identity).toBe("professor");
          expect(m.evidence.url).toMatch(/^https:\/\//);
          expect(m.evidence.email).toBeTruthy();
        }else expect(m.block_reason).toBeTruthy();
        expect(m.fit).toBe(Math.floor((65*m.topic_grade+35*m.experience_grade+50)/100));
        if(m.fit>0)expect(m.papers.some((p:{work_id:string})=>p.work_id===m.supporting_work)).toBe(true);
        expect(m.institution_id).toMatch(/^I[0-9]+$/);
        expect(m.professor_id).toMatch(/^A[0-9]+$/);
        ids.add(m.professor_id);
        expect(m.papers.length).toBeLessThanOrEqual(3);
        papers+=m.papers.length;
        for(const p of m.papers)expect(p.work_id).toMatch(/^W[0-9]+$/);
      }
      const scored=matches.items.filter((m:{supporting_work:string|null})=>m.supporting_work);
      const official=matches.items.filter((m:{identity:string})=>m.identity==="professor");
      const eligible=matches.items.filter((m:{block_reason:string|null})=>!m.block_reason);
      expect(matches.routes.length).toBe(2);
      const scores=matches.items.map((m:{fit:number})=>m.fit);
      expect(scores).toEqual([...scores].sort((a,b)=>b-a));
      console.log("QUALITY",JSON.stringify({country,verified:official.length,eligible:eligible.length,
        supported:scored.length,scores,officialIds:official.map((m:{professor_id:string})=>m.professor_id)}));
      console.log("EVIDENCE",country,matches.items.map((m:{supporting_work:string|null})=>m.supporting_work??"none").join(","));
      console.log("RESEARCH",JSON.stringify({country,mode:job.mode,state:job.state,error:job.error_code,
        count:job.count,papers,budget:job.budget,events:events.items.length,
        seconds:(Date.parse(job.finished_at)-Date.parse(job.queued_at))/1000}));
      expect(job.mode).toBe("live");
      expect(job.objective.country).toBe(country);
      expect(job.objective.topics).toEqual([wanted]);
      expect(ids.size).toBe(job.count);
      expect(job.count).toBeLessThanOrEqual(10);
      expect(job.budget.external_requests).toBeLessThanOrEqual(32);
      expect(["completed","partial"]).toContain(job.state);
      await expect(page.getByText(/W01 ·/).first()).toBeVisible();
      if(job.count)await expect(page.getByText(/W02 ·/).first()).toBeVisible();
      if(country==="JP")await audit(page,"live-timeline");
      await button.click();
      await expect(page.getByText("OpenAlex · Live discovery")).toBeVisible();
      expect(job.budget.verifications).toBeGreaterThan(0);
      expect(job.budget.official_requests).toBeGreaterThan(0);
      expect(events.items.some((e:{tool:string})=>e.tool==="W03")).toBe(true);
      if(eligible.length){
        await page.getByLabel("Filter leads").selectOption("eligible");
        await page.getByRole("checkbox").first().press("Space");
        await expect(page.getByRole("checkbox").first()).toBeChecked();
        await page.reload();
        await expect(page.getByText(/1 of 5 selected/)).toBeVisible();
        const saved=await read("/matches");
        expect(saved.items.filter((r:{selected:boolean})=>r.selected).length).toBe(1);
      }
      const widths=country==="JP"?[375,768,1280,1440]:[1280];
      for(const width of widths){
        await page.setViewportSize({width,height:width===375?812:960});
        await page.emulateMedia({colorScheme:width===768||width===1440?"dark":"light",reducedMotion:"reduce"});
        await audit(page,"live-"+country+"-results-"+width);
      }
      if(job.count){
        if(official.length)await page.getByLabel("Filter leads").selectOption("verified");
        await page.locator('article a[href*="match="]').first().press("Enter");
        await expect(page.getByText("Identity and contact")).toBeVisible();
        await expect(page.getByText("Scholarship routes")).toBeVisible();
        for(const width of widths){
          await page.setViewportSize({width,height:width===375?812:960});
          await page.emulateMedia({colorScheme:width===768||width===1440?"dark":"light"});
          await audit(page,"live-"+country+"-detail-"+width);
        }
      }
    }
    expect(errors).toEqual([]);
  });
}

if(process.env.RS_OPENALEX_TESTS==="phase7"){
  for(const [country,topic,interests,project] of cases){
    test("independent topic cohort "+country,async({page})=>{
      test.setTimeout(340000);
      await register(page);
      await page.goto("/profile");
      await page.getByRole("button",{name:"Enter manually"}).click();
      await page.getByLabel(/^Degree/).fill("BS Computing");
      await page.getByLabel(/^Field of study/).fill("Computer science");
      await page.getByLabel(/^Research interests/).fill(interests);
      await page.getByLabel(/^Projects/).fill(project);
      await page.getByLabel(/^Technical skills/).fill(topic+", Python");
      await page.getByRole("checkbox",{name:/I reviewed/}).check();
      await page.getByRole("button",{name:"Confirm profile"}).click();
      await expect(page.getByText("Current revision 1")).toBeVisible();
      await page.goto("/discover");
      await page.getByRole("button",{name:/OpenAlex/}).click();
      for(const [name,value] of [["Country",country],["Degree","MS"],["Intake","Autumn"],["Funding","preferred"]])
        await page.getByRole("combobox",{name,exact:true}).selectOption(value);
      await page.getByLabel("Intake year").fill("2028");
      await page.getByRole("button",{name:topic,exact:true}).click();
      await page.getByRole("button",{name:"Start live search"}).click();
      await expect(page).toHaveURL(/\/runs\?id=/);
      const id=new URL(page.url()).searchParams.get("id");
      const read=async(suffix:string)=>page.evaluate(async({id,suffix})=>{
        const response=await fetch("/api/runs/"+id+suffix,{headers:{"X-RS-Request":"1",
          "X-RS-Context":document.cookie.split("; ").find(s=>s.startsWith("rs-context="))?.slice(11)??""}});
        if(!response.ok)throw Error("Audit read failed "+response.status);
        return response.json();
      },{id,suffix});
      await expect.poll(async()=>(await read("")).state,{timeout:270000,intervals:[2500,5000]}).toMatch(/^(completed|partial|failed|cancelled)$/);
      const job=await read("");
      record("unseen-"+country,job,await read("/matches"),await read("/events?limit=50"));
      expect(job.mode).toBe("live");
      expect(job.objective.topics).toEqual([topic]);
      expect(["completed","partial"]).toContain(job.state);
      await page.getByRole("link",{name:/View shortlist/}).click();
      await expect(page.getByText("OpenAlex \u00b7 Live discovery")).toBeVisible();
      await audit(page,"held-out-"+country);
    });
  }
}
