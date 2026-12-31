import { test, expect as base, type Page } from "@playwright/test";
import { resolve } from "node:path";
import AxeBuilder from "@axe-core/playwright";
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
      fullPage:true,animations:"disabled"});
  }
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
    await page.getByLabel(/^Technical skills/).fill("Python");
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
      const topic=page.getByRole("button",{name:"ML",exact:true});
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
      const ids=new Set<string>();
      let papers=0;
      for(const m of matches.items){
        expect(m.contact).toBe("unverified");
        expect(m.institution_id).toMatch(/^I[0-9]+$/);
        expect(m.professor_id).toMatch(/^A[0-9]+$/);
        ids.add(m.professor_id);
        expect(m.papers.length).toBeLessThanOrEqual(3);
        papers+=m.papers.length;
        for(const p of m.papers)expect(p.work_id).toMatch(/^W[0-9]+$/);
      }
      console.log("RESEARCH",JSON.stringify({country,mode:job.mode,state:job.state,error:job.error_code,
        count:job.count,papers,budget:job.budget,events:events.items.length,
        seconds:(Date.parse(job.finished_at)-Date.parse(job.queued_at))/1000}));
      expect(job.mode).toBe("live");
      expect(job.objective.country).toBe(country);
      expect(ids.size).toBe(job.count);
      expect(job.count).toBeLessThanOrEqual(10);
      expect(job.budget.external_requests).toBeLessThanOrEqual(32);
      expect(["completed","partial"]).toContain(job.state);
      await expect(page.getByText(/W01 ·/).first()).toBeVisible();
      if(job.count)await expect(page.getByText(/W02 ·/).first()).toBeVisible();
      if(country==="JP")await audit(page,"live-timeline");
      await button.click();
      await expect(page.getByText("OpenAlex · Live discovery")).toBeVisible();
      const widths=country==="JP"?[375,768,1280,1440]:[1280];
      for(const width of widths){
        await page.setViewportSize({width,height:width===375?812:960});
        await page.emulateMedia({colorScheme:width===768||width===1440?"dark":"light",reducedMotion:"reduce"});
        await audit(page,"live-"+country+"-results-"+width);
      }
      if(job.count){
        await page.locator('article a[href*="match="]').first().press("Enter");
        await expect(page.getByText("OpenAlex · Author lead")).toBeVisible();
        await expect(page.getByRole("button",{name:"Select for outreach"})).toBeDisabled();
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
