"""Compare like decisions, preserving both source spans when they disagree."""

import re
from collections import defaultdict

from api.schemas.canonical import Conflict, Requirement

FEATURES = {
    "authentication": r"auth(?:entication)?|log[ -]?ins?|sign[ -]?in",
    "payments": r"payments?|checkout",
    "chat": r"chatbots?|live chat",
    "analytics": r"analytics",
    "tracking": r"(?:order )?tracking",
    "contact form": r"contact forms?",
    "registration": r"registration|sign[ -]?up",
    "notifications": r"notifications?",
    "search": r"search",
    "dashboard": r"dashboards?",
}
PLATFORMS = r"android|ios|windows|macos|linux|web|mobile"
MILESTONE = r"prototype|mockup|wireframes?|draft|beta|alpha|design|testing|review|launch|final|phase \d+|milestone \d+"
SUBJECT = r"website|mobile app|android app|ios app|logo|campaign|brochure|dashboard|backend|frontend"
QUANTITY = re.compile(
    r"\b(\d+|one|two|three|four|five|six|seven|eight|nine|ten)[ -]+(?:(landing|product|home|mobile|desktop|social) )?(banners?|icons?|maps?|pages?|screens?|posters?|flyers?|brochures?|posts?|videos?|logos?|emails?|reports?|articles?|designs?|[a-z][a-z-]{1,48}s?(?=$| for | by | per | in | instead))\b"
)
NUMBERS = [
    "zero",
    "one",
    "two",
    "three",
    "four",
    "five",
    "six",
    "seven",
    "eight",
    "nine",
    "ten",
]


def find(pattern: str, text: str) -> str:
    match = re.search(rf"\b(?:{pattern})\b", text)
    return match.group() if match else ""


REVISION = re.compile(
    r"\b(?:actually|instead|revised|updated|amended|correction|replace[sd]?|changed? to|moved to|now need|new (?:budget|deadline))\b"
)
TERMS = re.compile(
    r"\b(?:maps?|reports?|banners?|icons?|portals?|directories|directory|calendars?|exports?|forms?|pages?|videos?|posters?|articles?|tickets?|brochures?|newsletters?|surveys?|widgets?)\b"
)


def subjects(text):
    names = {
        m.group().removesuffix("s").replace("directorie", "directory")
        for m in TERMS.finditer(text)
    }
    names.update(name for name, pattern in FEATURES.items() if find(pattern, text))
    # Catch product-specific nouns outside the feature vocabulary.
    if not names:
        match = re.search(
            r"(?:^|\b(?:need|add|include|create|remove|omit|skip|no|exclude|drop|build) )(?:the |an? )?([a-z-]+)(?: (?:is|are|only|if|after|requires?)\b|$)",
            text,
        )
        if match and match[1] not in {"it", "this", "we", "i", "the", "please"}:
            names.add(match[1].removesuffix("s"))
    return names


