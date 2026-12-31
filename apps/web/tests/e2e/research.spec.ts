import { resolve } from "node:path";
import { test, expect as baseExpect, type Page } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { register } from "./users";

async function audit(page: Page, file: string) {
  expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);
  const report=await new AxeBuilder({page}).withTags(["wcag2a","wcag2aa","wcag21a","wcag21aa"]).analyze();
  expect(report.violations.map(v=>[v.id,v.nodes.map(n=>n.target)])).toEqual([]);
  if(process.env.RASAISCHOLAR_SCREENSHOTS){
    await page.evaluate(()=>scrollTo(0,0));
    await page.screenshot({path:resolve(process.env.RASAISCHOLAR_SCREENSHOTS,file+".png"),
      fullPage:true,animations:"disabled"});
  }
}

const expect = baseExpect.configure({timeout:15000});

for(const width of [375,768,1280,1440]){
  for(const colorScheme of ["light","dark"] as const){
    test.describe(`Research ${width} ${colorScheme}`,()=>{
      test.use({viewport:{width,height:width===375?812:960},colorScheme,reducedMotion:"reduce"});
      test("confirmed snapshot, durable timeline, ranked fixtures and history",async({page})=>{
        test.setTimeout(160000);
        page.setDefaultTimeout(15000);
        const errors:string[]=[];
        const external:string[]=[];
        page.on("pageerror",error=>errors.push(error.name));
        page.on("request",req=>{
          if(/^https?:/.test(req.url()) && new URL(req.url()).hostname!=="127.0.0.1")external.push("external");
        });
        const capture=(stage:string)=>audit(page,`research-${stage}-${width}-${colorScheme}`);
        await register(page);
        await page.goto("/discover");
        await expect(page.getByRole("button",{name:"Start fixture run"})).toBeDisabled();
        await page.getByRole("combobox",{name:"Country",exact:true}).selectOption(width===768?"KR":width===1280?"CN":"JP");
        await page.getByRole("combobox",{name:"Degree",exact:true}).selectOption("PhD");
        await page.getByRole("combobox",{name:"Intake",exact:true}).selectOption("Autumn");
        await page.getByLabel("Intake year").fill("2028");
        await page.getByRole("combobox",{name:"Funding",exact:true}).selectOption("preferred");
        await page.getByRole("button",{name:"NLP",exact:true}).press("Space");
        await page.getByRole("button",{name:"Save preferences"}).click();
        await expect(page.getByText(/Preferences saved/)).toBeVisible();
        await page.getByRole("link",{name:"Review profile"}).click();
        await page.getByRole("button",{name:"Enter manually"}).click();
        await page.getByLabel(/^Degree/).fill("BS Computing");
        await page.getByLabel(/^Technical skills/).fill("Python");
        await page.getByRole("checkbox",{name:/I reviewed/}).check();
        await page.getByRole("button",{name:"Confirm profile"}).click();
        await expect(page.getByText("Current revision 1")).toBeVisible();
        await page.goto("/discover");
        await expect(page.getByLabel("Intake year")).toHaveValue("2028");
        await expect(page.getByRole("button",{name:"NLP",exact:true})).toHaveAttribute("aria-pressed","true");
        await capture("discover");
        const response=page.waitForResponse(r=>r.url().endsWith("/api/runs")&&r.request().method()==="POST");
        await page.getByRole("button",{name:"Start fixture run"}).click();
        expect((await response).status()).toBe(202);
        await expect(page).toHaveURL(/\/runs\?id=/);
        await expect(page.getByText("Agent activity")).toBeVisible({timeout:20000});
        await page.reload();
        await expect(page.getByRole("link",{name:"View shortlist (7)"})).toBeVisible({timeout:30000});
        await expect(page.getByText("weak coverage",{exact:false})).toBeVisible();
        await expect(page.getByText("weighted fit",{exact:false})).toBeVisible();
        await capture("timeline");
        await page.getByRole("link",{name:"View shortlist (7)"}).click();
        await expect(page.getByText("7 of 7 matches")).toBeVisible();
        await capture("matches");
        await page.getByLabel("Evidence filter").selectOption("grant");
        await expect(page.getByText("1 of 7 matches")).toBeVisible();
        await page.getByLabel("Order by fit").selectOption("asc");
        await page.getByRole("link",{name:"View Min Park"}).press("Enter");
        await expect(page.getByText("Fictional professor · Fixture record")).toBeVisible();
        await expect(page.getByRole("button",{name:"Select for outreach"})).toBeDisabled();
        await capture("detail");
        await page.getByRole("link",{name:"Back to shortlist"}).click();
        await expect(page.getByText("7 of 7 matches")).toBeVisible();
        await page.goto("/overview");
        await expect(page.getByText("Research history · 1")).toBeVisible();
        await capture("overview");
        await page.getByRole("link",{name:/PhD .*Autumn 2028/}).click();
        await expect(page.getByRole("link",{name:"View shortlist (7)"})).toBeVisible();
        expect(errors).toEqual([]);
        expect(external).toEqual([]);
      });
    });
  }
}
