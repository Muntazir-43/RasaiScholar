"""Conservative local proposals. Unlabelled text is never stored as a profile."""
import os
from decimal import Decimal
from pathlib import Path
import re
from threading import BoundedSemaphore
import subprocess
import sys

from pydantic import ValidationError
from .models import Facts, Education, Proposal
from .security import fail

SLOTS = BoundedSemaphore(2)
EMAIL = re.compile(r"[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}")
SENSITIVE = re.compile(
    r"(?i)\b(?:dob|birth|cnic|passport|address|phone|mobile|references?|referees?|"
    r"password|secret|api.key|token|ignore|instructions?|prompt|system message|"
    r"exfiltrate|send mail|override|disregard)\b|\d{5}[- ]?\d{7}[- ]?\d|\+?\d[\d ()-]{9,}\d"
)
ALIASES = {
    "full name": "name", "name": "name", "country": "country", "email": "email",
    "degree": "degree", "university": "institution", "institution": "institution",
    "graduation date": "graduation", "graduation year": "graduation", "graduation": "graduation",
    "major": "field", "field": "field", "field of study": "field",
    "gpa": "grade", "cgpa": "grade", "grade": "grade", "scale": "scale",
    "skills": "skills", "technical skills": "skills", "programming languages": "skills",
    "frameworks": "skills", "thesis topic": "thesis", "graduation date/year": "graduation",
    "work experience": "experience", "experience": "experience", "internships": "experience",
    "internship": "experience", "project": "projects", "projects": "projects",
    "research interests": "interests", "interests": "interests", "research interest": "interests",
    "thesis": "thesis", "publications": "publications", "publication": "publications",
    "awards": "awards", "achievements": "awards", "certifications": "certifications",
    "competitions": "competitions", "professional links": "links", "links": "links",
    "linkedin": "links", "github": "links", "portfolio": "links",
}
DEGREE = re.compile(r"(?i)^(B\.?S\.?c?|BS|MS|MSc|BEng|MEng|Ph\.?D\.?|Bachelor(?: of Science)?|Master(?: of Science)?)\s+(?:in\s+)?([^,|;]+)")
SINGLE = {"name", "email", "country"}


