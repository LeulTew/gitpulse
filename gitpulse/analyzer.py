"""
analyzer.py - Core Git repository analysis engine.
Runs git commands via subprocess and parses their output into structured data.
"""

import subprocess
import os
from datetime import datetime, timedelta
from collections import defaultdict
from pathlib import Path


def run_git(repo_path: str, args: list[str]) -> str:
    """Run a git command in the given repo and return stdout."""
    result = subprocess.run(
        ["git", "-C", repo_path] + args,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"git error: {result.stderr.strip()}")
    return result.stdout.strip()


def get_repo_name(repo_path: str) -> str:
    """Return the repository name (top-level directory name or remote origin)."""
    try:
        remote = run_git(repo_path, ["remote", "get-url", "origin"])
        # Extract repo name from URL like https://github.com/user/repo.git
        name = remote.rstrip("/").rstrip(".git").split("/")[-1].replace(".git", "")
        if name:
            return name
    except Exception:
        pass
    return Path(repo_path).resolve().name


def get_basic_info(repo_path: str) -> dict:
    """Gather basic repository information."""
    try:
        branch = run_git(repo_path, ["rev-parse", "--abbrev-ref", "HEAD"])
    except Exception:
        branch = "unknown"

    try:
        all_branches = run_git(repo_path, ["branch", "-a", "--format=%(refname:short)"])
        branch_count = len([b for b in all_branches.splitlines() if b.strip()])
    except Exception:
        branch_count = 1

    try:
        total_commits = run_git(repo_path, ["rev-list", "--count", "HEAD"])
        total_commits = int(total_commits)
    except Exception:
        total_commits = 0

    try:
        first_commit_date = run_git(
            repo_path, ["log", "--reverse", "--format=%ai", "--max-count=1"]
        )
        first_commit_date = first_commit_date.split(" ")[0] if first_commit_date else "N/A"
    except Exception:
        first_commit_date = "N/A"

    try:
        last_commit_date = run_git(repo_path, ["log", "-1", "--format=%ai"])
        last_commit_date = last_commit_date.split(" ")[0] if last_commit_date else "N/A"
    except Exception:
        last_commit_date = "N/A"

    return {
        "name": get_repo_name(repo_path),
        "branch": branch,
        "branch_count": branch_count,
        "total_commits": total_commits,
        "first_commit": first_commit_date,
        "last_commit": last_commit_date,
    }


def get_contributors(repo_path: str, top_n: int = 10) -> list[dict]:
    """Return a list of top contributors sorted by commit count."""
    try:
        output = run_git(
            repo_path,
            ["shortlog", "-sne", "--all", "--no-merges"],
        )
    except Exception:
        return []

    contributors = []
    for line in output.splitlines():
        line = line.strip()
        if not line:
            continue
        parts = line.split("\t", 1)
        if len(parts) == 2:
            count = int(parts[0].strip())
            name_email = parts[1].strip()
            # Parse "Name <email>"
            if "<" in name_email:
                name = name_email[: name_email.index("<")].strip()
                email = name_email[name_email.index("<") + 1 : name_email.index(">")].strip()
            else:
                name = name_email
                email = ""
            contributors.append({"name": name, "email": email, "commits": count})

    contributors.sort(key=lambda x: x["commits"], reverse=True)
    return contributors[:top_n]


def get_commit_dates(repo_path: str) -> list[datetime]:
    """Return a list of commit datetimes for the current branch."""
    try:
        output = run_git(repo_path, ["log", "--format=%ai", "--no-merges"])
    except Exception:
        return []

    dates = []
    for line in output.splitlines():
        line = line.strip()
        if line:
            try:
                # Format: 2024-01-15 10:30:00 +0300
                dt = datetime.fromisoformat(line[:19])
                dates.append(dt)
            except Exception:
                pass
    return dates


def build_heatmap(dates: list[datetime], weeks: int = 26) -> dict:
    """
    Build a commit heatmap grid for the past `weeks` weeks.
    Returns a dict with keys: grid (list of 7 lists), max_count, week_labels.
    """
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    # Start from the most recent Sunday (or Monday) `weeks` weeks ago
    start = today - timedelta(weeks=weeks)
    # Align to Monday
    start = start - timedelta(days=start.weekday())

    # Count commits per day
    counts = defaultdict(int)
    for dt in dates:
        day = dt.replace(hour=0, minute=0, second=0, microsecond=0)
        counts[day] += 1

    # Build a 7-row (Mon-Sun), N-col (weeks) grid
    grid = []
    week_labels = []
    for week_offset in range(weeks):
        week_start = start + timedelta(weeks=week_offset)
        if week_offset % 4 == 0:
            week_labels.append(week_start.strftime("%b"))
        else:
            week_labels.append("")
        week_col = []
        for day_offset in range(7):
            day = week_start + timedelta(days=day_offset)
            week_col.append(counts.get(day, 0))
        grid.append(week_col)

    max_count = max((c for col in grid for c in col), default=1)
    return {"grid": grid, "max_count": max_count, "week_labels": week_labels}


def get_hottest_files(repo_path: str, top_n: int = 10) -> list[dict]:
    """Return the files changed most often (excluding deletions)."""
    try:
        output = run_git(
            repo_path,
            ["log", "--no-merges", "--name-only", "--format="],
        )
    except Exception:
        return []

    file_counts = defaultdict(int)
    for line in output.splitlines():
        line = line.strip()
        if line:
            file_counts[line] += 1

    sorted_files = sorted(file_counts.items(), key=lambda x: x[1], reverse=True)
    return [{"file": f, "changes": c} for f, c in sorted_files[:top_n]]


def get_language_breakdown(repo_path: str) -> list[dict]:
    """Return file counts grouped by extension (top languages)."""
    try:
        output = run_git(repo_path, ["ls-files"])
    except Exception:
        return []

    ext_counts = defaultdict(int)
    for line in output.splitlines():
        line = line.strip()
        if not line:
            continue
        ext = Path(line).suffix.lstrip(".").lower()
        if ext:
            ext_counts[ext] += 1
        else:
            ext_counts["(no ext)"] += 1

    total = sum(ext_counts.values()) or 1
    sorted_exts = sorted(ext_counts.items(), key=lambda x: x[1], reverse=True)

    results = []
    for ext, count in sorted_exts[:10]:
        results.append(
            {
                "ext": ext,
                "count": count,
                "percent": round(count / total * 100, 1),
            }
        )
    return results


def get_recent_commits(repo_path: str, n: int = 10) -> list[dict]:
    """Return the N most recent commits."""
    try:
        # Format: hash|author|date|subject
        output = run_git(
            repo_path,
            [
                "log",
                f"-{n}",
                "--no-merges",
                "--format=%h|%an|%ad|%s",
                "--date=short",
            ],
        )
    except Exception:
        return []

    commits = []
    for line in output.splitlines():
        parts = line.split("|", 3)
        if len(parts) == 4:
            commits.append(
                {
                    "hash": parts[0],
                    "author": parts[1],
                    "date": parts[2],
                    "message": parts[3],
                }
            )
    return commits
