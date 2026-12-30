"""Release lock 1. Authored and labelled before the first run. No third-party sample."""

from .dataset import APP, COPY, DATA, DESIGN, OPS, OTHER, TOOL, WEB, C, O, R, U, X, case

VERSION = "release-lock-1"
CASES = [
    case(
        WEB,
        "Build a website for a ceramics studio. Include a class calendar. Accounts aren’t needed. Add deposits only after board approval. Due by May 12.",
        [
            (R, "website"),
            (R, "class calendar"),
            (X, "Accounts"),
            (C, "deposits"),
            (R, "May 12"),
        ],
        ["pages", "budget", "responsibility"],
    ),
    case(
        APP,
        "Develop a field app. Support iOS only. Support Android. Never upload location. Voice notes would be nice.",
        [
            (R, "field app"),
            (R, "iOS only"),
            (R, "Android"),
            (X, "location"),
            (O, "Voice notes"),
        ],
        ["schedule", "budget"],
        [(1, 2)],
    ),
    case(
        TOOL,
        "Replace the paper register. Operators must scan passes. Export attendance only if the principal agrees. Budget is $480. Updated budget is $520.",
        [
            (R, "paper register"),
            (R, "scan passes"),
            (C, "attendance"),
            (R, "$480"),
            (R, "$520"),
        ],
        ["schedule", "responsibility"],
        [(3, 4)],
    ),
    case(
        DATA,
        "Create a dashboard for clinic visits. Pull from Snowflake. Show weekly totals. Do not expose names. Prototype in 8 days. Launch in 4 weeks.",
        [
            (R, "dashboard"),
            (R, "Snowflake"),
            (R, "weekly totals"),
            (X, "names"),
            (R, "8 days"),
            (R, "4 weeks"),
        ],
        ["budget", "responsibility", "acceptance"],
    ),
    case(
        DESIGN,
        "Design four posters for the orchestra. The sponsor requires seven posters. Keep it elegant. No photography. Supply PDF files.",
        [
            (R, "four posters"),
            (R, "seven posters"),
            (U, "elegant"),
            (X, "photography"),
            (R, "PDF files"),
        ],
        ["budget", "schedule"],
        [(0, 1)],
    ),
    case(
        COPY,
        "Write a newsletter for subscribers. The client will supply photos. Video is optional. Avoid sales jargon. Send a preview by Thursday.",
        [
            (R, "newsletter"),
            (R, "supply photos"),
            (O, "Video"),
            (X, "sales jargon"),
            (R, "Send a preview"),
            (R, "Thursday"),
        ],
        ["budget", "acceptance"],
    ),
    case(
        OPS,
        "Arrange a retreat for 32. Reserve cabins if funding clears. Our coordinator will handle meals. Skip printed tickets. Costs must stay below £980.",
        [
            (R, "retreat"),
            (C, "cabins"),
            (R, "handle meals"),
            (X, "printed tickets"),
            (R, "£980"),
        ],
        ["schedule", "acceptance"],
    ),
    case(
        OTHER,
        "Translate the catalogue to العربية. Preserve the names Café́ and 東京. No machine translation. Deliver by Monday. Revised deadline is Friday.",
        [
            (R, "العربية"),
            (R, "Preserve the names"),
            (X, "machine translation"),
            (R, "Monday"),
            (R, "Friday"),
        ],
        ["budget", "responsibility"],
        [(3, 4)],
    ),
    case(
        WEB,
        "Create a portal. Add registration. Registration is only needed if the pilot succeeds. Include a help page. No ads.",
        [
            (R, "portal"),
            (R, "Add registration"),
            (C, "Registration is only needed"),
            (R, "help page"),
            (X, "ads"),
        ],
        ["budget", "schedule"],
        [(1, 2)],
    ),
    case(
        DESIGN,
        "Make three illustrations. We now need five illustrations. Use muted colours. The client will provide references.",
        [
            (R, "three illustrations"),
            (R, "five illustrations"),
            (U, "muted colours"),
            (R, "provide references"),
        ],
        ["format", "schedule", "budget"],
        [(0, 1)],
    ),
    case(
        TOOL,
        "Build a scheduler for managers. Do not add SMS, but include email reminders. Payroll sync isn't necessary. Deadline is 18 days.",
        [
            (R, "scheduler"),
            (X, "SMS"),
            (R, "email reminders"),
            (X, "Payroll sync"),
            (R, "18 days"),
        ],
        ["budget", "responsibility"],
    ),
    case(
        DATA,
        "Produce a daily inventory report. Break down stock by depot. Weekly forecasting is optional. The client will provide a CSV. Budget is undecided.",
        [
            (R, "inventory report"),
            (R, "stock by depot"),
            (O, "forecasting"),
            (R, "provide a CSV"),
            (U, "undecided"),
        ],
        ["schedule", "acceptance"],
    ),
]
