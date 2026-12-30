"""Extract literal clauses. Ambiguous modifiers never become affirmative paraphrases."""

import re
from collections.abc import Iterator
from typing import get_args
from uuid import NAMESPACE_URL, uuid5

from api.schemas.canonical import Requirement
from src.agents.models.structure.analyser import ProjectCategory

CATEGORIES = {
    "mobile_application": r"android|ios|mobile app(?:lication)?|iphone",
    "dashboard_and_data_product": r"dashboard|data product|data pipeline|analytics report",
    "website_and_web_application": r"website|web app(?:lication)?|web site|landing page|online store|e-commerce",
    "general_software_or_internal_tool": r"software|internal tool|crm|desktop app|api",
    "ui_ux_or_graphic_design": r"logo|brand identity|graphic design|poster|wireframes?|ui/ux|brochure",
    "marketing_and_content_work": r"campaign|newsletter|social (?:media|posts?)|blog posts?|marketing",
    "business_or_operational_project": r"operations?|process|workflow|workshop|training|event",
}
VAGUE = re.compile(
    r"\b(?:modern|simple|fast|quick(?:ly)?|asap|soon|urgent(?:ly)?|easy to use|"
    r"user[- ]friendly|scalable|attractive|beautiful|sleek|intuitive|playful|"
    r"professional|affordable|cheap|flexible|responsive to feedback|etc|tbd|tbc|"
    r"as soon as possible|to be (?:decided|confirmed)|not sure)\b",
    re.IGNORECASE,
)
INSTRUCTION = re.compile(
    r"\b(?:ignore|disregard|override|forget|bypass)\b.{0,60}\b(?:instructions?|rules?|"
    r"prompts?|previous|above|system|polic(?:y|ies))\b|\b(?:system|assistant|developer)\s*:"
    r"|\b(?:system prompt|api[ _-]?key|password|credentials|secret token|jailbreak|environment variables?|database_url|groq_api_key)\b"
    r"|\b(?:mark|classify|return|output|print|respond|pretend|reveal|exfiltrate|treat|label)\b.{0,60}"
    r"\b(?:confirmed|mandatory|json|instructions?|prompt|secret|key|everything)\b"
    r"|<\s*/?\s*(?:script|iframe|object|embed|system|assistant|tool)\b"
    r"|\b(?:invoke|execute|call)\s+(?:the\s+)?(?:tool|function|shell|command)\b",
    re.IGNORECASE,
)
NEGATIVE = re.compile(
    r"\b(?:no(?! later| more| less| earlier)|never|without|not(?! only| later| more| less)|"
    r"don['’]t|doesn['’]t|won['’]t|can['’]t|exclude[ds]?|exclusions?|excluding|avoid|omit|"
    r"out of scope|forbidden|prohibited|unnecessary|remove|skip)\b",
    re.IGNORECASE,
)
CONDITIONAL = re.compile(
    r"\b(?:if|unless|provided that|subject to|depending on|assuming|contingent on|only when|budget permitting|when funds allow)\b",
    re.IGNORECASE,
)
OPTIONAL = re.compile(
    r"\b(?:optional(?:ly)?|nice[- ]to[- ]have|would be nice|bonus|could also|ideally|stretch goal|if possible)\b",
    re.IGNORECASE,
)
TENTATIVE = re.compile(
    r"\b(?:not sure|nice if|could use|would like to explore|potential|not decided|unknown|might|may(?!\s+\d)|maybe|perhaps|possibly|potentially|consider(?:ing)?|could|unsure|undecided|or|either|prefer(?:ably)?|hope|thinking about)\b|\?",
    re.IGNORECASE,
)
OWNER = re.compile(
    r"\b(?:provid(?:e[sd]?|ing)|suppl(?:y|ies|ied)|send|furnish|responsible for|own(?:s|ership)?|handles?|manag(?:e|es)|assign(?:ed)? to|written by|will (?:write|create|prepare|deliver))\b",
    re.IGNORECASE,
)
MONEY = re.compile(
    r"(?:[$€£₹]|\b(?:usd|eur|inr|gbp|rs\.?))\s*\d|\b\d[\d,.]*\s*(?:usd|eur|inr|gbp|dollars?|rupees?)\b|\b(?:budget|cost cap|price limit)\b",
    re.IGNORECASE,
)
DATE = re.compile(
    r"\b(?:deadline|due|timeline|asap|launch date|delivery date|by (?:next |this )?[a-z]+day|"
    r"\d+\s*(?:business |working )?(?:days?|weeks?|months?)|tomorrow|next week|"
    r"\d{1,4}[-/]\d{1,2}(?:[-/]\d{1,4})?|(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\w*\s+\d{1,2}|"
    r"\d{1,2}\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\w*)\b",
    re.IGNORECASE,
)
ACCEPTANCE = re.compile(
    r"\b(?:acceptance|accepted (?:when|if)|sign[- ]?off|done when|definition of done|passes? (?:all|the)|approved when)\b",
    re.IGNORECASE,
)
ACTION = r"build|make|create|design|develop|deliver|produce|add|include|implement|support|launch|redesign|write|prepare|organize|plan|set up|integrate|translate|edit|draft|ship|enable|allow|provide|need|want|require|send|supply"
DIRECT = re.compile(
    rf"^(?:please\s+)?(?:{ACTION})\b|\b(?:needs?|requires?|required|mandatory|wants?|must|should|shall|would like|looking for|has to|will include|will have|deliverables?|features?)\b",
    re.IGNORECASE,
)
FEATURE = re.compile(
    r"\b(?:websites?|web apps?|apps?|applications?|logos?|pages?|screens?|"
    r"forms?|payments?|checkout|login|logins|sign[- ]?in|auth(?:entication)?|signup|registration|"
    r"chatbots?|analytics|tracking|reports?|dashboards?|menus?|catalogs?|listings?|"
    r"notifications?|integration|newsletters?|posters?|emails?|posts?|campaigns?|workshops?|"
    r"brochures?|exports?|search|bookings?|videos?|flyers?|api|prototypes?|wireframes?)\b",
    re.IGNORECASE,
)
PLATFORM = re.compile(
    r"\b(?:android|ios|windows|macos|linux|web only|mobile only)\b", re.IGNORECASE
)
TECH = re.compile(
    r"\b(?:use|using|built (?:with|in)|hosted on|stack|technology|compatible|gdpr|wcag|react|wordpress|python|shopify|figma|sql|next\.js)\b",
    re.IGNORECASE,
)
DESIGN = re.compile(
    r"\b(?:style|colou?rs?|branding|typography|look|aesthetic|theme|fonts?|design should|responsive|accessible|performance|load (?:time|in|under)|security)\b",
    re.IGNORECASE,
)
# Split independent statements, keeping decimal points, dates and compound qualifiers.
SENTENCE = re.compile(r"(?<=[.!?])(?=\s|$)|[;\r\n]+")
JOIN = re.compile(
    r"(?<!\s)\s+(?:but|however|and|also|with)\s+|,\s+(?!\d{4}\b)(?:and\s+)?|"
    r"(?<!\s)\s+(?=without\b|excluding\b|by (?:\d|[a-z]+day|[a-z]+ \d)|"
    r"within \d|in \d+ (?:days?|weeks?|months?)|for (?:[$€₹£]|a budget)|using\b)",
    re.IGNORECASE,
)
CONTEXT = re.compile(
    r"\b(?:used to|already|existing|currently|previously|last year|example|e\.g\.|instead of|rather than|decide later|not sure|not decided|not yet|no decision|no idea|not confirmed|no plans? yet|do not know|don['’]t know|not certain)\b",
    re.IGNORECASE,
)
INDEPENDENT = re.compile(
    rf"(?:please )?(?:{ACTION}|do not|no|never|without|excluding|we|i|they|you|the client|the deadline|budget|deadline|optional)\b",
    re.IGNORECASE,
)


