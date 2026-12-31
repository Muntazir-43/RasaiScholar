"""Fixture research graph. No transport, private text, or model credentials."""
from datetime import date, datetime
from typing import TypedDict
from uuid import UUID, uuid5

from langchain_core.runnables import Runnable, RunnableLambda
from langchain_core.tools import tool
from langgraph.graph import END, START, StateGraph
from pydantic import Field, ValidationError

from .contracts import Batch, Budget, Country, Match, Objective, Paper, Plan, SearchInput, Topic
from .models import Contract

VERSION = "local-catalog-1/rubric-1/plan-1"
# Synthetic faculty records and invented publication metadata only.
CATALOG = [
    ("Iris Chen", "ML", "Python", "Robust models for sparse labels"),
    ("Min Park", "ML", "PyTorch", "Learning under label noise"),
    ("Kei Mori", "ML", "Python", "Interpretable models for small datasets"),
    ("Ara Kim", "ML", "SQL", "Sampling for reliable model comparison"),
    ("Noor Lin", "ML", "R", "Uncertainty in model evaluation"),
    ("Ren Aki", "NLP", "Python", "Tokenization for low-resource languages"),
    ("Yuna Yun", "NLP", "PyTorch", "Cross-lingual retrieval with limited labels"),
    ("Wei Ren", "AI", "Python", "Planning with uncertain observations"),
    ("Tao Liu", "AI", "Python", "Reliable reasoning with sparse feedback"),
    ("Aki Ito", "Software engineering", "Java", "Regression tests for evolving services"),
    ("Bo An", "Security", "Python", "Usable privacy controls"),
    ("Yui Sato", "Computer vision", "PyTorch", "Visual features in low light"),
    ("Hana Li", "Systems", "Go", "Scheduling distributed workloads"),
    ("Lin Seo", "Databases", "SQL", "Index selection for changing workloads"),
    ("Ken Rei", "Software engineering", "Go", "Reliable release automation"),
]
RELATED = {
    "NLP": "ML", "AI": "ML", "Computer vision": "ML", "ML": "AI",
    "Software engineering": "Systems", "Systems": "Databases", "Databases": "Systems",
}
CAMPUSES = {"CN": "Jade River", "JP": "Cedar Bay", "KR": "Silver Pine"}


class Lead(Contract):
    key: str = Field(pattern=r"^F[0-9]{2}$")
    country: Country
    topic: Topic
    name: str
    skill: str
    institution: str
    title: str


def catalog(country: Country) -> dict[str, Lead]:
    return {f"F{i:02}": Lead(key=f"F{i:02}", country=country, name=name, topic=topic,
                             institution=CAMPUSES[country] + (" University", " Institute", " College")[i%3],
                             skill=skill, title=title)
            for i, (name, topic, skill, title) in enumerate(CATALOG)}


@tool(args_schema=SearchInput)
def discover(country, topics, strategy, remaining) -> list[str]:
    """Find academic leads in the local catalog for a controlled topic set."""
    allowed = set(topics)
    if strategy != "direct":
        allowed = {RELATED[t] for t in topics if t in RELATED} - allowed
    return [k for k, row in catalog(country).items() if row.topic in allowed][:remaining]


@tool(args_schema=Batch)
def verify(ids) -> list[str]:
    """Identify leads whose synthetic roster has complete affiliation evidence."""
    return [key for key in ids if key != "F10"]


@tool(args_schema=Batch)
def targeted(ids) -> list[str]:
    """Consult the secondary synthetic department roster for missing affiliations."""
    return [key for key in ids if key == "F10"]


@tool(args_schema=Batch)
def papers(ids) -> dict[str, list[str]]:
    """Resolve publication identifiers in the synthetic bibliography by exact author."""
    return {key: ["work-" + key] for key in ids}


class Choice(Contract):
    qualified: int
    missing: bool
    alternative: bool
    refinements: int


def policy(choice: Choice) -> Plan:
    if choice.refinements < 2:
        if choice.missing:
            return Plan(action="target")
        if choice.qualified < 5 and choice.alternative:
            return Plan(action="refine")
    return Plan(action="rank")


