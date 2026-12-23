#!/usr/bin/env python3
"""kdp-bleed-preflight: Zero-dependency Amazon KDP paperback spec calculator & read-only PDF preflight CLI.

MIT License. Independent open-source tool, not affiliated with Amazon KDP.
Read-only inspection only: never modifies PDFs. Always verify final files in Amazon KDP Print Previewer.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

from kdp_rules import (
    BLEED_EDGE_IN,
    KDP_TRIM_SIZES,
    PT_PER_IN,
    SIZE_TOLERANCE_PT,
    compute_spec,
    format_latex_snippet,
    format_typst_snippet,
    get_page_limits,
)
from pdf_boxes import inspect_pdf_file

TRIMGUARD_URL = "https://trimguard.deepfundai.com/?sample=bleed&utm_source=github"


def _diagnose_size_mismatch(actual_w_pt: float, actual_h_pt: float, spec: Dict[str, Any]) -> str:
    trim = spec["trim"]
    bleed = spec["bleed"]
    tw_pt = trim["width_in"] * PT_PER_IN
    th_pt = trim["height_in"] * PT_PER_IN
    exp_w_pt = spec["interior"]["target_width_pt"]
    exp_h_pt = spec["interior"]["target_height_pt"]

    if actual_w_pt <= 0 or actual_h_pt <= 0:
        return "Missing or unreadable MediaBox/CropBox."
    if abs(actual_w_pt - exp_h_pt) <= SIZE_TOLERANCE_PT and abs(actual_h_pt - exp_w_pt) <= SIZE_TOLERANCE_PT:
        return "Page orientation appears swapped (portrait vs landscape)."
    if bleed:
        if abs(actual_w_pt - tw_pt) <= SIZE_TOLERANCE_PT and abs(actual_h_pt - th_pt) <= SIZE_TOLERANCE_PT:
            return 'Missing 3-side bleed: add +0.125" outer width and +0.25" height (0" on inside spine).'
        four_side_w = (trim["width_in"] + BLEED_EDGE_IN * 2) * PT_PER_IN
        four_side_h = (trim["height_in"] + BLEED_EDGE_IN * 2) * PT_PER_IN
        if abs(actual_w_pt - four_side_w) <= SIZE_TOLERANCE_PT and abs(actual_h_pt - four_side_h) <= SIZE_TOLERANCE_PT:
            return '4-side bleed detected: KDP paperback requires 3-side bleed only (0" bleed on inside spine).'
    else:
        bleed_w = (trim["width_in"] + BLEED_EDGE_IN) * PT_PER_IN
        bleed_h = (trim["height_in"] + BLEED_EDGE_IN * 2) * PT_PER_IN
        if abs(actual_w_pt - bleed_w) <= SIZE_TOLERANCE_PT and abs(actual_h_pt - bleed_h) <= SIZE_TOLERANCE_PT:
            return "PDF matches 3-side bleed dimensions; re-run with --bleed if bleed is intended."
    return f'Expected {spec["interior"]["target_width_in"]}" x {spec["interior"]["target_height_in"]}" ({exp_w_pt:.1f} x {exp_h_pt:.1f} pt).'


def preflight_pdf(pdf_path: str | Path, trim_id: str, paper_id: str = "white", bleed: bool = False) -> Dict[str, Any]:
    """Run read-only KDP paperback page-box and page-count preflight on a local PDF."""
    pdf_info = inspect_pdf_file(pdf_path)
    page_count = pdf_info["page_count"]
    spec = compute_spec(trim_id=trim_id, page_count=max(1, page_count), paper_id=paper_id, bleed=bleed)
    exp_w_pt = spec["interior"]["target_width_pt"]
    exp_h_pt = spec["interior"]["target_height_pt"]

    errors: List[Dict[str, Any]] = []
    warnings: List[Dict[str, Any]] = []

    if pdf_info["encrypted"]:
        warnings.append({
            "code": "PDF_ENCRYPTED",
            "message": "PDF contains an /Encrypt dictionary; some compressed boxes may be unreadable.",
        })
    if page_count == 0:
        errors.append({
            "code": "NO_PAGES_FOUND",
            "message": "No readable PDF /Page objects found.",
        })
    else:
        for issue in spec["page_count_issues"]:
            if issue["severity"] == "error":
                errors.append(issue)
            else:
                warnings.append(issue)

    mismatches: List[Dict[str, Any]] = []
    box_counts = {"MediaBox": 0, "CropBox": 0, "TrimBox": 0, "BleedBox": 0}
    for pg in pdf_info["pages"]:
        for bname in box_counts:
            if pg["boxes_pt"].get(bname) is not None:
                box_counts[bname] += 1
        dw = abs(pg["width_pt"] - exp_w_pt)
        dh = abs(pg["height_pt"] - exp_h_pt)
        if dw > SIZE_TOLERANCE_PT or dh > SIZE_TOLERANCE_PT:
            mismatches.append({
                "page": pg["page"],
                "effective_box": pg["effective_box"],
                "actual_width_in": pg["width_in"],
                "actual_height_in": pg["height_in"],
                "actual_width_pt": pg["width_pt"],
                "actual_height_pt": pg["height_pt"],
                "expected_width_in": spec["interior"]["target_width_in"],
                "expected_height_in": spec["interior"]["target_height_in"],
                "hint": _diagnose_size_mismatch(pg["width_pt"], pg["height_pt"], spec),
            })

    if mismatches:
        bad_pages = [m["page"] for m in mismatches]
        errors.append({
            "code": "PAGE_SIZE_MISMATCH",
            "message": f"{len(mismatches)} of {page_count} page(s) do not match KDP target interior size.",
            "failing_pages": bad_pages,
        })

    passed = len(errors) == 0
    return {
        "file": str(pdf_path),
        "passed": passed,
        "page_count": page_count,
        "box_presence_counts": box_counts,
        "errors": errors,
        "warnings": warnings,
        "mismatched_pages": mismatches,
        "spec": spec,
        "disclaimer": "Independent open-source preflight tool (not affiliated with Amazon KDP). Always verify final files in Amazon KDP Print Previewer.",
        "repair_option": {
            "name": "TrimGuard KDP",
            "url": TRIMGUARD_URL,
            "note": "Read-only CLI does not edit PDFs. For local browser lossless Form XObject interior auto-fix (free full-book scan + free 5-page fixed PDF export), see TrimGuard KDP.",
        },
    }


def _print_spec_text(spec: Dict[str, Any]) -> None:
    iv = spec["interior"]
    cv = spec["cover"]
    print(f'KDP Paperback Spec — {spec["trim"]["label"]} | {spec["page_count"]} pages | {spec["paper"]["label"]}')
    print(f'  Bleed mode      : {iv["bleed_rule"]}')
    print(f'  Interior PDF    : {iv["target_width_in"]}" x {iv["target_height_in"]}" ({iv["target_width_mm"]} x {iv["target_height_mm"]} mm | {iv["target_width_pt"]} x {iv["target_height_pt"]} pt)')
    print(f'  Inside gutter   : {iv["inside_gutter_in"]}" ({iv["inside_gutter_mm"]} mm | {iv["inside_gutter_pt"]} pt) [mirrored odd/even]')
    print(f'  Outer/Top/Bot   : {iv["outer_safe_margin_in"]}" ({iv["outer_safe_margin_mm"]} mm | {iv["outer_safe_margin_pt"]} pt) minimum safe margin')
    if spec["page_limits"]:
        lim = spec["page_limits"]
        print(f'  Allowed pages   : {lim["min_pages"]}–{lim["max_pages"]} pages for this trim + paper')
    else:
        print("  Allowed pages   : UNAVAILABLE combination on Amazon KDP")
    print(f'  Cover full wrap : {cv["full_wrap_width_in"]}" x {cv["full_wrap_height_in"]}" ({cv["full_wrap_width_mm"]} x {cv["full_wrap_height_mm"]} mm | {cv["px_300dpi"]["width"]}x{cv["px_300dpi"]["height"]} px @ 300 DPI)')
    spine_note = (
        f'text allowed (max width {cv["spine_text_max_width_in"]}")'
        if cv["allow_spine_text"]
        else f'no spine text (< {cv["spine_text_min_pages"]} pages)'
    )
    print(f'  Cover spine     : {cv["spine_width_in"]}" ({cv["spine_width_mm"]} mm) — {spine_note}')
    bc = cv["isbn_barcode_zone_in"]
    print(f'  ISBN barcode box: {bc["width"]}" x {bc["height"]}" at back-cover lower-right (x={bc["x"]}", y={bc["y"]}", 0.25" offset)')
    for iss in spec["page_count_issues"]:
        print(f'  [{iss["severity"].upper()}] {iss["code"]}: {iss["message"]}')
    print(f'\nNeed browser lossless interior repair or a free 300 DPI cover spine PNG guide? {TRIMGUARD_URL}')
    print("Independent open-source tool, not affiliated with Amazon KDP. Always check final files in KDP Print Previewer.")


def _print_check_text(report: Dict[str, Any]) -> None:
    iv = report["spec"]["interior"]
    status = "PASS" if report["passed"] else "FAIL"
    print(f'[{status}] KDP Paperback Read-Only Preflight: {report["file"]}')
    print(f'  Trim / Paper : {report["spec"]["trim"]["id"]} | {report["spec"]["paper"]["id"]} | {"3-side bleed" if report["spec"]["bleed"] else "no bleed"}')
    print(f'  Pages found  : {report["page_count"]} | Expected box: {iv["target_width_in"]}" x {iv["target_height_in"]}" ({iv["target_width_pt"]} x {iv["target_height_pt"]} pt)')
    print(f'  Mirrored spec: inside gutter >= {iv["inside_gutter_in"]}" | outer/top/bottom >= {iv["outer_safe_margin_in"]}"')
    bc = report["box_presence_counts"]
    print(f'  PDF boxes    : MediaBox={bc["MediaBox"]} CropBox={bc["CropBox"]} TrimBox={bc["TrimBox"]} BleedBox={bc["BleedBox"]}')
    for w in report["warnings"]:
        print(f'  [WARN]  {w["code"]}: {w["message"]}')
    for e in report["errors"]:
        print(f'  [ERROR] {e["code"]}: {e["message"]}')
    if report["mismatched_pages"]:
        print("  Failing pages:")
        for m in report["mismatched_pages"][:20]:
            print(f'    - Page {m["page"]}: {m["actual_width_in"]}" x {m["actual_height_in"]}" ({m["effective_box"]}) — {m["hint"]}')
        if len(report["mismatched_pages"]) > 20:
            print(f'    ... and {len(report["mismatched_pages"]) - 20} more page(s). Re-run with --json for full list.')
        print(f'\nWant to fix these pages without re-exporting from Canva/Word/InDesign? {TRIMGUARD_URL}')
        print("  Local browser lossless Form XObject interior auto-fix (zero uploads; free full-book scan + free 5-page fixed PDF export).")
    print("\nIndependent open-source tool, not affiliated with Amazon KDP. Always verify final files in KDP Print Previewer.")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="kdp-preflight",
        description="Zero-dependency Amazon KDP paperback spec calculator and read-only PDF page-box preflight CLI.",
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list-trims", help="List all 16 official US KDP paperback trim sizes and paper page limits.")
    p_list.add_argument("--json", action="store_true", help="Output JSON.")

    p_spec = sub.add_parser("spec", help="Calculate KDP paperback interior, gutter, bleed, and cover spine specs.")
    p_spec.add_argument("--trim", default="6x9", help="Trim ID (e.g. 6x9, 8.5x8.5, 8.27x11.69).")
    p_spec.add_argument("--pages", type=int, default=120, help="Total interior page count.")
    p_spec.add_argument("--paper", default="white", choices=["white", "cream", "standard_color", "premium_color"])
    p_spec.add_argument("--bleed", action="store_true", help="Enable KDP 3-side interior bleed (+0.125 in width, +0.25 in height).")
    p_spec.add_argument("--format", default="text", choices=["text", "json", "typst", "latex"])

    p_chk = sub.add_parser("check", help="Inspect a local PDF (read-only) for KDP page count and page box mismatches.")
    p_chk.add_argument("pdf", help="Path to local interior PDF file.")
    p_chk.add_argument("--trim", required=True, help="Target KDP paperback trim ID (e.g. 6x9, 8.5x8.5).")
    p_chk.add_argument("--paper", default="white", choices=["white", "cream", "standard_color", "premium_color"])
    p_chk.add_argument("--bleed", action="store_true", help="Expect KDP 3-side interior bleed.")
    p_chk.add_argument("--json", action="store_true", help="Output machine-readable JSON.")
    return p


def main(argv: List[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.cmd == "list-trims":
            rows = []
            for t in KDP_TRIM_SIZES:
                rows.append({
                    **t,
                    "limits": {
                        pid: get_page_limits(t["id"], pid)
                        for pid in ("white", "cream", "standard_color", "premium_color")
                    },
                })
            if args.json:
                print(json.dumps(rows, indent=2))
            else:
                print(f"{'Trim ID':<12} {'White':<10} {'Cream':<10} {'StdColor':<10} {'PremColor':<10} Label")
                for r in rows:
                    def _fmt(lim: Dict[str, int] | None) -> str:
                        return "N/A" if lim is None else f'{lim["min_pages"]}-{lim["max_pages"]}'
                    lm = r["limits"]
                    print(f'{r["id"]:<12} {_fmt(lm["white"]):<10} {_fmt(lm["cream"]):<10} {_fmt(lm["standard_color"]):<10} {_fmt(lm["premium_color"]):<10} {r["label"]}')
            return 0

        if args.cmd == "spec":
            spec = compute_spec(trim_id=args.trim, page_count=args.pages, paper_id=args.paper, bleed=args.bleed)
            if args.format == "json":
                print(json.dumps(spec, indent=2))
            elif args.format == "typst":
                print(format_typst_snippet(spec), end="")
            elif args.format == "latex":
                print(format_latex_snippet(spec), end="")
            else:
                _print_spec_text(spec)
            has_err = any(i["severity"] == "error" for i in spec["page_count_issues"])
            return 1 if has_err else 0

        if args.cmd == "check":
            report = preflight_pdf(args.pdf, trim_id=args.trim, paper_id=args.paper, bleed=args.bleed)
            if args.json:
                print(json.dumps(report, indent=2))
            else:
                _print_check_text(report)
            return 0 if report["passed"] else 1
    except (ValueError, FileNotFoundError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