def structure(text: str) -> Proposal:
    if not text.strip():
        fail(422, "NO_TEXT")
    values = {key: None if key in SINGLE else [] for key in Facts.model_fields}
    rows = values["education"]
    uncertain, warnings = set(), set()
    section = None
    row = None

    def new_row():
        if len(rows) >= 10:
            fail(422, "REVIEW_MANUALLY")
        result = dict.fromkeys(Education.model_fields)
        rows.append(result)
        return result

    def assign(target, key, value, prefix=""):
        if len(value) > 180 or value.casefold() in {"n/a", "unknown", "none", "-", "not provided"}:
            return
        if target[key] and target[key] != value:
            uncertain.add(prefix + key)
            return
        target[key] = value

    for index, raw in enumerate(text.splitlines()):
        line = " ".join(raw.lstrip(" •—-\t").rstrip().split())
        if not line:
            continue
        if len(line) > 2000:
            section = None
            warnings.add("Some long lines need manual review.")
            continue
        if SENSITIVE.search(line):
            section = None
            warnings.add("Some sensitive or instruction-like lines were skipped.")
            continue
        label, sep, rest = line.partition(":")
        name = label.lower().strip()
        if name == "education":
            section = "education"
            if not rest.strip():
                continue
            line = rest.strip()
            sep = ""
        key = ALIASES.get(name)
        if key and (not sep or not rest.strip()):
            section = key
            continue
        if not key and not sep and section in SINGLE | set(Education.model_fields):
            key = section
            section = None
        value = rest.strip() if key and sep else line
        if not value:
            continue
        if key and sep:
            section = None
        if key in SINGLE:
            if key == "email" and not EMAIL.fullmatch(value):
                uncertain.add(key)
                continue
            assign(values, key, value)
            continue
        if EMAIL.fullmatch(line) and index < 10:
            assign(values, "email", line)
            continue
        if EMAIL.search(value):
            continue
        if not key and index == 0 and re.fullmatch(r"[^\W\d_]+(?: [^\W\d_]+){1,3}", line) and name not in {"curriculum vitae", "resume", "academic profile"}:
            assign(values, "name", line)
            uncertain.add("name")
            continue
        match = DEGREE.match(value) if not key else None
        if match:
            row = new_row()
            row["degree"], row["field"] = match.groups()
            uncertain.add(f"education.{len(rows)-1}.field")
            continue
        if not key and section == "education" and re.search(r"(?i)\b(university|institute|college)\b", line):
            key = "institution"
        if key in Education.model_fields:
            if row is None or (key == "degree" and row["degree"]):
                row = new_row()
            prefix = f"education.{len(rows)-1}."
            if key == "grade":
                parts = re.fullmatch(r"(\d+(?:\.\d+)?%?|[A-F][+-]?)(?:\s*/\s*(\d+(?:\.\d+)?))?", value)
                if not parts:
                    uncertain.add(prefix + "grade")
                    continue
                value, scale = parts.groups()
                if scale:
                    assign(row, "scale", scale, prefix)
                else:
                    uncertain.add(prefix + "grade")
            assign(row, key, value, prefix)
            continue
        if not key and sep and not line.startswith("https://"):
            section = None
            continue
        key = key or section
        if key not in values or key in SINGLE or key == "education":
            continue
        if key == "links" and not re.fullmatch(r"https://[\w.-]+(?:/[^?\s#]*)?", value):
            warnings.add("Check your professional links manually.")
            continue
        items = re.split("[,;]", value) if key in {"skills", "interests"} else [value]
        for item in items:
            item = item.strip()
            if item and len(item) <= 2000 and item not in values[key]:
                if len(values[key]) >= 30:
                    fail(422, "REVIEW_MANUALLY")
                values[key].append(item)
                if not sep:
                    uncertain.add(key)
    # Evaluate the complete pair, including scales supplied on a separate line.
    for index, entry in enumerate(rows):
        mark, scale = entry["grade"], entry["scale"]
        invalid = scale and (not re.fullmatch(r"\d+(?:\.\d+)?", scale) or Decimal(scale) <= 0)
        if mark and not mark[0].isalpha() and not invalid:
            maximum = "100" if mark.endswith("%") else scale
            invalid = maximum and Decimal(mark.rstrip("%")) > Decimal(maximum)
        if invalid:
            entry["grade"] = entry["scale"] = None
            uncertain.update({f"education.{index}.grade", f"education.{index}.scale"})
            warnings.add("Check the grade and grading scale before confirming.")
    if not any(values.values()):
        fail(422, "NO_FIELDS")
    try:
        facts = Facts.model_validate(values)
    except ValidationError:
        fail(422, "REVIEW_MANUALLY")
    missing = [k for k, v in values.items() if not v]
    for i, entry in enumerate(rows):
        missing.extend(f"education.{i}.{k}" for k, v in entry.items() if not v)
    return Proposal(facts=facts, missing=missing, uncertain=sorted(uncertain), warnings=sorted(warnings))


def extract(raw: bytes) -> Proposal:
    if not raw.startswith(b"%PDF-"):
        fail(415, "PDF_REQUIRED")
    if not SLOTS.acquire(blocking=False):
        fail(429, "RATE_LIMIT")
    try:
        result = subprocess.run(
            [sys.executable, "-I", str(Path(__file__).with_name("pdf_worker.py"))],
            input=raw, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=10,
            env={k: v for k, v in os.environ.items() if k.upper() in
                 {"SYSTEMROOT", "WINDIR", "TEMP", "TMP", "LANG"}} | {"PYMUPDF_MESSAGE": "fd:2", "PYMUPDF_LOG": "fd:2"},
        )
        if result.returncode:
            fail(422, "PDF_LIMIT" if result.returncode == 3 else "UNREADABLE_PDF")
        return structure(result.stdout.decode("utf8"))
    except (OSError, subprocess.TimeoutExpired, UnicodeError):
        fail(422, "REVIEW_MANUALLY")
    finally:
        SLOTS.release()
