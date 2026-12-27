#!/usr/bin/env python3
"""
append_journal_entry.py — atomic helper for the Cat-1 highlighting-journal skills.

Appends a new indexed entry to a Cat-1 journal file. The journal is a
markdown-ish file whose contents are a sequence of YAML documents
separated by `---` markers. The first YAML document is journal metadata
(paper, skill, created date). Subsequent documents are indexed entries.

This helper:
  1. Reads the journal file if it exists, or creates it with a metadata
     YAML document at the top if missing (bootstrapping first-use).
  2. Parses all YAML documents in the file via yaml.safe_load_all().
  3. Finds the highest existing `index` across entries, or starts at 0 if none.
  4. Reads a new entry's YAML from <entry_yaml_path>.
  5. Injects `index = max+1` and (if missing) `date = today` and
     (if missing) `status = matched`.
  6. Appends the new entry as an additional YAML document to the journal.
  7. Prints the new index to stdout.

Usage:
    python3 append_journal_entry.py <journal_path> <entry_yaml_path> \\
                                    [--paper <name>] [--skill <name>]

The --paper and --skill args are only used when creating a fresh journal
(they populate the metadata block). If the journal already exists, they
are ignored.

Exit codes:
    0 — success; new index printed to stdout
    1 — entry YAML file missing or unparseable
    2 — usage error

Design note: the journal file extension is `.md` (per the Cat-1 skill spec)
but the contents are strictly YAML documents. The `.md` is for human-grep
affordance, not for markdown rendering.
"""

from __future__ import annotations

import argparse
import datetime
import sys
from pathlib import Path

import yaml


def read_journal(journal_path: Path) -> tuple[dict, list[dict]]:
    """
    Return (metadata, entries). If the file doesn't exist or is empty,
    both are returned as empty dict / empty list.
    """
    if not journal_path.exists() or journal_path.stat().st_size == 0:
        return {}, []

    with open(journal_path, "r", encoding="utf-8") as f:
        docs = list(yaml.safe_load_all(f))

    # Filter out None docs (can happen from trailing `---`)
    docs = [d for d in docs if d is not None]

    if not docs:
        return {}, []

    # Heuristic: the first doc is metadata if it has a `journal_metadata` key.
    # Otherwise treat everything as entries.
    first = docs[0]
    if isinstance(first, dict) and "journal_metadata" in first:
        return first, docs[1:]
    return {}, docs


def next_index(entries: list[dict]) -> int:
    """Return max(index) + 1 across existing entries, or 1 if empty."""
    if not entries:
        return 1
    indices = [e.get("index", 0) for e in entries if isinstance(e, dict)]
    return (max(indices) if indices else 0) + 1


def write_journal(
    journal_path: Path, metadata: dict, entries: list[dict]
) -> None:
    """
    Write the journal back as a sequence of YAML documents separated by
    `---` markers. Metadata is the first document; entries follow.
    """
    parts: list[str] = []
    if metadata:
        parts.append(
            yaml.safe_dump(
                metadata, default_flow_style=False, sort_keys=False, allow_unicode=True
            ).rstrip()
        )
    for entry in entries:
        parts.append(
            yaml.safe_dump(
                entry, default_flow_style=False, sort_keys=False, allow_unicode=True
            ).rstrip()
        )

    body = "\n---\n".join(parts)
    journal_path.write_text(body + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Append an indexed YAML entry to a Cat-1 journal file."
    )
    parser.add_argument("journal_path", help="Path to the journal .md file.")
    parser.add_argument(
        "entry_yaml_path",
        help="Path to a YAML file containing the entry fields to append.",
    )
    parser.add_argument(
        "--paper",
        default=None,
        help="Paper stem name (only used when creating a fresh journal).",
    )
    parser.add_argument(
        "--skill",
        default=None,
        help="Skill name (only used when creating a fresh journal).",
    )
    args = parser.parse_args()

    journal_path = Path(args.journal_path)
    entry_yaml_path = Path(args.entry_yaml_path)

    if not entry_yaml_path.is_file():
        print(
            f"ERROR: entry YAML file not found: {entry_yaml_path}", file=sys.stderr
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
            f"ERROR: entry YAML must be a top-level mapping (got {type(new_entry).__name__})",
            file=sys.stderr,
        )
        return 1

    # Read existing journal (or prepare empty)
    metadata, entries = read_journal(journal_path)

    # Bootstrap metadata on first use
    if not metadata:
        metadata = {
            "journal_metadata": {
                "paper": args.paper or "unknown",
                "skill": args.skill or "unknown",
                "created": datetime.date.today().isoformat(),
                "format": (
                    "YAML documents separated by --- markers. First doc is "
                    "metadata, subsequent docs are indexed entries. "
                    "Machine-friendly format for Cat-2 highlighting skills."
                ),
            }
        }

    # Fill in auto fields on the new entry
    idx = next_index(entries)
    new_entry.setdefault("index", idx)
    new_entry.setdefault("date", datetime.date.today().isoformat())
    new_entry.setdefault("status", "matched")

    # Reorder fields so the important ones come first (yaml.safe_dump
    # preserves insertion order when sort_keys=False)
    preferred_order = [
        "index",
        "date",
        "status",
        "request",
        "excerpt",
        "location",
        "comments",
    ]
    ordered_entry = {}
    for key in preferred_order:
        if key in new_entry:
            ordered_entry[key] = new_entry[key]
    for key in new_entry:
        if key not in ordered_entry:
            ordered_entry[key] = new_entry[key]

    entries.append(ordered_entry)

    # Make sure the journal directory exists
    journal_path.parent.mkdir(parents=True, exist_ok=True)

    write_journal(journal_path, metadata, entries)
    print(idx)
    return 0


if __name__ == "__main__":
    sys.exit(main())
