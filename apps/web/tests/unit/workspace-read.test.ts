import { test } from "node:test";
import assert from "node:assert/strict";
import { workspaceRead } from "../../lib/workspace-read.ts";

test("one transient read recovery with redacted cause and persistent failure visible", async () => {
  for (const status of [200, 503]) {
    const messages: string[] = [];
    let calls = 0;
    const result = await workspaceRead("GET", async () => ++calls === 1
      ? Response.json({error:{code:"DATABASE_UNAVAILABLE",details:"private"}}, {status:503})
      : new Response(null, {status}), reason => messages.push(reason));
    assert.equal(calls, 2);
    assert.equal(result.status, status);
    assert.deepEqual(messages, ["DATABASE_UNAVAILABLE"]);
  }
});

test("no replay of rejected sessions, throttling or writes", async () => {
  for (const method of ["GET","POST","PUT","DELETE"]) {
    for (const status of method==="GET"?[401,403,429]:[503]) {
      let calls=0;
      const result=await workspaceRead(method,async()=>{calls++;return new Response(null,{status});},
        ()=>assert.fail("unexpected retry"));
      assert.equal(calls,1);
      assert.equal(result.status,status);
    }
  }
});
