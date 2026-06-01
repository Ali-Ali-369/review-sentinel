from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import TextIO

from .checks import analyze_review
from .diff_parser import parse_unified_diff
from .report import render_json, render_markdown


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="review-sentinel",
        description="Create a maintainer review checklist from a unified diff.",
    )
    parser.add_argument("patch", type=Path, help="Path to a unified diff file.")
    parser.add_argument("--tests", type=Path, help="Optional test log path.")
    parser.add_argument(
        "--format",
        choices=("markdown", "json"),
        default="markdown",
        help="Report format.",
    )
    return parser


def main(argv: list[str] | None = None, stdout: TextIO | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    out = stdout or sys.stdout

    try:
        patch_text = args.patch.read_text(encoding="utf-8")
    except OSError as exc:
        parser.error(f"could not read {args.patch}: {exc}")

    test_log = None
    if args.tests:
        try:
            test_log = args.tests.read_text(encoding="utf-8")
        except OSError as exc:
            parser.error(f"could not read {args.tests}: {exc}")

    report = analyze_review(parse_unified_diff(patch_text), test_log)
    rendered = render_json(report) if args.format == "json" else render_markdown(report)
    out.write(rendered)
    return 0
