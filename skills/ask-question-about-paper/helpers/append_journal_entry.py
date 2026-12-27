#!/usr/bin/env python3
"""
append_journal_entry.py — atomic helper for the Cat-1 paper-reading journal skills.

Appends a new indexed entry to a Cat-1 journal file. The journal is a
sequence of YAML documents separated by `---` markers inside a `.md` file:

    - Document 0: journal metadata (paper name, skill name, creation date)
    - Document 1..N: indexed entries (request, excerpt, location, comments)

This helper handles:
    - First-use bootstrapping (creates the file + metadata document if missing)
    - Auto-incrementing the entry index (finds max existing index, adds 1)
    - Auto-filling `date` (today) and `status` (defaults to "matched")
    - Clean YAML rendering with literal-block `|` syntax for multi-line strings

Usage:
    python3 append_journal_entry.py <journal_path> <entry_yaml_path> \\
                                    [--paper <name>] [--skill <name>]

    <journal_path>     — path to the journal .md file (created if missing)
    <entry_yaml_path>  — path to a YAML file containing the entry fields
    --paper, --skill   — only used when bootstrapping a new journal

The entry YAML file should contain fields like:

    request: |
      the passage about convergence speed
    excerpt: |
      the explicit inverse method achieved convergence in just 328 iterations
    location:
      page_pdf: 17
      page_printed: 142
      section: "Case 3"
      surrounding_context: |
        Second paragraph after Fig. 22
    comments: |
      13.3x speedup over implicit method

Fields `index`, `date`, and `status` are auto-filled if not provided.

Exit codes:
    0 — success; new index printed to stdout
    1 — entry YAML file missing or unparseable
    2 — usage error
"""

from __future__ import annotations

import argparse
import datetime
import sys
from pathlib import Path

import yaml


# ---------------------------------------------------------------------------
# Custom YAML Dumper: renders multi-line strings with literal-block `|` style
# instead of PyYAML's default quoted-with-escapes rendering.
# ---------------------------------------------------------------------------

class CleanDumper(yaml.SafeDumper):
    """SafeDumper subclass that uses `|` block-literal style for multi-line
    strings and preserves dict insertion order."""
    pass


def _str_representer(dumper: yaml.Dumper, data: str) -> yaml.ScalarNode:
    """Use block-literal `|` style for strings containing newlines,
    plain/quoted style for single-line strings."""
    # Strip trailing whitespace/newlines for cleanliness before deciding style
    clean = data.rstrip()
    if "\n" in clean:
        return dumper.represent_scalar(
            "tag:yaml.org,2002:str", clean, style="|"
        )
    return dumper.represent_scalar("tag:yaml.org,2002:str", data.strip())


CleanDumper.add_representer(str, _str_representer)


def _dump_yaml(data: dict) -> str:
    """Dump a single dict as a YAML document using the CleanDumper."""
    return yaml.dump(
        data,
        Dumper=CleanDumper,
        default_flow_style=False,
        sort_keys=False,
        allow_unicode=True,
    ).rstrip()


# ---------------------------------------------------------------------------
# Journal read / write
# ---------------------------------------------------------------------------

def read_journal(journal_path: Path) -> tuple[dict | None, list[dict]]:
    """
    Parse the journal file into (metadata, entries).

    Returns (None, []) if the file doesn't exist or is empty.
    The first YAML document is treated as metadata if it contains
    a `journal_metadata` key; otherwise all documents are entries.
    """
    if not journal_path.exists() or journal_path.stat().st_size == 0:
        return None, []

    with open(journal_path, "r", encoding="utf-8") as f:
        docs = list(yaml.safe_load_all(f))

    # Filter None docs (from trailing `---` markers)
    docs = [d for d in docs if d is not None]

    if not docs:
        return None, []

    first = docs[0]
    if isinstance(first, dict) and "journal_metadata" in first:
        return first, [d for d in docs[1:] if isinstance(d, dict)]
    return None, [d for d in docs if isinstance(d, dict)]


