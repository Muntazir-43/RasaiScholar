const messages: Record<string, string> = {
  LIVE_DISABLED: "Live research is disabled. Choose a local fixture run.",
  CONFIRMED_PROFILE_REQUIRED: "Confirm your latest profile revision before starting research.",
  JOB_NOT_FOUND: "This run is unavailable. Choose a run from your history.",
  TERMINAL_JOB: "The job has already finished. Refresh to see its final status.",
  RETRY_BLOCKED: "This job cannot be retried. Review the original run.",
  INELIGIBLE_MATCH: "This selection is unavailable. Review contact and eligibility.",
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
  GROUNDING_REQUIRED:"Confirm a name, degree and a relevant skill or project. Remove private identifiers from the fields you use.",
  REVIEW_REQUIRED:"Prepare the current selection again. Check that your confirmed details support a concise message.",
  SIMILAR_MESSAGE:"These inquiries would be too similar. Select one lead or refine your confirmed research details.",
  DAILY_LIMIT:"Five items have been reserved for this Pakistan calendar day.",
  ALREADY_RESERVED:"An inquiry is already reserved for this professor and revision. Check Drafts.",
  UNSUPPORTED_EDIT:"The edit contains unchecked text. Use the suggested alternatives or restore the checked copy.",
  RECONNECT_REQUIRED:"Disconnect and reconnect your controlled Gmail account.",
  TEST_LIMIT:"This test allows a single recipient and one draft only.",
  INVALID_RUN:"Return to your shortlist and check your saved selection.",
  REVOCATION_PENDING:"Access has been disabled locally. Retry disconnect to finish revoking Google access.",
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
    signal, method: (path === "preferences" || path.endsWith("/selection")) && body ? "PUT" : (path === "account" || path === "oauth/gmail") && body ? "DELETE" : body ? "POST" : "GET",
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
