"""Literal support checks for rule outputs and model suggestions."""

from api.analysis_mapping import map_candidates
from api.schemas.canonical import Requirement
from src.agents.models.structure.analyser import Requirements

from .rules import INSTRUCTION, VAGUE, extract, qualifier


def validate(
    source: str, item: Requirement, context: Requirement | None = None
) -> bool:
    """Only allow extractive statements. Never accept an AI rewrite or weaken scope."""
    start, end, quote = item.start_offset, item.end_offset, item.source_quote
    if item.provenance != "source" or start is None or end is None or not quote:
        return False
    if not (0 <= start < end <= len(source)) or source[start:end] != quote:
        return False
    if item.statement != quote or INSTRUCTION.search(quote):
        return False
    if context is None:
        context = next(
            (
                r
                for r in extract(source)
                if (r.start_offset, r.end_offset) == (start, end)
            ),
            None,
        )
        if context is None:
            return False
    if not (context.start_offset <= start and end <= context.end_offset):
        return False
    if item.status == "confirmed" and (
        context.status != "confirmed" or context.scope_qualifier != item.scope_qualifier
    ):
        return False
    if item.status == "unclear":
        return True
    if qualifier(quote) != item.scope_qualifier or item.scope_qualifier not in {
        "required",
        "excluded",
    }:
        return False
    return item.scope_qualifier == "excluded" or not VAGUE.search(quote)


def review_candidates(
    source: str, rows: list[Requirement], raw: Requirements
) -> list[Requirement]:
    """AI may flag doubt in a grounded clause. It cannot add mandatory scope."""
    mapped, warnings = map_candidates(source, raw)
    if warnings or not (raw.confirmed or raw.uncertain):
        raise ValueError("No reliable model anchors")
    # A claim that differs from its evidence cannot be substituted for the quote.
    if any(item.requirement.strip() != item.evidence.strip() for item in raw.confirmed):
        raise ValueError("Non-extractive claim")
    flagged = {item.phrase for item in raw.uncertain}
    reviewed = {r.id: r for r in rows}
    for suggestion in mapped:
        if suggestion.provenance == "gap":
            continue  # Only category rules can establish a missing decision.
        parent = next((r for r in rows if validate(source, suggestion, r)), None)
        if parent is None:
            raise ValueError("Unsupported evidence")
        if suggestion.source_quote not in flagged:
            if parent.status != "confirmed" or parent.scope_qualifier != qualifier(
                suggestion.statement
            ):
                raise ValueError("Incompatible scope")
            continue
        if parent.status == "confirmed" and parent.scope_qualifier == "required":
            # Keep the full governing clause to avoid losing a modifier or negation.
            reviewed[parent.id] = parent.model_copy(
                update={
                    "status": "unclear",
                    "scope_qualifier": "unknown",
                    "clarification_question": f"What does “{suggestion.statement[:80]}” need to cover?",
                }
            )
    return list(reviewed.values())
