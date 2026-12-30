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
    r"friendly|welcoming|warm|conversational|inviting|casual|formal|polished|elegant|"
    r"minimalist|stylish|premium|eye[- ]catching|clean|bold|vibrant|seamless|"
    r"lightning[- ]fast|high[- ]performance|secure enough|reasonable|as needed|"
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
    r"(?:do|does|did|wo|ca|is|are|was|were|should|would|could|must|has|have)n['’]t|cannot|nahi|no longer|withdrawn|cancelled|canceled|drop|exclude[ds]?|exclusions?|excluding|avoid|omit|"
    r"out of scope|forbidden|prohibited|unnecessary|remove|skip)\b",
    re.IGNORECASE,
)
CONDITIONAL = re.compile(
    r"\b(?:if|unless|provided that|subject to|depending on|assuming|contingent on|only when|budget permitting|when funds allow|only (?:after|once|upon|with)|once (?:the )?(?:client|board|team|committee|funding|legal)|(?:after|upon|pending|requires?) (?:[\w-]+ ){0,3}(?:approval|consent|funding|sign.off)|once approved)\b",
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
    r"\b(?:provid(?:e[sd]?|ing)|suppl(?:y|ies|ied)|send|furnish|responsible for|own(?:s|ership)?|handles?|manag(?:e|es)|assign(?:ed)? to|written by|will (?:write|create|prepare|deliver|approve|review))\b",
    re.IGNORECASE,
)
MONEY = re.compile(
    r"(?:[$€£₹]|\b(?:usd|eur|inr|gbp|rs\.?))\s*\d|\b\d[\d,.]*\s*(?:usd|eur|inr|gbp|dollars?|rupees?)\b|\b(?:budget|cost cap|price limit)\b",
    re.IGNORECASE,
)
DATE = re.compile(
    r"\b(?:date|deadline|due|timeline|asap|launch date|delivery date|(?:by|on) (?:next |this )?[a-z]+day|"
    r"\d+\s*(?:business |working )?(?:days?|weeks?|months?|din)|tomorrow|next week|"
    r"\d{1,4}[-/]\d{1,2}(?:[-/]\d{1,4})?|(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\w*\s+\d{1,2}|"
    r"\d{1,2}\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\w*)\b",
    re.IGNORECASE,
)
ACCEPTANCE = re.compile(
    r"\b(?:acceptance|accepted (?:when|if)|sign[- ]?off|done when|definition of done|passes? (?:all|the)|approved when)\b",
    re.IGNORECASE,
)
ACTION = r"replace|refresh|reserve|coordinate|hide|scan|break down|pull|print(?=\s+(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten)\s+(?:posters?|flyers?|brochures?|copies)\b)|export|import|track|show|record|book|arrange|rebuild|build|make|create|design|develop|deliver|produce|add|include|implement|support|launch|redesign|write|prepare|organize|plan|set up|integrate|translate|edit|draft|ship|enable|allow|provide|need|want|require|send|supply"
DIRECT = re.compile(
    rf"^(?:please\s+)?(?:{ACTION})\b|\b(?:needs?|requires?|required|mandatory|wants?|must|should|shall|would like|looking for|has to|will include|will have|deliverables?|features?)\b",
    re.IGNORECASE,
)
FEATURE = re.compile(
    r"\b(?:websites?|web apps?|apps?|applications?|logos?|pages?|screens?|"
    r"forms?|payments?|checkout|login|logins|sign[- ]?in|auth(?:entication)?|signup|registration|"
    r"maps?|banners?|icons?|directories|directory|chatbots?|analytics|tracking|reports?|dashboards?|menus?|catalogs?|listings?|"
    r"notifications?|integration|newsletters?|posters?|emails?|posts?|campaigns?|workshops?|"
    r"brochures?|exports?|search|bookings?|videos?|flyers?|api|prototypes?|wireframes?)\b",
    re.IGNORECASE,
)
# A noun after a connector can be a second requested item without being
# sufficient evidence for a standalone command (for example, "archive").
ATTACHED_OBJECT = re.compile(
    r"^(?:an? |the )?(?:[\w-]+ ){0,3}(?:archives?|libraries|library|directories|directory|galleries|gallery|portals?|calendars?)\b",
    re.IGNORECASE,
)
CREATE_OBJECT = re.compile(
    r"\b(?:build|create|design|develop|produce|add|include|deliver|write|needs?|wants?|requires?)\b",
    re.IGNORECASE,
)
QUALITATIVE = re.compile(
    r"\b(?:should|must|needs? to|has to|want it to) (?:be (?!(?:able to|under|below|above|at least|delivered|provided|completed|ready by|approved|vegan|vegetarian|gluten.free|included|excluded)\b)|look |feel |sound )[a-z]+|"
    r"\b(?:muted|subtle|pastel|earthy|dramatic|luxurious|upbeat|cheerful|calm|bright|restrained|light|dark) (?:colou?rs?|tones?|palette|vibe|style|aesthetic|theme|voice)\b|"
    r"\b(?:looks|feels|sounds) (?:more |less )?[a-z]+|"
    r"\b(?:tone|voice|aesthetic|style|vibe|mood|palette|typography) (?:is |should |must |needs? |feels? |sounds? )|"
    r"\b(?:look|feel|tone|style|aesthetic|vibe|mood|palette) (?:for|on|of)\b|"
    r"^(?:please )?(?:make|keep) (?:it|this|the [\w-]+) (?!in |by |with |for |using |under |below |above )[a-z]+|"
    r"\b(?:as (?:fast|secure|small|cheap) as possible|lots of|many|a lot of|large numbers of|as appropriate|under heavy load|where feasible)\b",
    re.IGNORECASE,
)
PLATFORM = re.compile(
    r"\b(?:android|ios|windows|macos|linux|web only|mobile only)\b", re.IGNORECASE
)
TECH = re.compile(
    r"\b(?:must be approved|vegan|vegetarian|gluten.free|keep all|pull .*?from|svg|png|pdf|preserve|use|using|built (?:with|in)|hosted on|stack|technology|compatible|gdpr|wcag|react|wordpress|python|shopify|figma|sql|next\.js)\b",
    re.IGNORECASE,
)
DESIGN = re.compile(
    r"\b(?:tone|voice|mood|palette|vibe|style|colou?rs?|branding|typography|look|aesthetic|theme|fonts?|design should|responsive|accessible|performance|load (?:time|in|under)|security)\b",
    re.IGNORECASE,
)
# Split independent statements, keeping decimal points, dates and compound qualifiers.
SENTENCE = re.compile(r"(?<=[.!?])(?=\s|$)|[;\r\n]+")
OPEN_DATE = re.compile(
    r"\b(?:initially|originally|previously|tentative(?:ly)?|provisional(?:ly)?|"
    r"proposed|estimated|suggested|(?:original|initial) (?:date|deadline|timeline|target|plan)|targeting|pencil+ed in|"
    r"tbd|tbc|unconfirmed|undecided|(?:not|(?:is|has)n['’]t) (?:yet )?(?:been )?(?:confirmed|agreed|final|fixed|set)|"
    r"(?:must|should|needs? to|has to|yet to|still to|to) be (?:confirmed|agreed|decided|finali[sz]ed)|"
    r"(?:needs?|requires?|pending|awaiting|subject to) (?:(?:client|final) )?confirmation|"
    r"(?:please |still need to )?confirm (?:the |a )?(?:final )?(?:date|deadline|timeline))\b",
    re.IGNORECASE,
)
JOIN = re.compile(
    r"(?<!\s)\s+(?:but|however|and|also|with)\s+|,\s+(?!\d{4}\b)(?:(?:and|but|however)\s+)?|"
    r"(?<!\s)\s+(?=without\b|excluding\b|by (?:\d|[a-z]+day|[a-z]+ \d)|"
    r"within \d|in \d+ (?:days?|weeks?|months?)|for (?:[$€₹£]|a budget|android\b|ios\b|windows\b|linux\b)|using\b)",
    re.IGNORECASE,
)
CONTEXT = re.compile(
    r"\b(?:used to|already|existing|currently|previously|last year|example|e\.g\.|instead of|rather than|decide later|not sure|not decided|not yet|not agreed|not set|haven['’]t agreed|isn['’]t clear|no agreement|current system|no action needed|no decision|no idea|not confirmed|no plans? yet|do not know|don['’]t know|not certain)\b",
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
    if re.match(
        r"^(?:please )?target (?:[\w-]+ ){0,3}(?:students|parents|readers|families|professionals|customers|businesses|founders|teens|adults)\b",
        text,
        re.IGNORECASE,
    ):
        return "constraint"
    if re.search(
        r"\b(?:expects?|requires?) .*(?:english|french|spanish|bilingual|languages?)\b",
        text,
        re.IGNORECASE,
    ):
        return "constraint"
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
    if DESIGN.search(text) and (
        not FEATURE.search(text) or not CREATE_OBJECT.search(text)
    ):
        return "non_functional"
    return "functional"


def qualifier(text: str) -> str:
    if re.search(
        r"\b(?:not optional|not excluded|not sure|no later decision|not unnecessary|no need to (?:remove|exclude)|no fewer than)\b",
        text,
        re.IGNORECASE,
    ):
        return "unknown"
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
            DATE.search(before)
            and re.search(r"\b(?:but|however)\b", match.group(), re.IGNORECASE)
            and DATE.search(after)
            and OPEN_DATE.search(after)
        ):
            continue
        if (
            shared_modifier
            and not re.search(r"but|however", match.group().strip(), re.IGNORECASE)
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
                or (
                    CONDITIONAL.search(before)
                    and not re.search(r"but|however", match.group(), re.IGNORECASE)
                )
                or ACCEPTANCE.search(before)
                or (
                    NEGATIVE.search(before)
                    and not re.search(
                        r"(?:but|however)", match.group().strip(), re.IGNORECASE
                    )
                    and not NEGATIVE.search(after)
                )
            ):
                continue
        elif not independent and not (
            FEATURE.search(after.split(",")[0])
            or (ATTACHED_OBJECT.match(after) and (implied or DIRECT.search(before)))
            or (
                match.group().strip().lower() == "with"
                and DIRECT.search(before)
                and FEATURE.search(before)
                and DESIGN.search(after)
                and VAGUE.search(after)
            )
            or DATE.search(after[:25])
            or MONEY.match(after)
            or re.match(
                r"using |for (?:android|ios|windows|linux)\b", after, re.IGNORECASE
            )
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


def continues_line(before: str, after: str) -> bool:
    """Keep wrapped lists and noun phrases together, respecting paragraph and bullet boundaries."""
    left, right = before.strip(), after.lstrip(" \t")
    if not left or left.endswith((".", "!", "?")) or not re.match(r"\w", right):
        return False
    if left.endswith(",") or re.search(
        r"\b(?:with|and|but|within|without|including|by)$", left, re.IGNORECASE
    ):
        return True
    if re.match(
        r"(?:and|but|however|with|within|without|excluding)\b", right, re.IGNORECASE
    ):
        return True
    if DATE.search(left) and re.match(
        r"(?:must|should|needs? to|to|be)\b", right, re.IGNORECASE
    ):
        return True
    # A wrapped object must still belong to its original request or modifier.
    return bool(
        (DIRECT.search(left) or qualifier(left) != "required")
        and not INDEPENDENT.match(right)
        and not FEATURE.search(left.split()[-1])
        and re.match(r"(?:[\w-]+ ){0,3}" + FEATURE.pattern, right, re.IGNORECASE)
    )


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
        if (
            boundary
            and boundary.group() in {"\n", "\r", "\r\n"}
            and boundary.start() - last <= 1000
            and continues_line(
                source[last : boundary.start()],
                source[boundary.end() : boundary.end() + 120].split("\n")[0],
            )
        ):
            continue
        end = boundary.start() if boundary else len(source)
        raw = source[last:end]
        base = last
        last = boundary.end() if boundary else end
        text = raw.strip(" \t•-*!.")
        if re.fullmatch(
            r"(?:hi|hello|thanks(?: for .*)?|just checking in|no action needed)(?:, thanks for .*)?",
            text,
            re.IGNORECASE,
        ):
            continue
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
        # Match through soft wraps without moving any Unicode source offsets.
        if not re.search(r"(?m)^[ \t]*[-•*]\s", text):
            text = re.sub(r"[\r\n]", " ", text)
        # A final condition or modal can govern a whole coordinated list.
        parts = (
            [(0, len(text), False)]
            if text.endswith("?")
            or "\n" in text
            or re.search(
                r"\b(?:and|,) .+ (?:is|are) (?:not |no longer )?(?:required|needed|optional|excluded)$",
                text,
                re.IGNORECASE,
            )
            and qualifier(text) != "required"
            or re.search(
                r"\b(?:and|with)\b.*\b(?:only after|only if|unless|if approved|if funded|pending approval|after approval)\b",
                text,
                re.IGNORECASE,
            )
            and not re.search(r"\b(?:but|however)\b", text, re.IGNORECASE)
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
            if category == "timeline" and OPEN_DATE.search(chunk):
                scope = "unknown"
            vague = list(VAGUE.finditer(chunk))
            if (
                scope == "required"
                and category in {"budget", "timeline"}
                and re.search(
                    r"\b(?:now|changed? to|moved to|revised to|instead|was)\b",
                    chunk,
                    re.IGNORECASE,
                )
            ):
                amounts = re.findall(
                    r"[$€₹£]\s*\d+|\b\d+\s*(?:days?|weeks?|months?)|\b[a-z]+day\b",
                    chunk,
                    re.IGNORECASE,
                )
                if len(amounts) > 1 or re.search(r"\bwas\b", chunk, re.IGNORECASE):
                    scope = "unknown"
            if scope != "required":
                question = None
                if scope != "excluded" or "?" in chunk:
                    if scope == "conditional":
                        question = f"Who will verify the condition for “{chunk[:85]}”, and when?"
                    elif scope == "optional":
                        question = f"Should we include “{chunk[:85]}” now or price it separately?"
                    elif category == "timeline":
                        question = "What is the agreed delivery date?"
                    elif category == "budget":
                        question = "What budget range can we use for the estimate?"
                    else:
                        question = f"Should “{chunk[:85]}” be part of the agreed scope?"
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
                    (obj := FEATURE.search(chunk))
                    and (implied or CREATE_OBJECT.search(chunk[: obj.start()]))
                    and any(term.end() <= obj.start() for term in vague)
                    and not DESIGN.search(chunk[: obj.start()])
                    and not QUALITATIVE.search(chunk)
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
            elif QUALITATIVE.search(chunk):
                yield source_item(
                    source,
                    start,
                    stop,
                    "non_functional",
                    "unknown",
                    f"What reference or measurable check defines “{chunk[:85]}”?",
                )
                continue
            concrete = (
                implied
                or DIRECT.search(chunk)
                or category not in {"functional", "other"}
                or re.fullmatch(
                    r"(?:landing page|[\w -]+ app) (?:pls|please|chahiye)",
                    chunk,
                    re.IGNORECASE,
                )
                or FEATURE.fullmatch(chunk)
                or re.fullmatch(
                    r"(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten) [a-z]+",
                    chunk,
                    re.IGNORECASE,
                )
                and FEATURE.search(chunk)
            )
            if (
                re.search(
                    r"\b(?:actually|revised|instead|correction|changed to)\b",
                    chunk,
                    re.IGNORECASE,
                )
                and re.search(r"\d+ [a-z]+", chunk, re.IGNORECASE)
                and FEATURE.search(chunk)
            ):
                concrete = True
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
                # Keep a possible title available for review without asking about it.
                title = (
                    category == "other"
                    and not source[:start].strip()
                    and source[stop:].startswith(("\n", "\r"))
                    and len(chunk.split()) <= 4
                    and chunk.istitle()
                    and not FEATURE.search(chunk)
                    and not re.search(r"\d", chunk)
                )
                item = source_item(
                    source,
                    start,
                    stop,
                    category,
                    "unknown",
                    f"What should we agree about “{chunk[:85]}”?",
                )
                if title:
                    item.priority = "low"
                    item.clarification_question = None
                yield item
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