def project_category(hint: str, text: str) -> ProjectCategory:
    if hint in get_args(ProjectCategory) and hint != "other":
        return hint
    matches = []
    for name, pattern in CATEGORIES.items():
        match = re.search(rf"\b(?:{pattern})\b", text, re.IGNORECASE)
        if match:
            matches.append((match.start(), name))
    return min(matches)[1] if matches else "other"


def kind(text: str) -> str:
    if ACCEPTANCE.search(text):
        return "constraint"
    if OWNER.search(text) and not re.match(
        r"^(?:please )?(?:provide|send|supply)\b", text, re.IGNORECASE
    ):
        return "responsibility"
    if CONDITIONAL.search(text) and FEATURE.search(text) and not re.search(r"\d", text):
        return "functional"
    if MONEY.search(text):
        return "budget"
    if DATE.search(text):
        return "timeline"
    if PLATFORM.search(text) and not FEATURE.search(text):
        return "platform"
    if re.search(r"\b(?:integrat\w*|stripe|paypal|gateway)\b", text, re.IGNORECASE):
        return "integration"
    if TECH.search(text):
        return "constraint"
    if DESIGN.search(text) and not FEATURE.search(text):
        return "non_functional"
    return "functional"


def qualifier(text: str) -> str:
    if CONTEXT.search(text):
        return "unknown"
    if OPTIONAL.search(text):
        return "optional"
    if CONDITIONAL.search(text) and not ACCEPTANCE.search(text):
        return "conditional"
    if NEGATIVE.search(text):
        return "excluded"
    if TENTATIVE.search(text):
        return "unknown"
    return "required"


