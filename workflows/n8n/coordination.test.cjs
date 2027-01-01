const { test } = require("node:test");
const assert = require("node:assert/strict");
const { randomUUID } = require("node:crypto");
const workflow = require("./RS-W04.json");
const [hook,check,gate,receipt,ok,deny] = workflow.nodes;
const invoke=(node,input)=>Function("$input",node.parameters.jsCode)({
  all:()=>input.map(json=>({json})),first:()=>({json:input[0]})
})[0].json;
function valid(){
  const issued_at=Date.now()-500;
  return {tool:"W04",action:"create_draft",version:1,scope:"gmail.compose",
    item:randomUUID(),request_id:randomUUID(),operation_id:randomUUID(),challenge:randomUUID(),
    approval:randomUUID(),approved:true,eligible:true,grounded:true,attempt:1,
    issued_at,expires_at:issued_at+60000};
}
test("W04 has one authenticated trigger and no external actions or secrets",()=>{
  assert.equal(workflow.active,false);
  assert.deepEqual(workflow.pinData,{});
  assert.equal(hook.parameters.authentication,"headerAuth");
  assert.equal(hook.parameters.path,"replace-private-path-w04");
  assert.equal(hook.parameters.httpMethod,"POST");
  assert.equal(workflow.settings.saveManualExecutions,false);
  for(const key of ["saveDataErrorExecution","saveDataSuccessExecution"])assert.equal(workflow.settings[key],"none");
  assert.doesNotMatch(JSON.stringify(workflow),/webhookId|credentials|https?:|[0-9a-f]{32}|X-Rasai-Key|\.send\b/i);
  assert.deepEqual(workflow.nodes.map(x=>x.type.split(".").pop()),["webhook","code","if","code","respondToWebhook","respondToWebhook"]);
  assert.equal(workflow.connections[gate.name].main[1][0].node,deny.name);
  assert.equal(ok.parameters.options.responseCode,200);
  assert.equal(deny.parameters.options.responseCode,400);
});
test("W04 returns a correlated short-lived permit only",()=>{
  const body=valid();
  const input=invoke(check,[{body}]);
  assert.equal(input.allowed,true);
  const r=invoke(receipt,[input]);
  assert.equal(r.decision,"allow");
  for(const key of ["request_id","approval","item","attempt","operation_id","challenge"])assert.equal(body[key],r[key]);
  assert.ok(r.at>=body.issued_at&&r.at<body.expires_at);
});
test("W04 rejects invalid scope, time window, private data, batch and gate failures",()=>{
  const b=valid();
  for(const patch of [{scope:"mail"},{attempt:4},{approved:false},{eligible:false},{grounded:false},
    {body:"test"},{action:"send"},{challenge:b.item},{expires_at:0},{item:"broken"},
    {issued_at:b.issued_at-90000,expires_at:b.expires_at-90000}]){
    assert.deepEqual(invoke(check,[{body:{...b,...patch}}]),{allowed:false});
  }
  assert.equal(invoke(check,[{body:b},{body:b}]).allowed,false);
});
