// Same-origin reads only. Never replay authorization callbacks, refreshes or mutations.
export async function workspaceRead(
  method: string,
  run: () => Promise<Response>,
  report: (reason: string) => void,
) {
  if (method !== "GET") return run();
  let response: Response | undefined;
  try {
    response = await run();
    if (response.status !== 503) return response;
    // Whitelist only stable public error codes. Never log a URL, payload or identifier.
    const code = (await response.json().catch(() => null))?.error?.code;
    report(code === "AUTH_UNAVAILABLE" || code === "DATABASE_UNAVAILABLE" ? code : "UPSTREAM");
  } catch (error) {
    if (!(error instanceof TypeError || (error instanceof Error && error.name === "TimeoutError"))) throw error;
    report(error instanceof TypeError ? "CONNECTION" : "TIMEOUT");
  }
  await new Promise(resolve => setTimeout(resolve, 250));
  return run();
}
