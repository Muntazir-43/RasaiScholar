// Offline contract tests for the two reviewed, repository-owned Code nodes.
// Never evaluate an untrusted workflow download with this harness.
const { test } = require("node:test");
const assert = require("node:assert/strict");
const { randomUUID } = require("node:crypto");
const { readFileSync } = require("node:fs");
const read = file => JSON.parse(readFileSync(__dirname + "/" + file, "utf8").replace(/^\uFEFF/, ""));
const seeds = read("../../apps/api/rasaischolar/institutions.json");

for (const tool of ["W01", "W02"]) {
  const wf = read("RS-" + tool + ".json");
  const params = type => wf.nodes.find(n => n.type.endsWith("." + type)).parameters;
  const [validate, normalize] = wf.nodes.filter(n => n.type.endsWith(".code"))
    .map(n => new Function("$input", "$", n.parameters.jsCode));
  const pair = { author: "A111", institution: Object.keys(seeds.JP)[0] };
  const payload = { country: "JP", topic: "ML", ...(tool === "W01" ? {remaining: 2} : {pairs: [pair]}) };
  const issued_at = Date.now();
  const req = { v: 1, tool, registry_version: "oa-1", attempt: 1, issued_at, expires_at: issued_at + 60000,
    operation_id: randomUUID(), request_id: randomUUID(), run_ref: randomUUID(), payload };
  const gate = body => validate({first: () => ({json: {body}})})[0].json;
  const run = response => normalize({all: () => [{json: response}]},
    () => ({first: () => ({json: gate(req)})}))[0].json;

  test(tool + " inactive, redacted, authenticated and fixed destination", () => {
    assert.equal(wf.active, false);
    assert.deepEqual(wf.pinData, {});
    assert.equal(wf.nodes.length, 7);
    assert.ok(!/credentials|webhookId|app\.n8n\.cloud|X-Rasai-Key|Bearer /i.test(JSON.stringify(wf)));
    assert.equal(params("webhook").authentication, "headerAuth");
    assert.equal(params("webhook").path, "replace-private-path-" + tool.toLowerCase());
    const http = params("httpRequest");
    assert.equal(http.url, "https://api.openalex.org/works");
    assert.equal(http.genericAuthType, "httpBearerAuth");
    assert.equal(http.options.redirect.redirect.followRedirects, false);
    assert.equal(http.options.batching.batch.batchSize, 1);
    assert.equal(wf.settings.saveDataErrorExecution, "none");
    assert.equal(wf.settings.saveDataSuccessExecution, "none");
    const names = new Set(wf.nodes.map(n => n.name));
    for (const [source, links] of Object.entries(wf.connections)) {
      assert.ok(names.has(source));
      for (const link of links.main.flat()) assert.ok(names.has(link.node));
    }
  });

  test(tool + " exact input schema, expiry, filters and registry consistency", () => {
    for (const country of Object.keys(seeds)) {
      const ids = Object.keys(seeds[country]);
      const p = {...payload, country};
      if (p.pairs) p.pairs = [{...pair, institution: ids[0]}];
      const result = gate({...req, payload: p});
      assert.deepEqual(result.ids.sort(), ids.sort());
      assert.ok(result.filter.includes("is_retracted:false"));
      if (p.pairs) assert.ok(result.filter.includes("authorships.author.id:A111"));
    }
    for (const bad of [{expires_at: issued_at}, {attempt: 4}, {owner_id: "demo"},
      {payload: {...payload, topic: "__proto__"}}, {payload: {...payload, country: "DE"}},
      {payload: {...payload, url: "https://example.invalid"}}, {payload: {...payload, pairs: [pair, pair]}},
      {payload: {...payload, remaining: 21}}]) {
      assert.deepEqual(gate({...req, ...bad}), {allowed: false});
    }
  });

  test(tool + " same authorship, duplicates, empty and provider failures", () => {
    const authorship = {author: {id: pair.author, display_name: "Synthetic Example"},
      institutions: [{id: pair.institution, country_code:"JP"}]};
    const work = {id:"W123", title:"Example", publication_date: gate(req).today, authorships:[authorship]};
    const wrong = {...authorship, institutions:[{id:pair.institution, country_code:"KR"}]};
    const result = run({statusCode:200, body:{results:[
      {...work, authorships:[wrong]}, {...work, publication_date:"2011-01-01"}, work, work]}});
    const tagged=run({statusCode:200,body:{results:[{...work,abstract_inverted_index:{
      clinical:[3,7],Patients:[2],unreviewed:[1],finance:[-2],security:"malformed"
    }}]}});
    assert.deepEqual(tagged.items[0].paper.context,tool==="W02"?["clinical","patient"]:undefined);
    assert.ok(!JSON.stringify(tagged).includes("unreviewed"));
    assert.equal(result.raw_hits, 2);
    assert.equal(result.items.length, 1);
    assert.equal(result.items[0].author, pair.author);
    assert.deepEqual(run({statusCode:200,body:{results:[]}}).items, []);
    assert.deepEqual(run({statusCode:200,body:{}}).errors, ["SCHEMA_INVALID"]);
    assert.deepEqual(run({statusCode:429}).errors, ["RATE_LIMIT"]);
    assert.deepEqual(run({statusCode:503}).errors, ["TIMEOUT"]);
  });
}