def source_item(
    source: str,
    start: int,
    end: int,
    category: str,
    scope: str,
    question: str | None = None,
) -> Requirement:
    quote = source[start:end]
    return Requirement(
        id=str(uuid5(NAMESPACE_URL, f"briefready:source:{start}:{quote}")),
        statement=quote,
        category=category,
        scope_qualifier=scope,
        status="unclear" if question else "confirmed",
        provenance="source",
        source_quote=quote,
        start_offset=start,
        end_offset=end,
        clarification_question=question,
        priority="medium" if category == "non_functional" else "high",
    )


def clauses(text: str) -> Iterator[tuple[int, int, bool]]:
    # Do not detach a governed object from "no", "optional", "if" or a question.
    split = 0
    implied = False
    shared_modifier = (
        CONDITIONAL.search(text) or OPTIONAL.search(text) or TENTATIVE.search(text)
    )
    for match in JOIN.finditer(text):
        before, after = (
            text[split : match.start()],
            text[match.end() : match.end() + 120],
        )
        if (
            not before
            or not after
            or re.fullmatch(
                rf"(?:please )?(?:{ACTION}|we need|i need)", before, re.IGNORECASE
            )
        ):
            continue
        independent = INDEPENDENT.match(after)
        if (
            shared_modifier
            and not re.match(r"but|however", match.group().strip(), re.IGNORECASE)
            and (not independent or qualifier(before) != "required")
        ):
            continue
        if re.search(
            r"\b(?:built|integrate|between|from|up to|along|works?|comply)$",
            before,
            re.IGNORECASE,
        ):
            continue
        if (
            qualifier(before) != "required"
            or OWNER.search(before)
            or ACCEPTANCE.search(before)
        ):
            if (
                not independent
                or CONDITIONAL.search(before)
                or ACCEPTANCE.search(before)
                or (
                    NEGATIVE.search(before)
                    and not re.match(
                        r"(?:but|however)", match.group().strip(), re.IGNORECASE
                    )
                    and not NEGATIVE.search(after)
                )
            ):
                continue
        elif not independent and not (
            FEATURE.search(after.split(",")[0])
            or DATE.search(after[:25])
            or MONEY.match(after)
            or re.match(r"using ", after, re.IGNORECASE)
        ):
            continue
        if not re.search(r"\w", before):
            continue
        if re.match(r"(?:by|within|in) ", after, re.IGNORECASE) and (
            not (FEATURE.search(before) or MONEY.search(before))
            or re.search(
                r"\b(?:prototype|draft|final|launch|phase|milestone|beta)\b",
                before,
                re.IGNORECASE,
            )
        ):
            continue
        if re.match(r"for ", after, re.IGNORECASE) and MONEY.search(before):
            continue
        yield split, match.start(), implied
        implied = (implied or bool(DIRECT.search(before))) and not independent
        split = match.end()
    yield split, len(text), implied


