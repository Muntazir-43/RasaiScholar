"""Local, explainable assessment. Neither applicant text nor extracted features go to Cloud."""

import json
import re
from datetime import date, timedelta
from unicodedata import normalize
from uuid import uuid5

from .config import ROOT
from .contracts import Match, Paper, Scholarship
from .openalex import SEEDS
from .official import REGISTRY
from .research import grade, recent

ROUTES = [
    Scholarship.model_validate(row)
    for row in json.loads((ROOT / "supabase/seed/routes-v1.json").read_text(encoding="utf8"))
]

TERMS = {
    "ML": (
        "machine learning",
        "deep learning",
        "reinforcement learning",
        "neural network",
        "neural networks",
        "federated learning",
        "random forest",
        "gradient boosting",
    ),
    "NLP": (
        "natural language processing",
        "nlp",
        "language model",
        "language models",
        "text classification",
        "machine translation",
        "sentiment analysis",
    ),
    "AI": ("artificial intelligence", "generative ai", "large language model", "ai"),
    "Security": ("cybersecurity", "cyber security", "intrusion detection", "network security"),
    "Software engineering": ("software engineering", "software testing", "fault localization"),
    "Databases": ("database systems", "database", "databases", "query optimization"),
    "Systems": ("distributed systems", "distributed computing", "edge computing"),
    "Computer vision": (
        "computer vision",
        "object detection",
        "image segmentation",
        "image classification",
        "visual recognition",
    ),
}
STOP = set(
    "with using based towards from study analysis approach learning model models data system systems methods research deep network networks machine engineering computational results development project".split()
)


def words(value):
    return " ".join(re.findall(r"[a-z0-9]+", normalize("NFKD", value).casefold()))


def alias(value):
    return "".join(ch for ch in normalize("NFKD", value).casefold() if ch.isalnum())


def contains(text, term):
    return " " + term + " " in " " + text + " "


# Publisher metadata disagrees with the OpenAlex display name on these exact
# author/work pairs. Keep the lead visible but require fresh manual resolution.
DISPUTED = {
    "A5010693174": {"W4400486570", "W4400209938"},
    "A5049100391": {"W4399431381", "W4406324010", "W7236847349"},
}


def disputed(author, work):
    return work in DISPUTED.get(author, ())


def publication(paper):
    # Notices and dataset deposits are not primary papers. A correction must not
    # corroborate its own article even if its title repeats every query term.
    return not (
        re.match(r"^(?:(?:author|publisher) )?(?:correction|corrigendum|erratum|retraction|withdrawn|retracted|expression of concern)\b", words(paper.title))
        or (paper.doi or "").lower().startswith("https://doi.org/10.5061/dryad.")
    )


def _keywords(text):
    # Only compare public vocabulary locally. A generic topic word alone is not a domain.
    return {
        w.removesuffix("s") if w.endswith("s") and not w.endswith(("is", "ss")) else w
        for w in words(text).split()
        if w.isalpha() and len(w) >= 5 and w not in STOP
    }


def assess(papers, objective, facts):
    best = (0, 0, 0, "No supported title overlap with the selected topics.", None)
    interests = words(" ".join(facts.get("interests", [])))
    background = [
        (75, "project or research", facts.get("projects", []) + facts.get("thesis", []) + facts.get("publications", [])),
        (50, "skill or experience", facts.get("skills", []) + facts.get("experience", [])),
        (25, "academic field", [e.get("field") or "" for e in facts.get("education", [])]),
    ]
    for topic in objective["topics"]:
        evidence = {}
        titles = set()
        for paper in papers:
            if not publication(paper):
                continue
            terms = [t for t in TERMS[topic] if contains(words(paper.title), t)]
            key = (paper.doi or paper.work_id).casefold()
            title = words(paper.title)
            if terms and key not in evidence and title not in titles:
                evidence[key] = (paper, terms)
                titles.add(title)
        for paper, terms in evidence.values():
            # Keep a title anchor for the method. Auxiliary tags cannot establish one.
            excluded = _keywords(" ".join(TERMS[topic])) | {"language", "using", "method", "application", "approach", "performance"}
            title_terms = _keywords(paper.title) - excluded
            tags = _keywords(" ".join(paper.context)) - excluded - title_terms
            # "Materials" often comes from "Materials and methods" in unrelated
            # abstracts. Require an independent domain cue before crediting it.
            if not (title_terms | tags) & {"polymer","chemistry","electronic","molecular","concrete","framework","alloy","copolymer","fabrication","semiconductor"}:
                tags.discard("material")
            interests_shared = _keywords(interests) & (title_terms | tags)
            direct = any(contains(interests, t) for t in terms)
            repeated = len(evidence) > 1
            alignment = 50 + 25 * int(repeated) + 25 * int(direct and bool(interests_shared))
            experience = 0
            why = "No confirmed experience matches this method or its context."
            context = set(interests_shared)
            for score, label, entries in background:
                for entry in entries:
                    match = next((t for t in terms if contains(words(entry), t)), None)
                    extra = _keywords(entry) & (title_terms | tags)
                    # A related domain without the method provides weaker evidence.
                    points = score if match else min(50, score) if extra else 0
                    if match and len(extra) >= 2:
                        points = min(100, points + 25)
                    if points > experience:
                        experience = points
                        context = interests_shared | extra
                        why = f"Confirmed {label} overlaps on “{match or min(extra)}”."
            reason = f"{topic} · Title mentions “{terms[0]}”. "
            if repeated:
                reason += f"{len(evidence)} distinct titles support this topic. "
            if context:
                reason += "Shared context includes " + ", ".join(sorted(context)[:3]) + ". "
                if context & tags:
                    reason += "Uses abstract terms. "
            result = (grade(alignment, experience), alignment, experience, reason + why, paper.work_id)
            if result[:3] > best[:3]:
                best = result
    return best


