"""Offline configuration inspection. No network calls or credentials in output."""
import re
from pathlib import Path

from dotenv import dotenv_values

from .config import ROOT

REDIRECT = "http://127.0.0.1:3000/api/oauth/gmail/callback"
MODEL = "gemini-3.5-flash-lite"


def populated(value: str) -> bool:
    return bool(value) and not re.search(r"\s|[<>$]|placeholder|your_|changeme", value, re.I)


def check(path: Path) -> int:
    try:
        # Inspect only the specified file, without shell overrides or interpolation.
        values = dotenv_values(path, encoding="utf-8-sig", interpolate=False)
    except (OSError, UnicodeError):
        print("Configuration file unreadable")
        return 1

    def setting(name: str) -> str:
        return values.get("RASAISCHOLAR_" + name) or ""

    checks = {
        "Google web client ID format": bool(re.fullmatch(
            r"[0-9]+-[a-zA-Z0-9_-]+\.apps\.googleusercontent\.com", setting("GOOGLE_CLIENT_ID")
        )),
        "Google client secret present": populated(setting("GOOGLE_CLIENT_SECRET")),
        "Approved development redirect": setting("GOOGLE_REDIRECT_URI") == REDIRECT,
        "Gemini key present": populated(setting("GEMINI_API_KEY")),
        "Reviewed Gemini model": setting("GEMINI_MODEL") == MODEL,
        "Provider secrets kept out of public settings": not any(
            name.upper().startswith("NEXT_PUBLIC_") and value and (
                any(term in name.upper() for term in ("GOOGLE", "GEMINI", "OPENALEX"))
                or value in (setting("GOOGLE_CLIENT_SECRET"), setting("GEMINI_API_KEY"))
            ) for name, value in values.items()
        ),
    }
    print("File checks only. No provider access tested.")
    for label, passed in checks.items():
        print("OK" if passed else "CHECK", label)
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(check(ROOT / ".env"))
