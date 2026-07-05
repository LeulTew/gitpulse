"""
display.py - Rich-powered terminal display for gitpulse.
Renders all panels: summary, heatmap, contributors, hot files, languages, commits.
"""

from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.columns import Columns
from rich.text import Text
from rich.rule import Rule
from rich import box
from rich.style import Style
from rich.padding import Padding
from rich.align import Align

console = Console()

# ── Heatmap colour palette (low → high commit density) ─────────────────────
HEAT_CHARS = [" ", "░", "▒", "▓", "█"]
HEAT_STYLES = [
    "on grey11",
    "green4 on grey11",
    "green3 on grey11",
    "bright_green on grey11",
    "bold bright_green on grey11",
]
DAY_LABELS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def _heat_char(count: int, max_count: int) -> tuple[str, str]:
    """Map a commit count to a block character and style."""
    if count == 0:
        return HEAT_CHARS[0], HEAT_STYLES[0]
    idx = min(int(count / max_count * 4) + 1, 4)
    return HEAT_CHARS[idx], HEAT_STYLES[idx]


def render_header(repo_name: str) -> None:
    """Print a big, colourful header."""
    title = Text()
    title.append("⚡ git", style="bold white")
    title.append("pulse", style="bold bright_green")
    title.append(f"  —  {repo_name}", style="dim white")
    console.print()
    console.print(Align.center(title))
    console.print(Rule(style="bright_green dim"))
    console.print()


def render_summary(info: dict) -> None:
    """Render a summary panel with key repository metrics."""
    items = [
        ("🌿 Branch", info["branch"]),
        ("🔀 Branches", str(info["branch_count"])),
        ("📦 Commits", f"{info['total_commits']:,}"),
        ("📅 First Commit", info["first_commit"]),
        ("🕐 Last Commit", info["last_commit"]),
    ]

    table = Table(box=None, show_header=False, padding=(0, 2))
    table.add_column("key", style="dim cyan", no_wrap=True)
    table.add_column("value", style="bold white")
    for key, val in items:
        table.add_row(key, val)

    console.print(
        Panel(table, title="[bold bright_green]📊 Repository Summary[/]", border_style="bright_green", padding=(1, 2))
    )
    console.print()


def render_heatmap(heatmap: dict) -> None:
    """Render a GitHub-style commit heatmap."""
    grid = heatmap["grid"]       # list of week columns, each with 7 day rows
    max_count = heatmap["max_count"]
    week_labels = heatmap["week_labels"]

    # Build the label row
    label_text = Text("     ", style="dim")
    for label in week_labels:
        label_text.append(f"{label:<3}", style="dim yellow")

    # Build each day row
    day_texts = [Text(f"{DAY_LABELS[d][:3]}  ", style="dim cyan") for d in range(7)]

    for week_col in grid:
        for day_idx, count in enumerate(week_col):
            char, style = _heat_char(count, max_count)
            day_texts[day_idx].append(f"{char} ", style=style)

    # Assemble into a panel
    lines = [label_text] + day_texts
    renderable = Text("\n").join(lines)

    # Legend
    legend = Text("\n  Less  ", style="dim")
    for i, (ch, st) in enumerate(zip(HEAT_CHARS, HEAT_STYLES)):
        legend.append(ch + " ", style=st)
    legend.append("  More", style="dim")

    combined = Text()
    combined.append_text(renderable)
    combined.append("\n")
    combined.append_text(legend)

    console.print(
        Panel(
            combined,
            title="[bold bright_green]🗓️  Commit Activity (last 26 weeks)[/]",
            border_style="bright_green",
            padding=(1, 2),
        )
    )
    console.print()


