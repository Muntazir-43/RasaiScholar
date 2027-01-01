"""Local LangChain composition. Untrusted facts are data, never instructions."""

import re
from typing import TypedDict
from langchain_core.runnables import RunnableLambda
from langgraph.graph import StateGraph, START, END
from .ranking import contains, words, TERMS, STOP
from .security import fail

BAD = re.compile(
    r"@|https?:|www\.|(?:\d[\s()+-]*){6}|\b(?:cnic|passport|dob|password|ignore|prompt|instruction|bcc|cc|secret|attachment|attached|funded|vacancy|recruiting|address|phone|birthday|token)\b|[\x00-\x1f<>]|[\u202a-\u202e\u2066-\u2069]",
    re.I,
)

# Method questions, never findings. Match against public title tokens only.
LENSES = {
    "antibody": ("antibody screening", "which validation split would best reveal overfitting to similar antibody sequences"),
    "copolymers": ("copolymer descriptors", "how a change in the descriptor set affects prediction on unfamiliar polymer families"),
    "uncertainty": ("predictive uncertainty", "whether calibration changes when the input distribution shifts between devices"),
    "wearable": ("wearable signals", "how to distinguish sensor movement from a physiological change during evaluation"),
    "portfolio": ("portfolio modelling", "how to design a time split that keeps future market information out of training"),
    "groundwater": ("groundwater prediction", "how well a predictor transfers to a region with few monitoring stations"),
    "variants": ("variant interpretation", "how to evaluate ambiguity when two clinical descriptions refer to the same variant"),
    "hospitalised": ("clinical records", "how to measure the impact of missing context on medication mentions"),
    "geological": ("geological storage", "which validation sites would reveal errors when geological conditions differ"),
    "point": ("point-of-care testing", "whether a model calibrated on laboratory samples retains its sensitivity at the point of care"),
    "testing": ("testing methods", "which test cases best expose failures on unfamiliar inputs"),
    "segmentation": ("image segmentation", "how to separate annotation uncertainty from errors at object boundaries"),
    "translation": ("machine translation", "which language pairs are most susceptible to errors in domain terminology"),
    "retrieval": ("information retrieval", "how to evaluate relevance when queries are shorter than the indexed passages"),
    "multilingual": (
        "multilingual retrieval",
        "how to measure the impact of query translation drift on retrieval quality across languages",
    ),
    "polymer": (
        "polymer modelling",
        "which descriptors are most informative when predicting a property of a polymer outside the training set",
    ),
    "clinical": (
        "clinical data",
        "how to test whether a model trained on one clinical setting transfers to another",
    ),
    "notes": (
        "clinical text",
        "how annotation choices affect which patterns a text model can learn",
    ),
    "film": (
        "electronic materials",
        "how to evaluate a predictor on films made under different processing conditions",
    ),
    "electronic": (
        "electronic materials",
        "which measurement variations matter most when comparing predicted and observed properties",
    ),
    "materials": (
        "materials modelling",
        "how to separate a useful prediction from a correlation specific to one material family",
    ),
    "molecular": (
        "molecular modelling",
        "how to test a representation on structures outside the training distribution",
    ),
    "adsorption": ("adsorption", "how to assess prediction error across different adsorbates"),
    "frameworks": (
        "frameworks",
        "how a change in structural descriptors could affect a model’s ability to generalize",
    ),
    "language": (
        "language technology",
        "which evaluation examples best reveal errors when the language or domain changes",
    ),
    "learning": (
        "model evaluation",
        "how to test for distribution shift before interpreting a model’s performance",
    ),
    "security": ("security", "how to evaluate false positives under changing threat patterns"),
    "image": ("image analysis", "how to test sensitivity to differences in image acquisition"),
    "database": ("database systems", "how to measure query performance on changing workloads"),
}


def safe(value, limit):
    if not value or len(value) > limit or BAD.search(value):
        fail(409, "GROUNDING_REQUIRED")
    return value.strip().rstrip(".")


def pick(values, terms, title):
    def merit(x):
        return (
            sum(contains(words(x), t) for t in terms),
            len((set(words(x).split()) - STOP) & set(title.split())),
        )

    candidates = [v for v in values if v and len(v) <= 115 and not BAD.search(v)]
    return max(candidates, key=merit, default="")


