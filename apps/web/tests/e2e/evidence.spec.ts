// Isolated presentation contract. Session is real, research responses are synthetic.
import { test, expect as base } from "@playwright/test";
import { randomUUID } from "node:crypto";
import { resolve } from "node:path";
import AxeBuilder from "@axe-core/playwright";
import { register } from "./users";

const expect=base.configure({timeout:18000});

for(const width of [375,768,1280,1440]){
  test("Synthetic evidence, filters and multi-select "+width,async({page})=>{
    test.setTimeout(120000);
    await page.setViewportSize({width,height:width===375?812:960});
    await page.emulateMedia({colorScheme:width===768||width===1440?"dark":"light",reducedMotion:"reduce"});
    await register(page);
    const id=randomUUID(), checked_at="2026-12-31T10:00:00Z";
    const job={id,mode:"live",state:"completed",count:3,revision_number:1,revision_id:randomUUID(),
      objective:{country:"JP",degree:"PhD",term:"Autumn",year:2028,topics:["NLP"]},queued_at:checked_at};
    const rows=["Example A","Example B","Example C"].map((name,i)=>({
      id:randomUUID(),name,professor_id:"A"+(i+1),source_work:"W1",institution:"Synthetic University",
      institution_id:"I1",identity:i===2?"author":"professor",contact:i===2?"unverified":"verified",
      block_reason:i===2?"Official faculty identity required":null,checked_at,selected:false,
      topic_grade:75,experience_grade:50,fit:66,reason:"NLP · A paper title and a confirmed skill share the phrase “language models”.",
      supporting_work:"W1",funding:i?"unknown":"active grant",recruitment:"unknown",eligibility:"unknown",
      evidence:i===2?null:{role:"Professor",publisher:"Synthetic University",snippet:"Synthetic demonstration record",
        basis:"Test record",checked_at,email:"synthetic-"+i+"@example.invalid",url:"https://example.invalid"},
      papers:[{work_id:"W1",title:"Synthetic study of language models",published:"2026-09-01",access:"metadata only"}]
    }));
    const routes=[{name:"Example research award",publisher:"Example",method:"Apply to the university.",
      funding:"Tuition",eligibility:"Check the annual call.",letter:"Unknown",deadline:null,intake:"Annual",
      checked:"2026-12-31",url:"https://example.invalid",status:"review cycle"}];
    await page.route("**/api/runs**",async route=>{
      const req=route.request(), path=new URL(req.url()).pathname;
      if(path.endsWith("/selection")){
        expect(req.method()).toBe("PUT");
        const payload=req.postDataJSON();
        expect(payload.revision_id).toBe(job.revision_id);
        for(const row of rows)row.selected=payload.match_ids.includes(row.id);
        await route.fulfill({json:payload});return;
      }
      const json=path.endsWith("/matches")?{items:rows,routes,total:3}:
        path.includes("/matches/")?rows.find(m=>path.endsWith(m.id)):
        path.endsWith(id)?job:{items:[job],total:1};
      await route.fulfill({json});
    });
    async function audit(label:string){
      expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);
      const report=await new AxeBuilder({page}).withTags(["wcag2a","wcag2aa","wcag21a","wcag21aa"]).analyze();
      expect(report.violations.map(v=>[v.id,v.nodes.map(n=>n.target)])).toEqual([]);
      if(process.env.RASAISCHOLAR_SCREENSHOTS){
        await page.evaluate(()=>scrollTo(0,0));
        await page.screenshot({path:resolve(process.env.RASAISCHOLAR_SCREENSHOTS,"synthetic-"+label+"-"+width+".png"),
          fullPage:true,animations:"disabled"});
      }
    }
    await page.goto("/shortlist?id="+id);
    const select=(name:string)=>page.getByRole("checkbox",{name:"Select Example "+name});
    await expect(select("C")).toBeDisabled();
    await select("A").press("Space");
    await expect(select("A")).toBeChecked();
    await select("B").press("Space");
    await expect(page.getByText(/2 of 5 selected/)).toBeVisible();
    await audit("ranked");
    await page.getByLabel("Filter leads").selectOption("grant");
    await expect(page.getByText(/1 of 3 leads/)).toBeVisible();
    await page.getByRole("link",{name:"View evidence"}).press("Enter");
    await expect(page.getByText("Identity and contact")).toBeVisible();
    await page.getByText(/Example research award/).press("Enter");
    await expect(page.getByText("Apply to the university.")).toBeVisible();
    await audit("source");
    await page.getByRole("button",{name:"Clear selection"}).click();
    await expect(page.getByText(/0 of 5 selected/)).toBeVisible();
  });
}