def detect(rows: list[Requirement]) -> list[Conflict]:
    facts = defaultdict(list)
    scope = defaultdict(list)
    platforms = []
    issues = defaultdict(dict)

    def flag(label, items):
        if items[0].id != items[1].id:
            issues[label].update((r.id, r) for r in items)

    restrictions = defaultdict(list)
    for item in rows:
        if item.scope_qualifier in {"optional", "conditional", "excluded"}:
            for name in subjects(item.statement.casefold()):
                restrictions[name].append(item)
    for r in rows:
        if r.status != "confirmed":
            continue
        text = r.statement.casefold()
        subject = find(SUBJECT, text)
        milestone = find(MILESTONE, text)
        excluded = r.scope_qualifier == "excluded"
        if not excluded and r.category in {
            "functional",
            "integration",
            "constraint",
            "other",
        }:
            for name in sorted(subjects(text)):
                for limit in restrictions[name]:
                    flag(name, [r, limit])
        if r.category in {
            "functional",
            "integration",
            "platform",
            "constraint",
            "other",
        }:
            directive = re.fullmatch(
                r"(?:please )?(?:include|add|implement|exclude|omit|no|do not include|do not add) (?:an? |the )?([a-z][a-z -]{1,45})",
                text,
            )
            if directive and not any(
                find(pattern, text) for pattern in FEATURES.values()
            ):
                scope[directive[1]].append((subject, excluded, r))
            for name, pattern in FEATURES.items():
                if find(pattern, text):
                    scope[name].append((subject, excluded, r))
            for platform in set(re.findall(rf"\b(?:{PLATFORMS})\b", text)):
                platforms.append(
                    (platform, bool(find("only|exclusively", text)), excluded, r)
                )
        if excluded:
            continue
        if r.category == "timeline":
            value = re.search(
                r"\b(?:\d{1,4}[-/]\d{1,2}(?:[-/]\d{1,4})?|"
                r"(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]* \d{1,2}(?:st|nd|rd|th)?(?:,? \d{4})?|"
                r"\d{1,2} (?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*(?: \d{4})?|"
                r"\d{1,6}\s*(?:business |working )?(?:days?|weeks?|months?)|tomorrow|next week|[a-z]+day)\b",
                text,
            )
            if value:
                date = value.group()
                if weeks := re.fullmatch(r"(\d+) weeks?", date):
                    date = str(int(weeks[1]) * 7) + " days"
                facts["deadline"].append((subject, milestone, date, r))
        if r.category == "budget":
            amount = re.search(r"\d[\d,]*(?:\.\d+)?\s*[km]?", text)
            if amount:
                bucket = find(
                    "monthly|annual|per month|per hour|one.time|marketing|development|hosting|design",
                    text,
                )
                currency = find("usd|eur|inr|gbp", text) or next(
                    (c for c in "$₹€£" if c in text), ""
                )
                facts["budget"].append(
                    (
                        subject,
                        bucket,
                        currency + amount.group().strip().replace(",", ""),
                        r,
                    )
                )
        for match in QUANTITY.finditer(text):
            number, modifier, noun = match.groups()
            if noun.rstrip("s") in {
                "day",
                "month",
                "week",
                "year",
                "hour",
                "minute",
                "usd",
                "inr",
                "eur",
                "gbp",
                "dollar",
                "rupee",
            } or r.category in {"timeline", "budget"}:
                continue
            value = str(NUMBERS.index(number)) if number in NUMBERS else number
            facts[f"{noun.rstrip('s')} count"].append((subject, modifier, value, r))
        if r.category == "responsibility":
            actor = find(
                r"client|agency|developer|designer|we|i|you|our team|vendor|freelancer",
                text,
            )
            asset = find(
                r"(?:product |website |blog )?(?:photos?|photographs?|images?|content|copy|text|assets?|logos?|hosting|designs?|videos?)",
                text,
            )
            if actor and asset:
                asset = re.sub(r"photographs?|photos?|images?", "images", asset)
                facts[f"responsibility for {asset}"].append(
                    (subject, milestone, actor, r)
                )

    for label, group in facts.items():
        for index, (subject, stage, value, row) in enumerate(group):
            for other, step, second, peer in group[:index]:
                if (
                    row.id == peer.id
                    or value == second
                    or (subject and other and subject != other)
                ):
                    continue
                if stage and step and stage != step:
                    continue
                if REVISION.search(row.statement.casefold()):
                    flag(f"{label} revision", [peer, row])
                else:
                    flag(label, [peer, row])
    for name, group in scope.items():
        for subject, negative, row in group:
            if negative:
                for other, excluded, peer in group:
                    if not excluded and (not subject or not other or subject == other):
                        flag(name, [peer, row])
    for platform, only, excluded, row in platforms:
        for target, _, negative, peer in platforms:
            if not negative and (
                (excluded and platform == target)
                or (
                    only
                    and not excluded
                    and platform != target
                    and not (
                        {platform, target} <= {"mobile", "ios", "android"}
                        and "mobile" in {platform, target}
                    )
                    and target not in row.statement.casefold()
                )
            ):
                flag("platform", [row, peer])

    # One decision may match a specific feature and its generic noun.
    unique = {}
    for label, group in issues.items():
        unique.setdefault(frozenset(group), label)
    issues = {label: issues[label] for label in unique.values()}
    for group in issues.values():
        for parent in list(group.values()):
            for child in rows:
                if (
                    parent.start_offset <= child.start_offset
                    and child.end_offset <= parent.end_offset
                ):
                    group[child.id] = child
    conflicts = [
        Conflict(
            requirement_ids=list(group),
            explanation=(
                f"Proposed {label} • {list(group.values())[-1].statement[:90]}. Confirm the replacement before committing."
                if label.endswith(" revision")
                else f"Different {label} statements may apply to the same work. Confirm the intended scope."
            ),
        )
        for label, group in issues.items()
    ]
    unresolved = {key: label for label, group in issues.items() for key in group}
    for r in rows:
        if r.id in unresolved:
            r.status = "unclear"
            r.priority = "high"
            r.clarification_question = f"Which statement about {unresolved[r.id]} applies, or are these for separate scopes?"
    return conflicts