class Planner:
    # Runnable can be replaced by a reviewed structured model in an eligible mode.
    def __init__(self, model: Runnable | None = None):
        self.model = model or RunnableLambda(policy).with_types(input_type=Choice, output_type=Plan)

    def decide(self, choice: Choice) -> str:
        proposal = Plan.model_validate(self.model.invoke(choice))
        if proposal.action not in {"rank", policy(choice).action}:
            raise ValueError("Disallowed decision")
        return proposal.action


class GraphState(TypedDict):
    run: str
    revision: str
    objective: dict
    version: str
    as_of: str
    budget: dict
    strategy: str
    seen: list[str]
    hits: list[str]
    verified: list[str]
    publications: dict[str, list[str]]
    attempted: list[str]
    action: str
    reason: str
    error: str | None
    gap: str | None
    results: list[dict]


def initial(job: dict) -> GraphState:
    return GraphState(run=str(job["id"]), revision=str(job["revision_id"]),
                      objective=job["objective"], version=VERSION,
                      as_of=job["queued_at"].isoformat(), budget=job["budget"],
                      strategy="direct", seen=[], hits=[], verified=[], publications={},
                      attempted=[], action="plan", reason="validate_objective",
                      error=None, gap=None, results=[])


def grade(topic: int, experience: int) -> int:
    if any(x not in (0, 25, 50, 75, 100) for x in (topic, experience)):
        raise ValueError("Unsupported assessment")
    return (65*topic + 35*experience + 50)//100


def recent(published: date, today: date) -> bool:
    try:
        lower = today.replace(year=today.year-3)
    except ValueError:
        lower = today.replace(year=today.year-3, day=28)
    return lower <= published <= today


def rank(state: GraphState, facts: dict) -> list[dict]:
    objective = Objective.model_validate(state["objective"])
    rows = catalog(objective.country)
    checked = datetime.fromisoformat(state["as_of"])
    matches = []
    import re
    for key in sorted(set(state["verified"]) & set(state["seen"])):
        row = rows[key]
        if row.topic in objective.topics:
            topic = 75
        elif any(RELATED.get(t) == row.topic for t in objective.topics):
            topic = 50
        else:
            continue
        skill = row.skill.casefold()
        project = any(re.search(r"(?<!\w)" + re.escape(skill) + r"(?!\w)", p.casefold())
                      for p in facts["projects"])
        experience = 75 if project else 50 if skill in {s.casefold() for s in facts["skills"]} else 0
        reason = ("Direct topic" if topic == 75 else "Related subtopic") + " · "
        reason += (f"{row.skill} project" if project else
                   f"{row.skill} skill" if experience else "No documented skill overlap")
        works = [Paper(work_id=ref, title=row.title, published=date(2026, 6, 1))
                 for ref in dict.fromkeys(state["publications"].get(key, []))
                 if ref == "work-"+key and recent(date(2026, 6, 1), checked.date())][:3]
        block = ("Unverified contact" if key in {"F03", "F10"} else
                 "Not accepting" if key == "F04" else
                 "Eligibility conflict" if key == "F02" else
                 "Missing paper" if not works else None)
        matches.append(Match(
            id=uuid5(UUID(state["run"]), key), professor_id=key, name=row.name,
            institution=row.institution, topic=row.topic, topic_grade=topic,
            experience_grade=experience, fit=grade(topic, experience), reason=reason,
            checked_at=checked, source=f"Local fixture v1 / {objective.country} / {key}",
            papers=works, funding="active grant" if key=="F01" else "unknown",
            recruitment="not accepting" if key=="F04" else "recruiting" if key=="F05" else "unknown",
            eligibility="incompatible" if key=="F02" else "unknown",
            contact="unverified" if key in {"F03","F10"} else "fixture verified",
            block_reason=block))
    matches.sort(key=lambda m: (-m.fit, -m.topic_grade, m.professor_id))
    return [m.model_dump(mode="json") for m in matches[:10]]


TOOLS = {"discover": discover, "verify": verify, "target": targeted, "papers": papers}


