"""bolt review [analysis]

Reviews an analysis anywhere at or below the current project/analysis. 
With no argument, lists every in-progress analysis and lets you pick one.
"""

from ..context import require_context, save_context
from ..targets import collect_all_analyses
from ..utils import now_iso, prompt, choose_from_list, die

STATUS_MAP = {
    "c": "complete",
    "complete": "complete",
    "p": "in progress",
    "progress": "in progress",
    "in progress": "in progress",
    "i": "inconclusive",
    "inconclusive": "inconclusive",
    "f": "fail",
    "fail": "fail",
}


def register(subparsers):
    p = subparsers.add_parser(
        "review",
        help="Review an analysis's status (searches nested analyses too).",
        description=(
            "Review an analysis at or below the current project or "
            "analysis, including analyses nested inside other analyses. "
            "If none is given, you'll be prompted to choose from all "
            "in-progress analyses found."
        ),
    )
    p.add_argument(
        "analysis",
        nargs="?",
        default=None,
        help=(
            "Name or relative path of the analysis to review (e.g. "
            "'mapping' or './phylogeny/pathphynder'). If omitted, you'll be "
            "prompted to pick one."
        ),
    )
    p.set_defaults(func=run)


def run(args):
    directory, data = require_context(allowed_types={"project", "analysis"})

    include_root = data.get("type") == "analysis"
    all_analyses = collect_all_analyses(
        directory, include_archived=False, include_root=include_root
    )

    if not all_analyses:
        die("No analyses found to review here.")

    if args.analysis:
        target = args.analysis
        norm = target if target.startswith("./") else f"./{target}"
        matches = [
            e for e in all_analyses
            if e["data"]["name"] == target or e["rel"] in (target, norm)
        ]
        if not matches:
            die(f"No analysis matching '{target}' found below the current directory.")
        if len(matches) > 1:
            options = ", ".join(m["rel"] for m in matches)
            die(f"Multiple analyses match '{target}' ({options}); specify the full path.")
        entry = matches[0]
    else:
        in_progress = [e for e in all_analyses if e["data"].get("status") == "in progress"]
        if not in_progress:
            die("No in-progress analyses to review. Specify one explicitly instead.")
        print("In-progress analyses:")
        entry = choose_from_list(
            in_progress,
            formatter=lambda e: e["rel"],
            prompt_text="Select an analysis to review",
        )

    analysis_data = entry["data"]

    status_input = prompt("Status ([c]omplete / in [p]rogress / [i]nconclusive / [f]ail): ")
    status = STATUS_MAP.get(status_input.strip().lower())
    while status is None:
        status_input = prompt("Please enter one of c/p/i/f: ")
        status = STATUS_MAP.get(status_input.strip().lower())

    result_text = prompt("Status description: ")
    timestamp = now_iso()

    analysis_data.setdefault("reviews", []).append(
        {"timestamp": timestamp, "status": status, "result": result_text}
    )
    analysis_data["status"] = status
    analysis_data["status_description"] = result_text
    analysis_data["review_timestamp"] = timestamp

    save_context(entry["dir"], analysis_data)

    print(f"Recorded review for '{entry['rel']}': {status}")