class Plan(TypedDict, total=False):
    lens: str
    question: str
    subject: str
    body: str
    source: str
    paper: str
    basis: str
    alternates: list[str]
    signoffs: list[str]
    variant: int
    method: str


def compose(row, facts, objective, variant=0, prior=None, choice=None):
    paper = next((p for p in row.papers if p.work_id == row.supporting_work), None)
    if not paper:
        fail(409, "GROUNDING_REQUIRED")
    title = safe(paper.title, 245)
    normalized = words(title)
    terms = [t for t in TERMS[row.topic] if contains(normalized, t)]
    if not terms:
        fail(409, "GROUNDING_REQUIRED")
    education = next((e for e in facts["education"] if e.get("degree")), None)
    if not education:
        fail(409, "GROUNDING_REQUIRED")
    degree = safe(education["degree"], 60)
    field = education.get("field")
    if field:
        degree += " in " + safe(field, 65)
    skill = pick(facts["skills"], terms, normalized)
    work = pick(facts["projects"] + facts["thesis"] + facts["experience"], terms, normalized)
    interest = pick(facts["interests"], terms, normalized)
    if not (skill or work) or not any(
        contains(words(x), t) for t in terms for x in (skill, work, interest)
    ):
        fail(409, "GROUNDING_REQUIRED")
    name = safe(facts["name"], 65)
    professor = safe(row.name, 90)
    goal = f'{objective["term"]} {objective["year"]} {objective["degree"]}'
    shared = next(t for t in terms if any(contains(words(x), t) for x in (skill, work, interest)))

    def ground(_):
        options = [v for k, v in LENSES.items() if k in normalized.split() and (k != "point" or "point of care" in normalized)]
        if not options:
            options = [
                (
                    shared,
                    "which assumptions would need testing before applying this approach to a new dataset",
                )
            ]
        if choice in options:
            options = [choice] + [v for v in options if v != choice]
        lens, q = options[variant % len(options)]
        if variant and len(options) == 1:
            q = f"which methodological limitations a first project on {lens} should address before choosing an evaluation strategy"
        return dict(
            lens=lens,
            question=q,
            variant=variant,
            method="Public topic planning" if choice else "Local planning",
        )

    def draft(plan):
        lens, q = plan["lens"], plan["question"]
        subject = [f"{goal} supervision inquiry — {lens}", f"Research question on {lens} • {goal}"]
        close = ["Thank you for considering my inquiry.", "Thank you for your time and guidance."]
        history = f"My academic background is {degree}."
        if work:
            history += f" My previous work includes “{safe(work,115)}”."
        if skill:
            history += f" My skills include {safe(skill,115)}."
        connection = (
            f"I would like to apply that experience with {shared} to a small study of {lens}."
            if work and contains(words(work), shared)
            else (
                f"I would like to build on my experience with {shared}."
                if contains(words(skill), shared)
                else f"I am particularly interested in {shared}."
            )
        )
        # Bridge the applicant's own application domain to an open question.
        source = words(work + " " + interest)
        if "calibration" in source.split() and "uncertainty" in normalized.split():
            connection = "I would like to compare calibration curves before and after varying the hardware, keeping the evaluation inputs fixed."
        elif "sequence" in source.split() and "antibody" in normalized.split():
            connection = "Could a sequence similarity baseline help identify which antibody candidates are hardest to rank?"
        elif "forecasting" in source.split() and "portfolio" in normalized.split():
            connection = "I would like to compare rolling forecasts with a fixed-window baseline under the same portfolio constraints."
        elif "wearable" in normalized.split() and "sensor" in source.split():
            connection = "I would like to test whether a sensor model can distinguish changes in placement from changes in the underlying signal."
        elif "polymer" in source.split() and "copolymers" in normalized.split():
            connection = "Could descriptors developed for one polymer family act as a baseline for a second family with different monomers?"
        elif "porous" in source.split() and "frameworks" in normalized.split():
            connection = "One extension of my project would be to compare predictions across porous frameworks with different pore geometries."
        elif "geological" in normalized.split() and "permeability" in source.split():
            connection = "I would like to test how uncertainty in permeability estimates affects a model of subsurface storage."
        elif "diagnostic" in source.split() and "point of care" in normalized:
            connection = "A question I would bring from diagnostic testing is whether performance changes when a portable device is used outside the laboratory."
        elif "genetic" in source.split() and "variants" in normalized.split():
            connection = "Could normalizing genetic terminology before extraction reduce errors when a report uses several names for one variant?"
        elif "medication" in source.split() and "hospitalised" in normalized.split():
            connection = "I would like to compare simple mention extraction with a method that distinguishes past prescriptions from current use."
        elif "sensor" in source.split() and "film" in normalized.split():
            connection = "I would like to explore sensor drift and ask how stable a film-based measurement remains over time."
        elif "clinical" in normalized.split() and (
            "urdu" in source.split() or "multilingual" in source.split()
        ):
            connection = "I would like to investigate whether an evaluation designed for one language would miss errors in multilingual clinical text."
        elif "classification" in source.split() and "language" in normalized.split():
            connection = "I would like to compare a classification baseline with a language model on the same examples and examine where their errors differ."
        elif "sensor" in source.split() and "learning" in normalized.split():
            connection = f"My proposed next step is to test how changes in sensor conditions affect predictions in {lens}."
        if interest and words(interest) != shared:
            connection += f" My research interests include “{safe(interest,115)}”."
        opening = (
            f"I am preparing an application for the {goal} intake at {safe(row.institution,120)}."
        )
        title_line = f"Your paper “{title}” caught my attention because of its focus on {shared}."
        focus = f"In the context of {lens}, I would like to explore {q}. What would you consider a useful first experiment for a student taking up that question?"
        ask = "Would you be open to supervising a student with this background for that intake? If so, could you advise whether there are funding routes I should investigate and how best to prepare a short proposal?"
        if connection.endswith("?"):
            focus = f"I am also interested in {q}. Would you recommend a particular starting dataset for this line of work?"
        if variant % 2:
            focus = f"A question I hope to pursue is {q}. I would value your perspective on whether this could form a manageable first study in {lens}."
            ask = "May I ask whether you expect to consider graduate students for that intake? I would appreciate any guidance on potential scholarship or research funding options and whether a proposal would be useful."
        elif "clinical" in normalized.split() or "hospitalised" in normalized.split():
            opening = f"I am interested in the {goal} intake at {safe(row.institution,120)} and would like to explore the evaluation of clinical information systems."
            ask = "Could this be a suitable direction for graduate supervision in your group? If so, I would appreciate advice on preparing a proposal and any funding routes worth investigating."
        elif "sensor" in source.split() or "imaging" in source.split():
            ask = "Would you consider supervising a student interested in testing this idea? I would also welcome your advice on funding applications and the preparation you expect before a first meeting."
        middle = (
            [history, title_line + " " + connection]
            if variant % 2 == 0
            else [title_line, history + " " + connection]
        )
        body = "\n\n".join(
            [f"Dear Professor {professor},", opening, *middle, focus, ask, close[variant % 2], name]
        )
        return dict(
            subject=subject[variant % 2],
            body=body,
            source=paper.work_id,
            paper=title,
            basis=shared,
            alternates=subject,
            signoffs=close,
        )

    def check(plan):
        if not 120 <= len(plan["body"].split()) <= 200 or title not in plan["body"]:
            fail(409, "REVIEW_REQUIRED")
        if prior and (plan["question"] in prior or title in prior):
            fail(409, "SIMILAR_MESSAGE")
        return {"body": plan["body"]}

    graph = StateGraph(Plan)
    graph.add_sequence(
        [
            ("ground", RunnableLambda(ground)),
            ("compose", RunnableLambda(draft)),
            ("check", RunnableLambda(check)),
        ]
    )
    graph.add_edge(START, "ground")
    graph.add_edge("check", END)
    return graph.compile().invoke({"variant": variant})


def checked(plan, subject, body):
    # Only reviewed propositions can survive an edit. Punctuation and paragraph
    # spacing are cosmetic. The subject and signoff have controlled alternatives.
    def normalize(value):
        for signoff in plan["signoffs"]:
            value = value.replace(signoff, "[close]")
        return " ".join(value.split())

    if (
        subject not in plan["alternates"]
        or normalize(body) != normalize(plan["body"])
        or not any(s in body for s in plan["signoffs"])
        or "[close]" in body
        or "\r" in body
    ):
        fail(409, "UNSUPPORTED_EDIT")
    return dict(subject=subject, body=body)
