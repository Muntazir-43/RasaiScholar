// Offline contract for the reviewed repository export. Never evaluate third-party code here.
const assert = require("node:assert/strict");
const {test} = require("node:test");
const {randomUUID} = require("node:crypto");
const wf = require("./RS-W03.json");
const registry = require("../../apps/api/rasaischolar/official.json");
const [guard,verify] = wf.nodes.filter(n=>n.type.endsWith(".code")).map(n=>new Function("$input",n.parameters.jsCode));
const fragment = source=>{
  const {author,institution,work,identity,position}=registry[source];
  return {source,author,institution,work,identity,position,contact:""};
};
const request = (payload=[fragment("ee-thu")])=>{
  const now=Date.now();
  return {tool:"W03",v:1,registry_version:"faculty-1",request_id:randomUUID(),run_ref:randomUUID(),
    operation_id:randomUUID(),attempt:1,issued_at:now,expires_at:now+60000,payload};
};
const check = body=>guard({first:()=>({json:{body}})})[0].json;
const result = item=>verify({first:()=>({json:check(request([item]))})})[0].json.items[0];
test("inactive, redacted, header authentication and no remote nodes",()=>{
  assert.equal(wf.active,false);
  assert.deepEqual(wf.pinData,{});
  assert.equal(wf.nodes[0].parameters.authentication,"headerAuth");
  assert.equal(wf.nodes[0].parameters.path,"replace-private-path-w03");
  assert.equal(wf.settings.saveDataSuccessExecution,"none");
  assert.equal(wf.settings.saveDataErrorExecution,"none");
  assert.ok(!/credentials|webhookId|httpRequest|app\.n8n\.cloud|X-Rasai-Key|Bearer /i.test(JSON.stringify(wf)));
  const names=new Set(wf.nodes.map(x=>x.name));
  assert.equal(names.size,6);
  for(const [name,links] of Object.entries(wf.connections)){
    assert.ok(names.has(name));
    for(const link of links.main.flat())assert.ok(names.has(link.node));
  }
});
test("reject expiry, duplicate, private fields and excessive batch",()=>{
  const p=fragment("mse-snu");
  for(const invalid of [{expires_at:0},{email:"test"},{attempt:4},{payload:[p,p]},
    {payload:[{...p,url:"https://example.invalid"}]},{payload:[p,p,p]}]){
    assert.equal(check({...request(),...invalid}).allowed,false);
  }
});
test("all reviewed profiles require same author, role, work, institution and registry",()=>{
  for(const name of Object.keys(registry)){
    const p=fragment(name);
    assert.equal(result(p).status,"professor");
    for(const k of ["author","institution","work","position","identity","source"]){
      assert.equal(result({...p,[k]:"other"}).status,"conflict");
    }
    assert.equal(result({...p,identity:"",position:""}).status,"unavailable");
    assert.equal(result({...p,contact:"test@example.invalid"}).email,null);
    const contact="synthetic@"+registry[name].domain;
    assert.equal(result({...p,contact}).email,registry[name].contact?contact:null);
  }
});