def next_index(entries: list[dict]) -> int:
    """Return max(index) + 1 across existing entries, or 1 if none."""
    if not entries:
        return 1
    indices = [e.get("index", 0) for e in entries]
    return max(indices) + 1


def write_journal(
    journal_path: Path,
    metadata: dict,
    entries: list[dict],
) -> None:
    """
    Write the full journal as a sequence of YAML documents separated by
    `---` markers. Metadata is the first document; entries follow.
    """
    parts: list[str] = []

    if metadata:
        parts.append(_dump_yaml(metadata))

    for entry in entries:
        parts.append(_dump_yaml(entry))

    journal_path.parent.mkdir(parents=True, exist_ok=True)
    journal_path.write_text(
        "\n---\n".join(parts) + "\n",
        encoding="utf-8",
    )


# ---------------------------------------------------------------------------
# Entry construction helpers
# ---------------------------------------------------------------------------

# Preferred display order for entry fields (yaml.dump with sort_keys=False
# preserves dict insertion order, so reordering the dict controls output).
PREFERRED_ORDER = [
    "index",
    "date",
    "status",
    "request",
    "excerpt",
    "location",
    "comments",
]


def order_entry(entry: dict) -> dict:
    """Return a new dict with keys in PREFERRED_ORDER first, then any extras."""
    ordered: dict = {}
    for key in PREFERRED_ORDER:
        if key in entry:
            ordered[key] = entry[key]
    for key in entry:
        if key not in ordered:
            ordered[key] = entry[key]
    return ordered


def build_metadata(paper: str, skill: str) -> dict:
    """Construct the metadata document for a new journal."""
    return {
        "journal_metadata": {
            "paper": paper,
            "skill": skill,
            "created": datetime.date.today().isoformat(),
            "format": (
                "YAML documents separated by --- markers. "
                "First doc = metadata, subsequent docs = indexed entries. "
                "Machine-friendly format consumed by Cat-2 highlighting skills."
            ),
        }
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(
        description="Append an indexed YAML entry to a Cat-1 journal file."
    )
    parser.add_argument(
        "journal_path",
        help="Path to the journal .md file (created if missing).",
    )
    parser.add_argument(
        "entry_yaml_path",
        help="Path to a YAML file containing the new entry's fields.",
    )
    parser.add_argument(
        "--paper",
        default="unknown",
        help="Paper stem name (only used when bootstrapping a fresh journal).",
    )
    parser.add_argument(
        "--skill",
        default="unknown",
        help="Skill name (only used when bootstrapping a fresh journal).",
    )
    args = parser.parse_args()

    journal_path = Path(args.journal_path)
    entry_yaml_path = Path(args.entry_yaml_path)

    # --- validate entry file ---
    if not entry_yaml_path.is_file():
        print(
            f"ERROR: entry YAML file not found: {entry_yaml_path}",
            file=sys.stderr,
        )
        return 1

    try:
        with open(entry_yaml_path, "r", encoding="utf-8") as f:
            new_entry = yaml.safe_load(f)
    except yaml.YAMLError as exc:
        print(f"ERROR: entry YAML is unparseable: {exc}", file=sys.stderr)
        return 1

    if not isinstance(new_entry, dict):
        print(
            f"ERROR: entry YAML must be a mapping (got {type(new_entry).__name__})",
            file=sys.stderr,
        )
        return 1

    # --- read existing journal or bootstrap ---
    metadata, entries = read_journal(journal_path)

    if metadata is None:
        metadata = build_metadata(args.paper, args.skill)

    # --- auto-fill entry fields ---
    idx = next_index(entries)
    new_entry.setdefault("index", idx)
    new_entry.setdefault("date", datetime.date.today().isoformat())
    new_entry.setdefault("status", "matched")

    entries.append(order_entry(new_entry))

    # --- write ---
    write_journal(journal_path, metadata, entries)

    # stdout: the new index (for shell $(...) capture)
    print(idx)
    return 0


if __name__ == "__main__":
    sys.exit(main())