def build_graph(facts, saver=None, *, tools=None, planner=None):
    registry = TOOLS if tools is None else tools
    planner = planner or Planner()

    def step(name):
        def advance(s: GraphState):
            if name != s["action"] or s["version"] != VERSION:
                raise ValueError("Invalid checkpoint")
            budget = Budget.model_validate(s["budget"]).model_dump()
            objective = Objective.model_validate(s["objective"])
            valid = catalog(objective.country)
            def go(action, reason, **changes):
                return dict(action=action, reason=reason, budget=budget, error=None, **changes)
            def stop(error):
                return dict(action="rank" if s["verified"] else "end", error=error,
                            gap=error, reason="stop", budget=budget)
            if name == "plan":
                return go("discover", "objective_checked")
            if name == "deduplicate":
                seen = list(dict.fromkeys(s["seen"] + s["hits"]))[:20]
                budget["screened"] = max(budget["screened"], len(seen))
                return go("verify" if seen else "assess", "unique_leads", seen=seen, hits=[])
            if name == "assess":
                alternate = any(RELATED.get(t) and RELATED[t] not in objective.topics for t in objective.topics)
                choice = Choice(qualified=len(s["verified"]),
                                missing=bool(set(s["seen"])-set(s["verified"])) and "target" not in s["attempted"],
                                alternative=alternate and "related" not in s["attempted"]
                                and len(s["seen"]) < 20, refinements=budget["refinements"])
                try:
                    action = planner.decide(choice)
                except (ValidationError, ValueError):
                    return stop("DECISION_DENIED")
                if action == "target":
                    budget["refinements"] += 1
                return go(action, {"target":"missing_affiliation", "refine":"weak_coverage",
                                   "rank":"coverage_reviewed"}[action])
            if name == "refine":
                if "related" in s["attempted"] or budget["refinements"] >= 2:
                    return go("rank", "no_new_strategy")
                budget["refinements"] += 1
                return go("discover", "related_topic", strategy="related")
            if name == "rank":
                results = rank(s, facts)
                gap = s["gap"] or ("EVIDENCE_GAP" if len(s["verified"]) < len(s["seen"])
                                    or any(not m["papers"] for m in results) else None)
                return go("persist", "weighted_fit", results=results, gap=gap)
            if name == "persist":
                return go("end", "ranked_snapshot")
            if budget["tools"] >= 16:
                return stop("BUDGET_STOP")
            if name == "discover":
                if budget["searches"] >= 3 or len(s["seen"]) >= 20 or s["strategy"] in s["attempted"]:
                    return stop("BUDGET_STOP")
                params = dict(country=objective.country, topics=objective.topics,
                              strategy=s["strategy"], remaining=20-len(s["seen"]))
                budget["searches"] += 1
            else:
                ids = [k for k in s["seen"] if k not in s["verified"]]
                if name == "papers":
                    ids = [k for k in s["verified"] if k not in s["publications"]]
                if not ids:
                    return go("assess" if name == "papers" else "papers", "no_pending_items")
                params = {"ids": ids}
            budget["tools"] += 1
            try:
                output = registry[name].invoke(params)
                if name == "discover":
                    if (not isinstance(output, list) or len(output)>params["remaining"]
                            or any(k not in valid for k in output)):
                        return stop("SCHEMA_INVALID")
                    budget["raw_hits"] += len(output)
                    return go("deduplicate", "catalog_search", hits=output,
                              attempted=s["attempted"]+[s["strategy"]])
                if not set(output).issubset(ids):
                    return stop("SCHEMA_INVALID")
                if name == "papers":
                    if not isinstance(output, dict) or any(v != ["work-"+k] for k,v in output.items()):
                        return stop("SCHEMA_INVALID")
                    return go("assess", "publication_check", publications={**s["publications"], **output})
                if not isinstance(output, list) or len(output)>len(ids):
                    return stop("SCHEMA_INVALID")
                return go("papers", "affiliation_check", verified=sorted(set(s["verified"]+output)),
                          attempted=s["attempted"]+[name])
            except (TimeoutError, ConnectionError):
                if budget["retries"] >= 2:
                    return stop("RETRY_LIMIT")
                budget["retries"] += 1
                return dict(action=name, reason="backoff", budget=budget, error="TRANSIENT")
            except (TypeError, ValueError, KeyError):
                return stop("SCHEMA_INVALID")
        return advance

    graph = StateGraph(GraphState)
    nodes = ("plan", "discover", "deduplicate", "verify", "papers", "assess",
             "target", "refine", "rank", "persist")
    graph.add_edge(START, "plan")
    for node in nodes:
        graph.add_node(node, step(node))
        graph.add_conditional_edges(node, lambda state: END if state["action"] == "end" else state["action"])
    return graph.compile(checkpointer=saver)