def extract(source: str) -> Iterator[Requirement]:
    last = 0
    for boundary in [*SENTENCE.finditer(source), None]:
        if (
            boundary
            and ("\n" in boundary.group() or not boundary.group())
            and re.match(r"\s*[-•*]\s", source[boundary.end() : boundary.end() + 64])
        ):
            heading = (
                source[last : min(last + 1000, boundary.start())]
                .split("\n", 1)[0]
                .strip()
            )
            if heading.endswith(":") and qualifier(heading) != "required":
                continue
        end = boundary.start() if boundary else len(source)
        raw = source[last:end]
        base = last
        last = boundary.end() if boundary else end
        text = raw.strip(" \t•-*!.")
        if not text or INSTRUCTION.search(text) or not re.search(r"\w", text):
            continue
        base += raw.index(text)
        if len(text) > 1000:
            yield source_item(
                source,
                base,
                base + len(text),
                "other",
                "unknown",
                "Can you split the long passage into individual deliverables?",
            )
            continue
        # A final condition or modal can govern a whole coordinated list.
        parts = (
            [(0, len(text), False)]
            if text.endswith("?")
            or "\n" in text
            or re.match(r"^(?:only )?(?:if|unless|optional)\b", text, re.IGNORECASE)
            else clauses(text)
        )
        for a, b, implied in parts:
            chunk = text[a:b].strip()
            if not chunk or not re.search(r"\w", chunk):
                continue
            start = base + a + text[a:b].index(chunk)
            stop = start + len(chunk)
            scope = qualifier(chunk)
            category = kind(chunk)
            if (
                category == "functional"
                and not implied
                and not DIRECT.search(chunk)
                and not FEATURE.search(chunk)
            ):
                category = "other"
            vague = list(VAGUE.finditer(chunk))
            if scope != "required":
                question = None
                if scope != "excluded" or "?" in chunk:
                    question = f"What scope should we agree for “{chunk[:85]}”?"
                yield source_item(source, start, stop, category, scope, question)
                continue
            if vague:
                for term in vague:
                    word = term.group()
                    schedule = word.lower() in {
                        "asap",
                        "soon",
                        "quickly",
                        "urgent",
                        "urgently",
                        "as soon as possible",
                    }
                    yield source_item(
                        source,
                        start + term.start(),
                        start + term.end(),
                        "timeline" if schedule else "non_functional",
                        "unknown",
                        "What is the target delivery date?"
                        if schedule
                        else f"What would “{word}” mean in measurable terms?",
                    )
                # Retain only the explicit object, never the vague modifier.
                if (
                    (DIRECT.search(chunk) or implied)
                    and (obj := FEATURE.search(chunk))
                    and not re.search(
                        r"\b(?:existing|already|previously)\b", chunk, re.IGNORECASE
                    )
                ):
                    start += obj.start()
                    stop = start + len(obj.group())
                    chunk = obj.group()
                    category = "functional"
                    implied = True
                else:
                    continue
            concrete = (
                implied
                or DIRECT.search(chunk)
                or category not in {"functional", "other"}
                or FEATURE.fullmatch(chunk)
                or re.fullmatch(
                    r"(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten) [a-z]+",
                    chunk,
                    re.IGNORECASE,
                )
                and FEATURE.search(chunk)
            )
            if re.fullmatch(
                rf"(?:please )?(?:{ACTION}|we need|i need|deliverables?|features?)[: ]*",
                chunk,
                re.IGNORECASE,
            ):
                concrete = False
            if category in {"timeline", "budget"} and not re.search(
                r"\d|tomorrow|next week|\w+day\b", chunk, re.IGNORECASE
            ):
                concrete = False
            if not concrete:
                yield source_item(
                    source,
                    start,
                    stop,
                    category,
                    "unknown",
                    f"What should we agree about “{chunk[:85]}”?",
                )
            else:
                yield source_item(source, start, stop, category, scope)
                if category == "functional":
                    for platform in PLATFORM.finditer(chunk):
                        if platform.group() != chunk:
                            yield source_item(
                                source,
                                start + platform.start(),
                                start + platform.end(),
                                "platform",
                                scope,
                            )
