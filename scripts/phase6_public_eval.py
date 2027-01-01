"""One explicit free-tier evaluation. Fixed nonpersonal prompts, no applicant input."""

import argparse
import json
from pathlib import Path

import httpx
from dotenv import dotenv_values
from langchain_core.runnables import RunnableLambda

ROOT = Path(__file__).resolve().parents[1]
MODEL = "gemini-3.5-flash-lite"
PROMPT = """Generate four independent research question fragments for prospective graduate
students in this order: modelling electronic films, molecular adsorption, multilingual
clinical retrieval, polymer descriptors. For each, identify a different concrete
methodological uncertainty. Begin each with 'how' or 'which', use 12 to 22 words
and no trailing punctuation. Do not reference people, papers, claims or funding.
Return a JSON array of four strings."""


def evaluate(_):
    settings = dotenv_values(ROOT / ".env", interpolate=False, encoding="utf-8-sig")
    if settings.get("RASAISCHOLAR_GEMINI_MODEL") != MODEL:
        raise ValueError()
    response = httpx.post(
        "https://generativelanguage.googleapis.com/v1beta/models/" + MODEL + ":generateContent",
        json={
            "contents": [{"parts": [{"text": PROMPT}]}],
            "generationConfig": {"responseMimeType": "application/json", "maxOutputTokens": 1500},
        },
        headers={"x-goog-api-key": settings["RASAISCHOLAR_GEMINI_API_KEY"]},
        trust_env=False,
        timeout=25,
        follow_redirects=False,
    )
    print("Evaluation HTTP", response.status_code)
    response.raise_for_status()
    doc = response.json()
    usage = doc["usageMetadata"]
    print("Usage", usage["promptTokenCount"], usage["totalTokenCount"])
    parts = doc["candidates"][0]["content"]["parts"]
    ideas = json.loads(parts[-1]["text"])
    if (
        not isinstance(ideas, list)
        or len(ideas) != 4
        or any(
            not isinstance(q, str)
            or not q.startswith(("how ", "which "))
            or len(q) > 200
            or not q.replace(" ", "").replace("-", "").isalpha()
            for q in ideas
        )
    ):
        raise ValueError()
    return ideas


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--confirmed-free", action="store_true", required=True)
    parser.parse_args()
    try:
        for question in RunnableLambda(evaluate).invoke(None):
            print(question)
    except Exception:
        raise SystemExit("No reviewed suggestions. No fallback or retry.") from None
