#!/usr/bin/env python3
"""
get_total_pages.py — atomic helper for `reproduce-all-pages-basic-tex`.

Runs `pdfinfo <pdf_path>` and prints the total page count to stdout as a
bare integer. Exits 0 on success, non-zero on any failure.

Usage (from the SKILL.md):
    python3 get_total_pages.py <pdf_path>

Exit codes:
    0 — success; stdout is the integer page count (and nothing else)
    1 — pdfinfo couldn't read the PDF (missing file, not a PDF, encrypted, etc.)
    2 — usage error (wrong number of args, or pdfinfo output didn't contain
        a 'Pages:' line — surprising but worth flagging)

Why a bare integer on stdout: it composes cleanly with shell `$(...)` capture:
    N=$(python3 get_total_pages.py paper.pdf) && echo "paper has $N pages"

Design note: this helper duplicates ~15 lines of logic from
`reproduce-multiple-pages-basic-tex/helpers/validate_page_range.py`.
The duplication is intentional — the two helpers live in two different
skill directories, and cross-skill imports would couple them in a way
that's harder to reason about than 15 lines of copied code.
If a third consumer ever appears, extract into a shared base skill helper.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path


def get_total_pages(pdf_path: str) -> int:
    """
    Run `pdfinfo <pdf_path>` and parse the 'Pages:' line to return the
    total page count as an int. Raises CalledProcessError if pdfinfo fails,
    or ValueError if the output is missing the 'Pages:' line.
    """
    result = subprocess.run(
        ["pdfinfo", pdf_path],
        capture_output=True,
        text=True,
        check=True,
    )
    match = re.search(r"^Pages:\s+(\d+)", result.stdout, re.MULTILINE)
    if not match:
        raise ValueError(
            f"pdfinfo output did not contain a 'Pages:' line for {pdf_path}"
        )
    return int(match.group(1))


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: get_total_pages.py <pdf_path>", file=sys.stderr)
        return 2

    pdf_path = sys.argv[1]
    if not Path(pdf_path).is_file():
        print(f"ERROR: PDF file not found: {pdf_path}", file=sys.stderr)
        return 1

    try:
        total = get_total_pages(pdf_path)
    except subprocess.CalledProcessError as exc:
        print(
            f"ERROR: pdfinfo failed on {pdf_path} "
            f"(exit code {exc.returncode}): {exc.stderr.strip()}",
            file=sys.stderr,
        )
        return 1
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    # Stdout: bare integer only, so shell $(...) capture works cleanly.
    print(total)
    return 0


if __name__ == "__main__":
    sys.exit(main())
