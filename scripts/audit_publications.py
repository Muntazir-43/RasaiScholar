"""Independent title/author checks. Run only on the opted-in public evaluation outputs."""
import argparse
from html import unescape
import json
from pathlib import Path
import re
import time
from unicodedata import normalize
from urllib.parse import quote

import httpx


def normalized(text):
    text = re.sub(r"<[^>]+>", "", unescape(text)).lower()
    return "".join(x for x in normalize("NFKD", text) if x.isalnum())


def compare(row, paper, metadata):
    title = any(normalized(t) == normalized(paper["title"]) for t in metadata.get("title", []))
    author = any(
        normalized(" ".join([entry.get("given", ""), entry.get("family", "")]))
        == normalized(row["name"])
        for entry in metadata.get("author", [])
    )
    return {"title": title, "author": author}


def fetch(client, doi):
    with client.stream("GET", "https://api.crossref.org/works/" + quote(doi, safe="/")) as response:
        if response.status_code in (403, 429):
            raise SystemExit("Stopped at provider limit")
        if response.status_code != 200:
            return {"status": response.status_code}
        data = bytearray()
        for chunk in response.iter_bytes(16384):
            data.extend(chunk)
            if len(data) > 2_000_000:
                return {"status": "size limit"}
        record = json.loads(data)["message"]
        if record["DOI"].casefold() != doi.casefold():
            return {"status": "DOI mismatch"}
        return record


def audit(directory, groups):
    with httpx.Client(timeout=10, follow_redirects=False, trust_env=False,
                      headers={"User-Agent":"RasaiScholarMetadataAudit/1.0"}) as client:
        seen = {}
        for group in groups:
            source = directory / (group + ".json")
            target = directory / ("check-" + group + ".json")
            if target.exists():
                raise SystemExit("Audit exists, preserve the first observation")
            results = []
            for row in json.loads(source.read_text(encoding="utf8"))["rows"]:
                checks = {}
                for paper in row["papers"]:
                    doi = (paper["doi"] or "").removeprefix("https://doi.org/")
                    key = paper["work_id"]
                    if not re.fullmatch(r"10\.[0-9]{4,9}/[^\s]{1,270}", doi):
                        checks[key] = {"status": "no DOI"}
                        continue
                    if doi not in seen:
                        if len(seen) >= 150:
                            raise SystemExit("Audit request limit")
                        time.sleep(1.15)
                        try:
                            seen[doi] = fetch(client, doi)
                        except (httpx.HTTPError, KeyError, TypeError, ValueError):
                            seen[doi] = {"status": "unavailable"}
                    obj = seen[doi]
                    checks[key] = obj if "status" in obj else compare(row, paper, obj)
                results.append(dict(author=row["author"], checks=checks))
            target.write_text(json.dumps(results,indent=2),encoding="utf8")
            print(group, len(results), len(seen),flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("groups", nargs="+",choices=[
        f"{kind}-{c}" for kind in ("unseen","development") for c in ("KR","JP","CN")
    ])
    parser.add_argument("--public-metadata", action="store_true", required=True)
    args = parser.parse_args()
    audit(Path(__file__).resolve().parents[1] / ".cache/p7-qa", args.groups)
