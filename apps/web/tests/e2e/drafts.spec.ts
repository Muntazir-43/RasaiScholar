import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { randomUUID } from "node:crypto";
import { resolve } from "node:path";
import { register } from "./users";

for(const width of [375,768,1280,1440]){
  test("Controlled draft review at "+width,async({page})=>{
    test.setTimeout(120000);
    await register(page);
    const run=randomUUID(),revision=randomUUID(),version=randomUUID(),match=randomUUID();
    const id=randomUUID();
    const subjects=["Doctoral research on multilingual retrieval","Multilingual evaluation · Autumn 2028"];
    const signoffs=["Thank you for your time.","Thank you for considering my inquiry."];
    const review={id:randomUUID(),professor:"Synthetic professor",recipient:"Connected mailbox only",
      subject:subjects[0],alternates:subjects,signoffs,match_id:match,method:"Local planning",
      paper:"Measuring retrieval quality across languages",basis:"multilingual retrieval",source:"W1",
      body:"Dear Professor Example,\n\nI am preparing a doctoral application. My computing project explored multilingual retrieval for Urdu documents. I used Python to compare how a change in language affects retrieval in a small synthetic collection. Your paper on measuring retrieval quality across languages raised a related question for me.\n\nHow would you evaluate accuracy when queries and documents use different scripts? I would like to study whether errors in translation change which documents appear among the first results. For a first comparison, would it be helpful to track difficult examples through both retrieval and ranking?\n\nMay I ask whether you expect to supervise doctoral students and which scholarship routes I should consider?\n\nThank you for your time.\n\nExample Applicant",regenerated:false};
    const job={id,mode:"live",state:"completed",revision_number:1,revision_id:revision,queued_at:"2027-01-01T00:00:00Z",
      objective:{degree:"PhD",topics:["NLP"]},items:[{professor:review.professor,state:"created",id:match,version,mailbox:"Synthetic mailbox"}]};
    let posted=0;
    await page.route("**/api/**",async route=>{
      const req=route.request();
      const path=new URL(req.url()).pathname;
      if(path==="/api/oauth/gmail")return route.fulfill({json:{connected:true,available:true,version,target:"self",remaining:5-posted,label:"Synthetic mailbox"}});
      if(path==="/api/runs/"+run)return route.fulfill({json:{...job,id:run}});
      if(path==="/api/reviews/"+run){
        if(req.postDataJSON().regenerate)review.regenerated=true;
        return route.fulfill({json:review.regenerated?[{...review,subject:subjects[1]}]:[review]});
      }
      if(path==="/api/outreach/"+id)return route.fulfill({json:job});
      if(path==="/api/outreach"){
        if(req.method()==="POST"){
          const body=req.postDataJSON();
          expect(body.approved).toBe(true);
          expect(body.destination).toBe("self");
          expect(body.match_ids).toEqual([match]);
          expect(body.approvals[0].body).toContain(signoffs[1]);
          posted++;
          return route.fulfill({status:202,json:{job_id:id}});
        }
        return route.fulfill({json:{items:posted?[job]:[]}});
      }
      return route.continue();
    });
    await page.setViewportSize({width,height:width===375?812:960});
    await page.emulateMedia({colorScheme:[768,1440].includes(width)?"dark":"light",reducedMotion:"reduce"});
    await page.goto("/drafts?id="+run);
    const button=(name:string)=>page.getByRole("button",{name,exact:true});
    await button("Prepare review").press("Enter",{timeout:20000});
    const save=button("Create self-addressed test draft");
    await expect(save).toBeDisabled();
    await button("Regenerate once").click();
    await expect(button("Regenerated")).toBeDisabled();
    const approve=page.getByRole("checkbox",{name:/I reviewed/});
    await approve.press("Space");
    await expect(save).toBeEnabled();
    await button("Change closing").press("Enter");
    await expect(approve).not.toBeChecked();
    await approve.check();
    async function audit(name:string){
      expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);
      const violations=(await new AxeBuilder({page}).withTags(["wcag2a","wcag2aa","wcag21a","wcag21aa"]).analyze()).violations;
      expect(violations.map(v=>[v.id,v.nodes.map(n=>n.target)])).toEqual([]);
      await page.evaluate(()=>scrollTo(0,0));
      if(process.env.RASAISCHOLAR_SCREENSHOTS)await page.screenshot({path:resolve(process.env.RASAISCHOLAR_SCREENSHOTS,"synthetic-"+name+"-"+width+".png"),fullPage:true,animations:"disabled"});
    }
    await audit("review");
    await save.press("Enter");
    await expect(button("Open Gmail")).toBeVisible({timeout:20000});
    expect(posted).toBe(1);
    await audit("status");
  });
}