def render_contributors(contributors: list[dict]) -> None:
    """Render a leaderboard table of top contributors."""
    if not contributors:
        return

    total = sum(c["commits"] for c in contributors)

    table = Table(
        box=box.SIMPLE_HEAVY,
        border_style="bright_green",
        header_style="bold bright_green",
        show_edge=True,
        padding=(0, 1),
    )
    table.add_column("#", style="dim", justify="right", width=4)
    table.add_column("Contributor", style="bold white", min_width=20)
    table.add_column("Commits", style="bold cyan", justify="right", width=10)
    table.add_column("Share", style="green", justify="right", width=8)
    table.add_column("Bar", min_width=20)

    max_commits = contributors[0]["commits"] if contributors else 1

    for i, c in enumerate(contributors, 1):
        medal = {1: "🥇", 2: "🥈", 3: "🥉"}.get(i, f" {i}.")
        bar_len = int(c["commits"] / max_commits * 20)
        bar = "█" * bar_len + "░" * (20 - bar_len)
        pct = f"{c['commits']/total*100:.1f}%"
        table.add_row(medal, c["name"], str(c["commits"]), pct, f"[green]{bar}[/]")

    console.print(Panel(table, title="[bold bright_green]👥 Top Contributors[/]", border_style="bright_green", padding=(0, 1)))
    console.print()


def render_hot_files(files: list[dict]) -> None:
    """Render a table of the most frequently changed files."""
    if not files:
        return

    max_changes = files[0]["changes"] if files else 1

    table = Table(
        box=box.SIMPLE_HEAVY,
        border_style="bright_green",
        header_style="bold bright_green",
        show_edge=True,
        padding=(0, 1),
    )
    table.add_column("#", style="dim", justify="right", width=4)
    table.add_column("File", style="bold white")
    table.add_column("Changes", style="bold cyan", justify="right", width=10)
    table.add_column("Heat", min_width=20)

    for i, f in enumerate(files, 1):
        bar_len = int(f["changes"] / max_changes * 20)
        bar = "🔥" * max(1, bar_len // 2)
        table.add_row(str(i), f["file"], str(f["changes"]), bar)

    console.print(
        Panel(table, title="[bold bright_green]🔥 Hottest Files[/]", border_style="bright_green", padding=(0, 1))
    )
    console.print()


def render_languages(languages: list[dict]) -> None:
    """Render a horizontal bar chart of language/file-type breakdown."""
    if not languages:
        return

    table = Table(box=None, show_header=False, padding=(0, 1))
    table.add_column("ext", style="bold cyan", width=12)
    table.add_column("bar", min_width=30)
    table.add_column("count", style="dim white", justify="right", width=8)
    table.add_column("pct", style="bold white", justify="right", width=7)

    max_pct = languages[0]["percent"] if languages else 1
    colours = ["bright_green", "cyan", "yellow", "magenta", "blue", "white", "red"]

    for i, lang in enumerate(languages):
        colour = colours[i % len(colours)]
        bar_len = int(lang["percent"] / max_pct * 30)
        bar = f"[{colour}]" + "█" * bar_len + f"[/{colour}][dim]" + "░" * (30 - bar_len) + "[/dim]"
        table.add_row(
            f".{lang['ext']}" if lang["ext"] != "(no ext)" else lang["ext"],
            bar,
            str(lang["count"]),
            f"{lang['percent']}%",
        )

    console.print(
        Panel(table, title="[bold bright_green]🗣️  Language Breakdown[/]", border_style="bright_green", padding=(1, 2))
    )
    console.print()


def render_recent_commits(commits: list[dict]) -> None:
    """Render a table of the most recent commits."""
    if not commits:
        return

    table = Table(
        box=box.SIMPLE_HEAVY,
        border_style="bright_green",
        header_style="bold bright_green",
        show_edge=True,
        padding=(0, 1),
    )
    table.add_column("Hash", style="bold yellow", width=9)
    table.add_column("Date", style="dim cyan", width=12)
    table.add_column("Author", style="bold magenta", width=18)
    table.add_column("Message", style="white")

    for c in commits:
        table.add_row(
            c["hash"],
            c["date"],
            c["author"][:17],
            c["message"][:70] + ("…" if len(c["message"]) > 70 else ""),
        )

    console.print(
        Panel(table, title="[bold bright_green]📋 Recent Commits[/]", border_style="bright_green", padding=(0, 1))
    )
    console.print()


def render_error(message: str) -> None:
    """Display a formatted error message."""
    console.print(
        Panel(f"[bold red]✖  {message}[/]", border_style="red", title="[red]Error[/]")
    )
