#!/usr/bin/env python3
"""
main.py - Entry point for gitpulse CLI.

Usage:
    python -m gitpulse [REPO_PATH] [OPTIONS]
    gitpulse [REPO_PATH] [OPTIONS]
"""

import argparse
import os
import sys

from gitpulse import __version__
from gitpulse.analyzer import (
    get_basic_info,
    get_contributors,
    get_commit_dates,
    get_hottest_files,
    get_language_breakdown,
    get_recent_commits,
    build_heatmap,
)
from gitpulse.display import (
    console,
    render_header,
    render_summary,
    render_heatmap,
    render_contributors,
    render_hot_files,
    render_languages,
    render_recent_commits,
    render_error,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="gitpulse",
        description="⚡ gitpulse — Beautiful Git repository analytics in your terminal.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  gitpulse                         Analyse the current directory
  gitpulse /path/to/repo           Analyse a specific repository
  gitpulse . --top 5               Show only top 5 contributors and files
  gitpulse . --no-heatmap          Skip the commit heatmap
  gitpulse . --weeks 52            Show a full year of commit history
        """,
    )
    parser.add_argument(
        "repo",
        nargs="?",
        default=".",
        help="Path to the git repository (default: current directory)",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=10,
        metavar="N",
        help="Number of top contributors / files to show (default: 10)",
    )
    parser.add_argument(
        "--weeks",
        type=int,
        default=26,
        metavar="N",
        help="Number of weeks to show in the heatmap (default: 26)",
    )
    parser.add_argument(
        "--recent",
        type=int,
        default=10,
        metavar="N",
        help="Number of recent commits to display (default: 10)",
    )
    parser.add_argument(
        "--no-heatmap",
        action="store_true",
        help="Skip the commit activity heatmap",
    )
    parser.add_argument(
        "--no-files",
        action="store_true",
        help="Skip the hot files section",
    )
    parser.add_argument(
        "--no-languages",
        action="store_true",
        help="Skip the language breakdown section",
    )
    parser.add_argument(
        "--no-commits",
        action="store_true",
        help="Skip the recent commits section",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"gitpulse {__version__}",
    )
    return parser.parse_args()


def validate_repo(path: str) -> str:
    """Resolve and validate that a path is a git repository."""
    resolved = os.path.realpath(path)
    if not os.path.isdir(resolved):
        raise ValueError(f"'{path}' is not a directory.")
    git_dir = os.path.join(resolved, ".git")
    if not os.path.exists(git_dir):
        raise ValueError(f"'{resolved}' is not a git repository (no .git directory found).")
    return resolved


def main() -> None:
    args = parse_args()

    # ── Validate repository path ────────────────────────────────────────────
    try:
        repo_path = validate_repo(args.repo)
    except ValueError as e:
        render_error(str(e))
        sys.exit(1)

    # ── Gather data ─────────────────────────────────────────────────────────
    try:
        with console.status("[bold bright_green]Analysing repository…[/]", spinner="dots"):
            info = get_basic_info(repo_path)
            contributors = get_contributors(repo_path, top_n=args.top)
            commit_dates = get_commit_dates(repo_path)
            heatmap = build_heatmap(commit_dates, weeks=args.weeks)
            hot_files = get_hottest_files(repo_path, top_n=args.top)
            languages = get_language_breakdown(repo_path)
            recent = get_recent_commits(repo_path, n=args.recent)
    except RuntimeError as e:
        render_error(str(e))
        sys.exit(1)

    # ── Render ───────────────────────────────────────────────────────────────
    render_header(info["name"])
    render_summary(info)

    if not args.no_heatmap:
        render_heatmap(heatmap)

    render_contributors(contributors)

    if not args.no_files:
        render_hot_files(hot_files)

    if not args.no_languages:
        render_languages(languages)

    if not args.no_commits:
        render_recent_commits(recent)


if __name__ == "__main__":
    main()
