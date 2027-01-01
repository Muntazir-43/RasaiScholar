const messages: Record<string, string> = {
  LIVE_DISABLED: "Live research is disabled. Choose a local fixture run.",
  CONFIRMED_PROFILE_REQUIRED: "Confirm your latest profile revision before starting research.",
  JOB_NOT_FOUND: "This run is unavailable. Choose a run from your history.",
  TERMINAL_JOB: "The job has already finished. Refresh to see its final status.",
  RETRY_BLOCKED: "This job cannot be retried. Review the original run.",
  GROUNDING_REQUIRED: "Confirm a skill or project in your profile first.",
  INELIGIBLE_MATCH: "This selection is unavailable. Review contact and eligibility.",
  DAILY_LIMIT: "The five-item daily limit has been reached.",
  BAD_ORIGIN: "Open the app at its local address and try again.",
  INVALID_CREDENTIALS: "Check your email and password and try again.",
  SIGNUP_FAILED: "We couldn’t create this account. Check your details or try signing in.",
  INVALID_INPUT: "Check your entries. Use a valid email, HTTPS links without parameters and one item per line.",
  CONSENT_REQUIRED: "Confirm your age and consent to continue.",
  INVALID_SESSION: "This session ended or changed. Sign in again to continue.",
  REAUTH_REQUIRED: "Your password didn’t match. The account is unchanged.",
  STALE_REVISION: "A newer profile was confirmed. Reload to review it before editing again.",
  KEY_REUSED: "This submission changed. Reload your saved profile before retrying.",
  RATE_LIMIT: "Too many attempts. Wait a minute and try again.",
  PDF_REQUIRED: "Choose a text-based PDF file.",
  BAD_UPLOAD: "Choose a single PDF.",
  TOO_LARGE: "The file or submission exceeds its size limit.",
  PDF_LIMIT: "Use a shorter PDF with up to 20 pages and 100,000 characters.",
  UNREADABLE_PDF: "This PDF is damaged, encrypted or unsupported.",
  NO_TEXT: "No readable text found. Scanned documents need manual entry.",
  NO_FIELDS: "No academic details recognized. Enter them manually.",
  REVIEW_MANUALLY: "This document couldn’t be processed. You can enter details manually.",
  DELETION_PENDING: "Deletion is incomplete. Sign in again to retry from Settings.",
  SIGNOUT_FAILED: "Local cookies cleared. The server couldn’t confirm sign-out.",
};

export function sessionContext() {
  return document.cookie.split("; ").find(item => item.startsWith("rs-context="))?.slice(11) ?? "";
}

export async function request<T>(path: string, context: string, body?: object, key?: string, signal?: AbortSignal): Promise<T> {
  const multi = body instanceof FormData;
  const headers: Record<string,string> = {"X-RS-Request":"1","X-RS-Context":context};
  if (!multi) headers["Content-Type"] = "application/json";
  if (key) headers["Idempotency-Key"] = key;
  const response = await fetch("/api/" + path, {
    signal, method: (path === "preferences" || path.endsWith("/selection")) && body ? "PUT" : path === "account" && body ? "DELETE" : body ? "POST" : "GET",
    headers, cache:"no-store", body: multi ? body : JSON.stringify(body),
  }).catch(() => null);
  const data = await response?.json().catch(() => null);
  if (!response?.ok && (path.startsWith("runs") || path.startsWith("outreach") || path === "preferences")) {
    const code=data?.error?.code;
    const specific: Record<string,string> = {
      RATE_LIMIT:"Research is rate limited. Check recent runs before trying again.",
      INELIGIBLE_MATCH:"This selection is no longer eligible. Reload the shortlist to review it.",
      INVALID_INPUT:"Review the destination, degree, topics and intake, then try again.",
    };
    throw new Error(specific[code] ?? messages[code] ?? "Couldn’t reach the research service. Try again.");
  }
  if (!response?.ok) throw new Error(messages[data?.error?.code] ??
    "The service is unavailable. Check your connection and try again.");
  return data;
}
