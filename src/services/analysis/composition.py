import re
from collections import defaultdict
from uuid import NAMESPACE_URL, uuid5

from api.schemas.canonical import Conflict, Question, Requirement
from src.agents.models.structure.analyser import ProjectSummary

from .rules import ACCEPTANCE

# Each prompt is suppressed when the source already mentions its decision.
GAPS = {
    "website_and_web_application": (
        "Site structure",
        r"pages?|sections?|sitemap|one.page",
        "Which pages or sections should the site include?",
    ),
    "mobile_application": (
        "Target platforms",
        r"android|ios|iphone|cross.platform",
        "Which devices and operating systems must the app support?",
    ),
    "general_software_or_internal_tool": (
        "User roles",
        r"roles?|admins?|managers?|employees?|users?|staff|operators?",
        "Who will use the tool and what must each role do?",
    ),
    "dashboard_and_data_product": (
        "Data sources",
        r"bigquery|snowflake|postgres|data source|csv|database|excel|sheets?|warehouse|api|pull from",
        "Which sources should supply the data?",
    ),
    "ui_ux_or_graphic_design": (
        "Delivery formats",
        r"formats?|svg|png|pdf|figma|jpeg|psd|vector",
        "Which file formats and sizes do you need?",
    ),
    "marketing_and_content_work": (
        "Target audience",
        r"audience|target(?:ing)?|readers?|customers?|subscribers?|aimed at|for (?:(?:new|young|local|working|first.time) )?(?:students|families|teens|parents|businesses|professionals|founders)",
        "Who should the campaign or content reach?",
    ),
    "business_or_operational_project": (
        "Process owner",
        r"owner|leads?|coordinat\w*|responsible|manag\w*",
        "Who will own the process and approve changes?",
    ),
    "other": (
        "Intended outcome",
        r"goal|objective|outcome|aim|purpose",
        "What outcome should the work achieve?",
    ),
}
LABELS = {
    "website_and_web_application": "Website or web application",
    "mobile_application": "Mobile application",
    "general_software_or_internal_tool": "Software or internal tool",
    "dashboard_and_data_product": "Dashboard or data product",
    "ui_ux_or_graphic_design": "Design",
    "marketing_and_content_work": "Marketing or content",
    "business_or_operational_project": "Business or operations",
    "other": "Project",
}


HANDOFF = {
    "website_and_web_application": ("site copy and images", "pages and forms"),
    "mobile_application": (
        "app content and test accounts",
        "app flows on supported devices",
    ),
    "general_software_or_internal_tool": (
        "sample records and access",
        "user workflows",
    ),
    "dashboard_and_data_product": (
        "source data and access",
        "figures against the source data",
    ),
    "ui_ux_or_graphic_design": (
        "brand assets and references",
        "design files at the requested sizes",
    ),
    "marketing_and_content_work": (
        "source material and brand guidance",
        "copy for publication",
    ),
    "business_or_operational_project": ("project inputs", "operational handoff"),
    "other": ("source materials", "final deliverables"),
}


def gaps(category: str, rows: list[Requirement]) -> list[Requirement]:
    missing = []
    inputs, output = HANDOFF[category]

    def add(label, question, kind="other", priority="medium"):
        missing.append(
            Requirement(
                id=str(uuid5(NAMESPACE_URL, f"briefready:gap:{label}")),
                status="missing",
                statement=label,
                category=kind,
                priority=priority,
                provenance="gap",
                scope_qualifier="unknown",
                source_quote=None,
                start_offset=None,
                end_offset=None,
                clarification_question=question,
            )
        )

    known = {r.category for r in rows if r.scope_qualifier != "excluded"}
    text = " ".join(r.statement for r in rows if r.scope_qualifier != "excluded")
    if not any(
        (
            r.category in {"functional", "integration"}
            or re.match(
                r"^(?:please )?(?:rebuild|redesign|build|create|develop|design)\b",
                r.statement,
                re.IGNORECASE,
            )
        )
        and r.scope_qualifier == "required"
        for r in rows
    ):
        add(
            "Core deliverables",
            "What must be delivered in the first release or handoff?",
            "functional",
            "high",
        )
    if not rows:
        return missing
    label, pattern, question = GAPS[category]
    if category == "business_or_operational_project" and re.search(
        r"\bwill approve\b", text, re.IGNORECASE
    ):
        question = "Who will coordinate the work before final approval?"
    if not re.search(rf"\b(?:{pattern})\b", text, re.IGNORECASE):
        add(
            label,
            question,
            "platform" if category == "mobile_application" else "other",
            "high",
        )
    if category == "website_and_web_application" and not any(
        r.category in {"functional", "integration"}
        and not re.fullmatch(
            r"(?:(?:we need|build|create|design|make) )?(?:an? )?(?:website|site|web app)",
            r.statement,
            re.IGNORECASE,
        )
        for r in rows
    ):
        add(
            "Visitor actions",
            "What should visitors be able to do beyond reading the pages?",
            "functional",
            "medium",
        )
    if "timeline" not in known and not re.search(
        r"\b(?:deadline|due date)\b", text, re.IGNORECASE
    ):
        add("Delivery date", "When is the final delivery due?", "timeline", "high")
    if "budget" not in known:
        add("Budget", "What budget range is available?", "budget")
    if "responsibility" not in known and category != "business_or_operational_project":
        add(
            "Responsibilities",
            f"Who will supply the {inputs}, and who will review the work?",
            "responsibility",
        )
    if not ACCEPTANCE.search(text):
        add(
            "Acceptance criteria",
            f"Which checks should we use to approve the {output}?",
            "constraint",
            "low",
        )
    return missing


