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


class ReviewRejected(ValueError):
    """Fixed review codes only. Never include provider text."""


def review_candidates(
    source: str, rows: list[Requirement], raw: Requirements
) -> list[Requirement]:
    """AI may flag doubt in a grounded clause. It cannot add mandatory scope."""
    mapped, warnings = map_candidates(source, raw)
    if warnings:
        raise ReviewRejected(warnings[0])
    if not (raw.confirmed or raw.uncertain):
        raise ReviewRejected("empty_candidates")
    if any(item.requirement != item.evidence for item in raw.confirmed):
        raise ReviewRejected("claim_rewritten")
    flagged = {item.phrase for item in raw.uncertain}
    if flagged.intersection(item.evidence for item in raw.confirmed):
        raise ReviewRejected("duplicate_status")
    reviewed = {r.id: r for r in rows}
    decisions = {}
    for suggestion in mapped:
        if suggestion.provenance == "gap":
            continue
        quote = suggestion.source_quote
        start, end = suggestion.start_offset, suggestion.end_offset
        if not (0 <= start < end <= len(source)) or source[start:end] != quote:
            raise ReviewRejected("invalid_offsets")
        # Local clause boundaries omit terminal punctuation. Verify the full
        # provider span first, then compare only its literal clause interior.
        interior = quote.strip().rstrip(".!").rstrip()
        if not interior:
            raise ReviewRejected("empty_clause")
        left = start + quote.index(interior)
        candidate = suggestion.model_copy(
            update={
                "statement": interior,
                "source_quote": interior,
                "start_offset": left,
                "end_offset": left + len(interior),
            }
        )
        # A complete platform unit may be nested inside a longer project clause.
        parent = next(
            (
                r
                for r in rows
                if r.start_offset == left and r.end_offset == candidate.end_offset
            ),
            None,
        )
        if parent is None:
            parent = next((r for r in rows if validate(source, candidate, r)), None)
        elif not validate(source, candidate, parent):
            raise ReviewRejected("clause_mismatch")
        if parent is None:
            raise ReviewRejected("clause_mismatch")
        uncertain = quote in flagged
        if decisions.setdefault(parent.id, uncertain) != uncertain:
            raise ReviewRejected("duplicate_status")
        if not uncertain:
            if parent.status != "confirmed" or parent.scope_qualifier != qualifier(
                interior
            ):
                raise ReviewRejected("scope_mismatch")
            if interior != parent.statement:
                raise ReviewRejected("partial_clause")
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
