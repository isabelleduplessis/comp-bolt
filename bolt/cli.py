"""Comp-BOLT command line interface."""

import argparse
import sys

from . import __version__
from .commands import (
    init_cmd,
    new_cmd,
    review_cmd,
    note_cmd,
    result_cmd,
    update_cmd,
    archive_cmd,
    log_cmd,
)
from .context import find_project_root
from .targets import collect_all_analyses

DESCRIPTION = (
    "Comp-BOLT: Comp Bio project Organization, Logging, and Tracing\n"
    "Version: 0.1.0\n"
)

EPILOG = """\
Type 'q' at any prompt to cancel. Run 'bolt <command> -h' for help on a
specific command.
"""


def build_parser():
    parser = argparse.ArgumentParser(
        prog="bolt",
        description=DESCRIPTION,
        epilog=EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "-v", "--version", action="version", version=f"bolt {__version__}"
    )

    subparsers = parser.add_subparsers(dest="command", metavar="<command>")
    parser.set_defaults(func=archive_cmd.show_status)

    init_cmd.register(subparsers)
    new_cmd.register(subparsers)
    review_cmd.register(subparsers)
    note_cmd.register(subparsers)
    result_cmd.register(subparsers)
    update_cmd.register(subparsers)
    archive_cmd.register(subparsers)
    log_cmd.register(subparsers)

    return parser


def _warn_pending_jobs():
    """Warn about in-progress analyses anywhere in the project."""
    root_dir, root_data = find_project_root()
    if root_dir is None:
        return

    all_analyses = collect_all_analyses(root_dir, cwd=root_dir, include_archived=False)
    pending = [e for e in all_analyses if e["data"].get("status") == "in progress"]
    if not pending:
        return

    count = len(pending)
    noun = "analysis" if count == 1 else "analyses"
    verb = "has" if count == 1 else "have"
    pronoun = "it" if count == 1 else "them"
    print(f"{count} {noun} currently {verb} in progress status. Run bolt review to update {pronoun}.\n")


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv if argv is not None else sys.argv[1:])
    if args.command is None:
        print(parser.format_help())
    if args.command == "review":
        _warn_pending_jobs()
    args.func(args)


if __name__ == "__main__":
    main()