def questions(rows: list[Requirement], conflicts: list[Conflict]) -> list[Question]:
    ranks = {
        "timeline": 2,
        "budget": 3,
        "responsibility": 4,
        "constraint": 5,
        "non_functional": 6,
    }
    linked = set()
    grouped = defaultdict(list)
    for c in conflicts:
        linked.update(c.requirement_ids)
        first = next(r for r in rows if r.id == c.requirement_ids[0])
        grouped[-1, first.clarification_question].extend(c.requirement_ids)
    for r in rows:
        if r.id not in linked and r.status != "confirmed" and r.clarification_question:
            rank = (
                0
                if r.status == "missing" and r.category == "platform"
                else ranks.get(r.category, 0)
            )
            if r.scope_qualifier == "conditional":
                rank = 2
            elif r.scope_qualifier == "optional":
                rank = 5
            elif r.category == "non_functional" or r.statement == "Visitor actions":
                rank = 4
            elif r.status == "missing" and r.category == "constraint":
                rank = 8
            grouped[rank, r.clarification_question].append(r.id)
    return [
        Question(
            requirement_ids=list(dict.fromkeys(grouped[rank, q])),
            question=q,
            priority="high" if rank <= 2 else "medium" if rank <= 4 else "low",
        )
        for rank, q in sorted(grouped, key=lambda key: key[0])[:5]
    ]


def compose(category: str, rows: list[Requirement], asks: list[Question]):
    sections = defaultdict(dict)
    deliverables = []
    destinations = {
        "responsibility": "Responsibilities",
        "timeline": "Schedule",
        "budget": "Budget",
        "platform": "Constraints",
        "constraint": "Constraints",
        "non_functional": "Constraints",
    }
    for r in rows:
        if r.status != "confirmed":
            heading = "Open decisions"
        elif r.scope_qualifier == "excluded":
            heading = "Excluded scope"
        elif r.scope_qualifier != "required":
            heading = "Open decisions"
        else:
            heading = destinations.get(r.category, "Confirmed scope")
        key = r.statement.casefold()
        if heading == "Confirmed scope":
            key = re.sub(
                r"^(?:(?:we need|add|include|create) )?(?:the |an? )?(.+?)(?: is (?:needed|required))?$",
                r"\1",
                key,
            )
        if key not in sections[heading]:
            sections[heading][key] = re.sub(r"[ \t]*[\r\n]+[ \t]*", " ", r.statement)
            if heading == "Confirmed scope" and r.checklist_eligible:
                deliverables.append(r.id)

    def value(key):
        return " · ".join(sections[key].values()) or None

    summary = ProjectSummary(
        category=category,
        title=LABELS[category],
        description=value("Confirmed scope") or "To be confirmed",
        timeline=value("Schedule"),
        budget=value("Budget"),
    )
    brief = [f"Project overview — {summary.title}"]
    for heading in (
        "Confirmed scope",
        "Constraints",
        "Responsibilities",
        "Schedule",
        "Budget",
        "Excluded scope",
        "Open decisions",
    ):
        lines = list(sections[heading].values())
        if not lines and heading != "Confirmed scope":
            continue
        if heading == "Open decisions":
            heading += " — To be confirmed"
        brief.append(
            heading
            + "\n"
            + ("\n".join("- " + line for line in lines) or "To be confirmed")
        )
    if asks:
        brief.append(
            "Client questions\n"
            + "\n".join(f"{i}. {q.question}" for i, q in enumerate(asks, 1))
        )
    return summary, deliverables, "\n\n".join(brief)
