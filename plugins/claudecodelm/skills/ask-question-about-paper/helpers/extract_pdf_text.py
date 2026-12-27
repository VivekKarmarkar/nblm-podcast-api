#!/usr/bin/env python3
"""
extract_pdf_text.py — atomic helper for `reproduce-page-basic`.

Wraps `pdftotext -layout -f N -l N <pdf>` and writes the result to stdout.
The `-layout` flag preserves column structure and spacing, which is
important for distinguishing section headers from body text and for
keeping table-cell content on the same visual line.

Usage:
    python3 extract_pdf_text.py <pdf_path> --page <N> > out.txt
    python3 extract_pdf_text.py <pdf_path> --page <N> --out out.txt

Returns 0 on success, 1 on pdftotext failure or missing file.

This helper is intentionally thin — the goal is to expose `pdftotext`
through a stable, skill-scoped interface so downstream helpers can
assume a consistent input format. Doing one thing and doing it well.
"""

import argparse
import os
import subprocess
import sys


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Extract text from a single PDF page via pdftotext -layout."
    )
    parser.add_argument("pdf_path", help="Path to source PDF (must have text layer).")
    parser.add_argument(
        "--page", "-p", type=int, required=True, help="1-indexed page number to extract."
    )
    parser.add_argument(
        "--out", "-o", default=None, help="Optional output file path (defaults to stdout)."
    )
    args = parser.parse_args()

    if not os.path.isfile(args.pdf_path):
        print(f"error: file not found: {args.pdf_path}", file=sys.stderr)
        return 1

    # Use "-" as the output arg to stream to stdout from pdftotext.
    out_target = args.out if args.out else "-"
    cmd = [
        "pdftotext",
        "-layout",
        "-f",
        str(args.page),
        "-l",
        str(args.page),
        args.pdf_path,
        out_target,
    ]

    try:
        result = subprocess.run(cmd, check=False, capture_output=(out_target == "-"))
    except FileNotFoundError:
        print("error: pdftotext not installed. Install poppler-utils.", file=sys.stderr)
        return 1

    if result.returncode != 0:
        print(
            f"error: pdftotext exited with status {result.returncode}",
            file=sys.stderr,
        )
        if result.stderr:
            sys.stderr.write(result.stderr.decode("utf-8", errors="replace"))
        return 1

    if out_target == "-":
        sys.stdout.write(result.stdout.decode("utf-8", errors="replace"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