def signals(kind, hiring, eligible):
    # Only explicit structured assertions from independently checked notices qualify.
    return dict(
        funding={"grant": "active grant", "vacancy": "funded opening"}.get(kind, "unknown"),
        recruitment={"closed": "not accepting", "open": "recruiting"}.get(hiring, "unknown"),
        eligibility="incompatible" if eligible == "excluded" else "unknown",
    )


def review(row, now):
    item = row.evidence
    if (
        now - row.checked_at > timedelta(days=30)
        or item
        and (
            item.checked_at > now + timedelta(minutes=3)
            or now - item.checked_at > timedelta(days=30)
            or item.expires
            and item.expires < now.date()
        )
    ):
        row.identity = "stale"
        row.contact = "unverified"
        row.funding = row.recruitment = row.eligibility = "unknown"
        if item:
            item.email = None
        return "Stale evidence"
    if (disputed(row.professor_id, row.source_work)
        or any(disputed(row.professor_id, p.work_id) for p in row.papers)):
        row.identity, row.evidence, row.contact = "conflict", None, "unverified"
        return "Publication attribution is disputed"
    if row.identity != "professor" or not item or not item.role:
        return "Official faculty identity required"
    if not item.email or row.contact != "verified":
        return "Official professional email required"
    if row.recruitment == "not accepting" or row.eligibility == "incompatible":
        return "Recruitment or eligibility restriction"
    if row.topic_grade < 50 or not any(
        p.work_id == row.supporting_work and publication(p) and recent(p.published, now.date()) for p in row.papers
    ):
        return "Recent topic evidence required"
    return None


def routes(country, now):
    return [
        r.model_copy(
            update={
                "status": (
                    "stale"
                    if (now.date() - r.checked).days > 30
                    else "expired" if r.closes and r.closes < now.date() else "review cycle"
                )
            }
        )
        for r in ROUTES
        if r.country == country
    ]


def opportunity(evidence, objective, now, notices):
    """Curated, dated assertions tied to the exact reviewed faculty page and intake."""
    empty = signals(None, None, None)
    if not evidence:
        return empty
    current = [
        n
        for n in notices
        if n["url"] == evidence["url"]
        and n["degree"] == objective["degree"]
        and n["term"] == objective["term"]
        and n["year"] == objective["year"]
        and n["quote"].strip()
        and 0 <= (now.date() - date.fromisoformat(n["checked"])).days <= 30
        and now.date() <= date.fromisoformat(n["expires"])
    ]
    if len(current) != 1:
        return empty
    n = current[0]
    evidence["snippet"] += " · " + n["quote"]
    evidence["basis"] += " · Notice checked " + n["checked"] + " through " + n["expires"]
    evidence["expires"] = min(
        date.fromisoformat(n["expires"]), date.fromisoformat(n["checked"]) + timedelta(days=30)
    )
    return signals(n["award"], n["hiring"], n["eligibility"])


# Only enter a notice after manual review of explicit text on the linked source.
# None of the initial four records substantiated a dated opportunity.
NOTICES = ()


def project(job, state, facts, now):
    country = job["objective"]["country"]
    rows = []
    for lead in state["leads"]:
        author = lead["author"]
        parsed = map(Paper.model_validate, state["papers"].get(author, []))
        papers = [p for p in parsed if recent(p.published, now.date()) and publication(p)]
        conflict = (author in state.get("conflicts", []) or disputed(author, lead["paper"]["work_id"])
                    or any(disputed(author, p.work_id) for p in papers))
        if conflict:
            papers = []
        fit, topic, experience, reason, work = assess(papers, job["objective"], facts)
        if conflict:
            reason = "Publication attribution is disputed. Review the author and original source."
        verdict = state.get("verdicts", {}).get(author, {})
        evidence = dict(verdict["evidence"]) if verdict.get("evidence") else None
        if evidence:
            mapping = next((r for r in REGISTRY.values() if r["url"] == evidence["url"]), {})
            if job["objective"]["degree"] not in mapping.get("degrees", ["MS", "PhD"]):
                evidence["email"] = None
                evidence["basis"] += " · Supervision at this degree level is unconfirmed."
        identity = verdict.get("identity", "author")
        if conflict:
            identity, evidence = "conflict", None
        row = Match(
            id=uuid5(job["id"], author),
            professor_id=author,
            name=lead["name"],
            institution=SEEDS[country][lead["institution"]][0],
            institution_id=lead["institution"],
            source_work=lead["paper"]["work_id"],
            topic=lead["topic"],
            topic_grade=topic,
            experience_grade=experience,
            fit=fit,
            reason=reason,
            supporting_work=work,
            **opportunity(evidence, job["objective"], now, NOTICES),
            identity=identity,
            evidence=evidence,
            contact="verified" if evidence and evidence.get("email") else "unverified",
            checked_at=lead["checked_at"],
            source="OpenAlex",
            papers=papers,
            block_reason=None,
        )
        rows.append(row)
    # An identical name never merges two different author IDs. Hold both for review.
    for row in rows:
        if any(
            other is not row
            and alias(other.name) == alias(row.name)
            and row.institution_id == other.institution_id
            for other in rows
        ):
            row.identity, row.evidence, row.contact = "conflict", None, "unverified"
            row.funding = row.recruitment = row.eligibility = "unknown"
        row.block_reason = review(row, now)
    rows.sort(key=lambda r: (-r.fit, -r.topic_grade, r.identity != "professor", r.professor_id))
    return [r.model_dump(mode="json") for r in rows[:10]]
