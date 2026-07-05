# ⚡ gitpulse

> Beautiful Git repository analytics — right in your terminal.

`gitpulse` is a command-line tool that analyses any local Git repository and renders a rich, colour-coded dashboard showing contributor stats, a commit-activity heatmap, hottest files, language breakdown, and recent commits.

---

## ✨ Features

| Section | What it shows |
|---|---|
| **Repository Summary** | Current branch, total commits, first & last commit date |
| **Commit Heatmap** | GitHub-style activity grid for the past 26 weeks |
| **Top Contributors** | Leaderboard with commit count, share %, and a visual bar |
| **Hottest Files** | Files that change most often (great for spotting churn) |
| **Language Breakdown** | File-type distribution across the whole repo |
| **Recent Commits** | The last N commits with hash, author, date, and message |

---

## 🚀 Getting Started

### Prerequisites

- Python 3.11+
- Git installed and available on your `PATH`

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/gitpulse.git
cd gitpulse

# 2. Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Install the package (editable mode for development)
pip install -e .
```

### Usage

```bash
# Analyse the current directory (must be inside a git repo)
gitpulse

# Analyse a specific repository
gitpulse /path/to/any/repo

# Show top 5 contributors and files instead of 10
gitpulse . --top 5

# Show a full year of commit history in the heatmap
gitpulse . --weeks 52

# Show 20 recent commits
gitpulse . --recent 20

# Skip the heatmap (useful on narrow terminals)
gitpulse . --no-heatmap

# You can also run it as a Python module
python -m gitpulse /path/to/repo
```

### All options

```
positional arguments:
  repo              Path to the git repository (default: current directory)

options:
  --top N           Top N contributors / files to show (default: 10)
  --weeks N         Weeks to show in the heatmap (default: 26)
  --recent N        Recent commits to display (default: 10)
  --no-heatmap      Skip the commit activity heatmap
  --no-files        Skip the hot files section
  --no-languages    Skip the language breakdown section
  --no-commits      Skip the recent commits section
  --version         Show version and exit
```

---

## 🏗️ Project Structure

```
gitpulse/
├── gitpulse/
│   ├── __init__.py      # Package version
│   ├── __main__.py      # CLI entry point & argument parsing
│   ├── analyzer.py      # Git data extraction (subprocess + git log)
│   └── display.py       # Rich-powered terminal rendering
├── pyproject.toml       # Build config & dependencies
├── .gitignore
└── README.md
```

---

## 🛠️ How It Works

`gitpulse` calls Git directly via Python's `subprocess` module — no git bindings or heavy libraries required. It parses the output of commands like `git log`, `git shortlog`, and `git ls-files` to extract structured data, then uses the [Rich](https://github.com/Textualize/rich) library to render a beautiful dashboard with tables, panels, and colour gradients.

---

## 📦 Dependencies

| Library | Purpose |
|---|---|
| [rich](https://github.com/Textualize/rich) | Terminal formatting — tables, panels, colours |

Everything else uses the Python standard library (`subprocess`, `argparse`, `collections`, `pathlib`, `datetime`).

---

## 🤝 Contributing

Pull requests and issues are welcome! If you find a bug or have a feature idea, open an issue.

---

## 📄 License

MIT — see [LICENSE](LICENSE) for details.
