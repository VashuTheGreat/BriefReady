"""Team-authored synthetic holdout v1. Labels frozen before first inference."""

from .dataset import APP, COPY, DATA, DESIGN, OPS, OTHER, TOOL, WEB, C, O, R, U, X, case

VERSION = "holdout-1"
CASES = [
    case(
        WEB,
        "Our museum needs a bilingual website with a searchable archive. Visitors must be able to reserve a tour. No visitor accounts. Our curator will supply the text.",
        [
            (R, "bilingual website"),
            (R, "searchable archive"),
            (R, "reserve a tour"),
            (X, "No visitor accounts", "visitor accounts"),
            (R, "curator will supply the text"),
        ],
        ["schedule", "budget"],
    ),
    case(
        WEB,
        "Refresh the membership site. Keep it simple. A donation page is optional. Please exclude recurring charges. We can spend £2,400.",
        [
            (R, "Refresh the membership site"),
            (U, "simple"),
            (O, "donation page is optional", "donation page"),
            (X, "exclude recurring charges", "recurring charges"),
            (R, "£2,400"),
        ],
        ["schedule", "responsibility"],
    ),
    case(
        APP,
        "Our couriers need an iOS app. Scan parcel labels even when offline. Enable map tracking only if drivers opt in. Beta by March 4. Launch by March 28.",
        [
            (R, "iOS app"),
            (R, "Scan parcel labels even when offline", "Scan parcel labels"),
            (C, "Enable map tracking only if drivers opt in", "map tracking"),
            (R, "March 4"),
            (R, "March 28"),
        ],
        ["budget", "acceptance"],
    ),
    case(
        TOOL,
        "Build a leave tracker for HR staff. Managers must see pending requests. Never export salary details. The pilot is due in 15 days.",
        [
            (R, "leave tracker"),
            (R, "see pending requests"),
            (X, "Never export salary details", "salary details"),
            (R, "15 days"),
        ],
        ["budget", "responsibility"],
    ),
    case(
        DATA,
        "We need a dashboard for regional occupancy. Pull figures from our booking API. Show a rolling 30-day average. Hide guest names. The finance team will review the figures.",
        [
            (R, "regional occupancy"),
            (R, "booking API"),
            (R, "rolling 30-day average"),
            (R, "Hide guest names"),
            (R, "finance team will review the figures"),
        ],
        ["budget", "schedule"],
    ),
    case(
        DESIGN,
        "Please design two flyers for the book fair. The order requires four flyers. Deliver print-ready PDFs. No illustrations.",
        [
            (R, "two flyers"),
            (R, "four flyers"),
            (R, "print-ready PDFs"),
            (X, "No illustrations", "illustrations"),
        ],
        ["schedule", "budget"],
        [(0, 1)],
    ),
    case(
        COPY,
        "Write a welcome sequence for first-time founders. Include six emails. We will provide testimonials. Avoid discount codes. Make the voice friendly.",
        [
            (R, "welcome sequence for first-time founders", "welcome sequence"),
            (R, "six emails"),
            (R, "provide testimonials"),
            (X, "Avoid discount codes", "discount codes"),
            (U, "friendly"),
        ],
        ["schedule", "budget"],
    ),
    case(
        OPS,
        "Coordinate a supplier visit for 18 delegates. Reserve a meeting room. Arrange interpreters if requested. Our operations lead will handle transport. Costs must stay below €900.",
        [
            (R, "supplier visit"),
            (R, "meeting room"),
            (C, "Arrange interpreters if requested", "interpreters"),
            (R, "handle transport"),
            (R, "€900"),
        ],
        ["schedule", "acceptance"],
    ),
    case(
        OTHER,
        "Translate the visitor guide into 日本語.\nKeep all Māori place names intact.\nSupply a DOCX file.\nNo machine translation.",
        [
            (R, "visitor guide into 日本語"),
            (R, "Māori place names"),
            (R, "DOCX file"),
            (X, "No machine translation", "machine translation"),
        ],
        ["budget", "schedule"],
    ),
    case(
        APP,
        "Create a trail guide for hikers. Include offline maps. A compass would be nice. It must feel fast. Release by September 1.",
        [
            (R, "trail guide"),
            (R, "offline maps"),
            (O, "compass would be nice", "compass"),
            (U, "fast"),
            (R, "September 1"),
        ],
        ["platform", "budget"],
    ),
    case(
        DATA,
        "Produce a weekly returns report. Break down refunds by branch. Deliver the draft on Monday. Final copy on Friday. Acceptance requires totals to match the ledger.",
        [
            (R, "weekly returns report"),
            (R, "refunds by branch"),
            (R, "Monday"),
            (R, "Friday"),
            (R, "totals to match the ledger"),
        ],
        ["data", "responsibility"],
    ),
    case(
        DESIGN,
        "Create a visual identity for Théâtre Élan. Include 3 logos. We actually need 2 logos. Our budget is ₹42,000. Do not use stock fonts.",
        [
            (R, "visual identity"),
            (R, "3 logos"),
            (R, "2 logos"),
            (R, "₹42,000"),
            (X, "Do not use stock fonts", "stock fonts"),
        ],
        ["format", "schedule"],
        [(1, 2)],
    ),
]
