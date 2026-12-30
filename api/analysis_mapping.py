"""Conservative candidate adapter for Phase 2, separate from legacy v1 output."""

from uuid import NAMESPACE_URL, uuid5

from api.schemas.canonical import Requirement
from src.agents.models.structure.analyser import Requirements


def map_candidates(
    source: str, raw: Requirements
) -> tuple[list[Requirement], list[str]]:
    """Never promote a model claim on quote matching alone. Ignore random agent IDs."""
    items: dict[str, Requirement] = {}
    warnings = []

    def add(key: str, **fields) -> None:
        identifier = str(uuid5(NAMESPACE_URL, f"briefready:{key}"))
        items.setdefault(identifier, Requirement(id=identifier, **fields))

    for item in raw.confirmed + raw.uncertain:
        quote = item.evidence if hasattr(item, "evidence") else item.phrase
        start = source.find(quote)
        if not quote.strip() or start < 0:
            warnings.append("quote_missing")
            continue
        if source.find(quote, start + 1) >= 0:
            warnings.append("quote_ambiguous")
            continue
        # Preserve the literal text, including any negation. Never copy an AI paraphrase.
        add(
            f"source:{start}:{quote}",
            category=getattr(item, "category", "other"),
            status="unclear",
            statement=quote,
            source_quote=quote,
            start_offset=start,
            end_offset=start + len(quote),
            clarification_question=getattr(item, "suggested_clarification", "").strip()
            or None,
            priority=getattr(item, "priority", "medium"),
            scope_qualifier="unknown",
            provenance="source",
        )
    for gap in raw.missing:
        if not gap.field.strip():
            warnings.append("gap_unnamed")
            continue
        add(
            f"gap:{gap.field}",
            category="other",
            status="missing",
            statement=gap.field,
            source_quote=None,
            start_offset=None,
            end_offset=None,
            clarification_question=None,
            priority=gap.impact,
            scope_qualifier="unknown",
            provenance="gap",
        )
    return list(items.values()), warnings
