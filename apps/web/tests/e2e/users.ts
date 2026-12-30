import { randomUUID } from "node:crypto";
import { expect, type Page } from "@playwright/test";

export function credentials() {
  if (process.env.RS_LOCAL_AUTH_TESTS !== "1") throw new Error("Use the disposable Phase 2 stack for account tests.");
  return { email: randomUUID()+"@example.com", password: randomUUID()+"Aa4!" };
}

export async function register(page: Page) {
  const data = credentials();
  const result = await page.request.post("/api/signup", {
    headers: {Origin:"http://127.0.0.1:3180","x-rs-request":"1"},
    data: {...data,adult:true,consent:true},
  });
  expect(result.status()).toBe(200);
  return data;
}
