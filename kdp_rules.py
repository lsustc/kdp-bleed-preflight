"""Official Amazon KDP US Paperback trim, 3-side bleed, mirrored gutter, and cover spine rules.

Read-only specification engine using Python standard library only (1 in = 72 pt, 1 in = 25.4 mm).
Independent open-source tool, not affiliated with Amazon KDP.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

PT_PER_IN = 72.0
MM_PER_IN = 25.4
SIZE_TOLERANCE_PT = 0.5
BLEED_EDGE_IN = 0.125
NO_BLEED_OUTER_MARGIN_IN = 0.25
BLEED_LEM_OUTER_IN = 0.375
KDP_MIN_PAGES = 24
KDP_MAX_PAGES = 828

COVER_BARCODE_W_IN = 2.0
COVER_BARCODE_H_IN = 1.2
COVER_BARCODE_OFFSET_IN = 0.25
COVER_SPINE_TEXT_MIN_PAGES = 79
COVER_SPINE_SAFE_IN = 0.0625
COVER_OUTER_SAFE_IN = 0.25

KDP_TRIM_SIZES: List[Dict[str, Any]] = [
    {"id": "5x8", "label": '5" x 8" (Digest Novel)', "width_in": 5.0, "height_in": 8.0},
    {"id": "5.06x7.81", "label": '5.06" x 7.81" (Compact Fiction)', "width_in": 5.06, "height_in": 7.81},
    {"id": "5.25x8", "label": '5.25" x 8" (Trade Fiction)', "width_in": 5.25, "height_in": 8.0},
    {"id": "5.5x8.5", "label": '5.5" x 8.5" (US Digest)', "width_in": 5.5, "height_in": 8.5},
    {"id": "6x9", "label": '6" x 9" (US Trade)', "width_in": 6.0, "height_in": 9.0},
    {"id": "6.14x9.21", "label": '6.14" x 9.21" (Royal)', "width_in": 6.14, "height_in": 9.21},
    {"id": "6.69x9.61", "label": '6.69" x 9.61" (Pinched Crown)', "width_in": 6.69, "height_in": 9.61},
    {"id": "7x10", "label": '7" x 10" (Workbook / Non-Fiction)', "width_in": 7.0, "height_in": 10.0},
    {"id": "7.44x9.69", "label": '7.44" x 9.69" (Crown Quarto)', "width_in": 7.44, "height_in": 9.69},
    {"id": "7.5x9.25", "label": '7.5" x 9.25" (Manual / Guide)', "width_in": 7.5, "height_in": 9.25},
    {"id": "8x10", "label": '8" x 10" (Illustrated)', "width_in": 8.0, "height_in": 10.0},
    {"id": "8.25x6", "label": '8.25" x 6" (Landscape Picture)', "width_in": 8.25, "height_in": 6.0},
    {"id": "8.25x8.25", "label": '8.25" x 8.25" (Small Square)', "width_in": 8.25, "height_in": 8.25},
    {"id": "8.27x11.69", "label": '8.27" x 11.69" (A4 Workbook)', "width_in": 8.27, "height_in": 11.69},
    {"id": "8.5x8.5", "label": '8.5" x 8.5" (Square Picture Book)', "width_in": 8.5, "height_in": 8.5},
    {"id": "8.5x11", "label": '8.5" x 11" (US Letter / Coloring)', "width_in": 8.5, "height_in": 11.0},
]

KDP_GUTTER_TIERS: List[Dict[str, Any]] = [
    {"min_pages": 24, "max_pages": 150, "gutter_in": 0.375},
    {"min_pages": 151, "max_pages": 300, "gutter_in": 0.5},
    {"min_pages": 301, "max_pages": 500, "gutter_in": 0.625},
    {"min_pages": 501, "max_pages": 700, "gutter_in": 0.75},
    {"min_pages": 701, "max_pages": 828, "gutter_in": 0.875},
]

KDP_PAPER_TYPES: List[Dict[str, Any]] = [
    {"id": "white", "label": "White Paper (Black & White)", "caliper_in": 0.002252, "min_pages": 24, "max_pages": 828},
    {"id": "cream", "label": "Cream Paper (Black & White)", "caliper_in": 0.0025, "min_pages": 24, "max_pages": 776},
    {"id": "standard_color", "label": "Standard Color (White)", "caliper_in": 0.002252, "min_pages": 72, "max_pages": 600},
    {"id": "premium_color", "label": "Premium Color (White)", "caliper_in": 0.002347, "min_pages": 24, "max_pages": 828},
]

# Amazon KDP GVBQ3CMEQW3W2VL6 trim-specific page limits for the 5 oversize & A4 paperback trims.
KDP_TRIM_PAGE_LIMITS: Dict[str, Dict[str, Optional[Dict[str, int]]]] = {
    "8.25x6": {
        "white": {"min_pages": 24, "max_pages": 800},
        "cream": {"min_pages": 24, "max_pages": 750},
        "standard_color": {"min_pages": 72, "max_pages": 600},
        "premium_color": {"min_pages": 24, "max_pages": 800},
    },
    "8.25x8.25": {
        "white": {"min_pages": 24, "max_pages": 800},
        "cream": {"min_pages": 24, "max_pages": 750},
        "standard_color": {"min_pages": 72, "max_pages": 600},
        "premium_color": {"min_pages": 24, "max_pages": 800},
    },
    "8.5x8.5": {
        "white": {"min_pages": 24, "max_pages": 590},
        "cream": {"min_pages": 24, "max_pages": 550},
        "standard_color": {"min_pages": 72, "max_pages": 600},
        "premium_color": {"min_pages": 24, "max_pages": 590},
    },
    "8.5x11": {
        "white": {"min_pages": 24, "max_pages": 590},
        "cream": {"min_pages": 24, "max_pages": 550},
        "standard_color": {"min_pages": 72, "max_pages": 600},
        "premium_color": {"min_pages": 24, "max_pages": 590},
    },
    "8.27x11.69": {
        "white": {"min_pages": 24, "max_pages": 780},
        "cream": {"min_pages": 24, "max_pages": 730},
        "standard_color": None,
        "premium_color": {"min_pages": 24, "max_pages": 590},
    },
}

_TRIM_BY_ID = {t["id"]: t for t in KDP_TRIM_SIZES}
_PAPER_BY_ID = {p["id"]: p for p in KDP_PAPER_TYPES}


def get_trim(trim_id: str) -> Dict[str, Any]:
    key = trim_id.strip().lower().replace(" ", "")
    if key not in _TRIM_BY_ID:
        valid = ", ".join(_TRIM_BY_ID.keys())
        raise ValueError(f"Unknown KDP paperback trim '{trim_id}'. Valid trims: {valid}")
    return _TRIM_BY_ID[key]


def get_paper(paper_id: str) -> Dict[str, Any]:
    key = paper_id.strip().lower().replace("-", "_")
    if key not in _PAPER_BY_ID:
        valid = ", ".join(_PAPER_BY_ID.keys())
        raise ValueError(f"Unknown KDP paper type '{paper_id}'. Valid papers: {valid}")
    return _PAPER_BY_ID[key]


def get_inside_gutter_in(page_count: int) -> float:
    n = max(1, int(page_count))
    if n <= 150:
        return 0.375
    if n <= 300:
        return 0.5
    if n <= 500:
        return 0.625
    if n <= 700:
        return 0.75
    return 0.875


def get_page_limits(trim_id: str, paper_id: str) -> Optional[Dict[str, int]]:
    trim = get_trim(trim_id)
    paper = get_paper(paper_id)
    override = KDP_TRIM_PAGE_LIMITS.get(trim["id"])
    if override is not None and paper["id"] in override:
        return override[paper["id"]]
    return {"min_pages": paper["min_pages"], "max_pages": paper["max_pages"]}


def validate_page_count(page_count: int, trim_id: str = "6x9", paper_id: str = "white") -> List[Dict[str, str]]:
    trim = get_trim(trim_id)
    paper = get_paper(paper_id)
    limits = get_page_limits(trim["id"], paper["id"])
    dim = f'{trim["width_in"]}" x {trim["height_in"]}"'
    if limits is None:
        return [{
            "code": "PAPER_UNAVAILABLE_FOR_TRIM",
            "severity": "error",
            "message": f'{paper["label"]} is unavailable for {dim} ({trim["id"]}) on Amazon KDP. Use white, cream, or premium_color.',
        }]
    issues: List[Dict[str, str]] = []
    if page_count < KDP_MIN_PAGES:
        issues.append({
            "code": "PAGE_COUNT_BELOW_MIN",
            "severity": "error",
            "message": f"Manuscript has {page_count} pages; KDP paperback minimum is {KDP_MIN_PAGES} pages.",
        })
    elif page_count < limits["min_pages"]:
        issues.append({
            "code": "PAGE_COUNT_PAPER_MIN",
            "severity": "error",
            "message": f'{paper["label"]} on {dim} requires at least {limits["min_pages"]} pages (got {page_count}).',
        })
    if page_count > limits["max_pages"]:
        issues.append({
            "code": "PAGE_COUNT_ABOVE_MAX",
            "severity": "error",
            "message": f'{paper["label"]} on {dim} supports at most {limits["max_pages"]} pages (got {page_count}).',
        })
    if page_count >= KDP_MIN_PAGES and page_count % 2 == 1:
        issues.append({
            "code": "PAGE_COUNT_ODD",
            "severity": "warning",
            "message": f"Odd page count ({page_count}): KDP appends 1 blank page at the end to reach {page_count + 1} pages.",
        })
    return issues


def compute_spec(
    trim_id: str = "6x9",
    page_count: int = 120,
    paper_id: str = "white",
    bleed: bool = False,
) -> Dict[str, Any]:
    """Compute complete read-only KDP US Paperback interior and cover specifications."""
    trim = get_trim(trim_id)
    paper = get_paper(paper_id)
    pages = int(page_count)
    limits = get_page_limits(trim["id"], paper["id"])
    issues = validate_page_count(pages, trim["id"], paper["id"])

    inside_gutter_in = get_inside_gutter_in(pages)
    outer_safe_in = BLEED_LEM_OUTER_IN if bleed else NO_BLEED_OUTER_MARGIN_IN
    target_w_in = round(trim["width_in"] + (BLEED_EDGE_IN if bleed else 0.0), 4)
    target_h_in = round(trim["height_in"] + (BLEED_EDGE_IN * 2 if bleed else 0.0), 4)
    target_w_pt = round(target_w_in * PT_PER_IN, 4)
    target_h_pt = round(target_h_in * PT_PER_IN, 4)

    spine_pages = max(KDP_MIN_PAGES, pages)
    spine_w_in = round(spine_pages * paper["caliper_in"], 4)
    full_cover_w_in = round(BLEED_EDGE_IN + trim["width_in"] + spine_w_in + trim["width_in"] + BLEED_EDGE_IN, 4)
    full_cover_h_in = round(BLEED_EDGE_IN + trim["height_in"] + BLEED_EDGE_IN, 4)
    allow_spine_text = spine_pages >= COVER_SPINE_TEXT_MIN_PAGES
    spine_text_max_in = round(max(0.0, spine_w_in - COVER_SPINE_SAFE_IN * 2), 4) if allow_spine_text else 0.0

    spine_x_in = round(BLEED_EDGE_IN + trim["width_in"], 4)
    barcode_x_in = round(spine_x_in - COVER_BARCODE_OFFSET_IN - COVER_BARCODE_W_IN, 4)
    barcode_y_in = round(BLEED_EDGE_IN + trim["height_in"] - COVER_BARCODE_OFFSET_IN - COVER_BARCODE_H_IN, 4)

    return {
        "trim": trim,
        "paper": paper,
        "page_count": pages,
        "bleed": bool(bleed),
        "page_limits": limits,
        "paper_available": limits is not None,
        "page_count_issues": issues,
        "interior": {
            "bleed_rule": "3-side (+0.125 in outer width, +0.25 in height, 0 in inside spine)" if bleed else "no bleed",
            "target_width_in": target_w_in,
            "target_height_in": target_h_in,
            "target_width_mm": round(target_w_in * MM_PER_IN, 2),
            "target_height_mm": round(target_h_in * MM_PER_IN, 2),
            "target_width_pt": target_w_pt,
            "target_height_pt": target_h_pt,
            "inside_gutter_in": inside_gutter_in,
            "inside_gutter_mm": round(inside_gutter_in * MM_PER_IN, 2),
            "inside_gutter_pt": round(inside_gutter_in * PT_PER_IN, 2),
            "outer_safe_margin_in": outer_safe_in,
            "outer_safe_margin_mm": round(outer_safe_in * MM_PER_IN, 2),
            "outer_safe_margin_pt": round(outer_safe_in * PT_PER_IN, 2),
            "top_bottom_safe_margin_in": outer_safe_in,
            "odd_recto_margins_in": {"left_spine": inside_gutter_in, "right_outer": outer_safe_in, "top": outer_safe_in, "bottom": outer_safe_in},
            "even_verso_margins_in": {"left_outer": outer_safe_in, "right_spine": inside_gutter_in, "top": outer_safe_in, "bottom": outer_safe_in},
        },
        "cover": {
            "bleed_all_4_outer_edges_in": BLEED_EDGE_IN,
            "spine_width_in": spine_w_in,
            "spine_width_mm": round(spine_w_in * MM_PER_IN, 2),
            "full_wrap_width_in": full_cover_w_in,
            "full_wrap_height_in": full_cover_h_in,
            "full_wrap_width_mm": round(full_cover_w_in * MM_PER_IN, 2),
            "full_wrap_height_mm": round(full_cover_h_in * MM_PER_IN, 2),
            "px_300dpi": {"width": round(full_cover_w_in * 300), "height": round(full_cover_h_in * 300)},
            "allow_spine_text": allow_spine_text,
            "spine_text_min_pages": COVER_SPINE_TEXT_MIN_PAGES,
            "spine_safe_margin_each_side_in": COVER_SPINE_SAFE_IN,
            "spine_text_max_width_in": spine_text_max_in,
            "isbn_barcode_zone_in": {
                "x": barcode_x_in,
                "y": barcode_y_in,
                "width": COVER_BARCODE_W_IN,
                "height": COVER_BARCODE_H_IN,
                "offset_from_spine_and_bottom_trim_in": COVER_BARCODE_OFFSET_IN,
            },
        },
    }


def format_typst_snippet(spec: Dict[str, Any]) -> str:
    iv = spec["interior"]
    return (
        f'// Amazon KDP Paperback {spec["trim"]["id"]} ({spec["page_count"]}p, {spec["paper"]["id"]}, '
        f'{"3-side bleed" if spec["bleed"] else "no bleed"})\n'
        f'#set page(\n'
        f'  width: {iv["target_width_in"]}in,\n'
        f'  height: {iv["target_height_in"]}in,\n'
        f'  margin: (inside: {iv["inside_gutter_in"]}in, outside: {iv["outer_safe_margin_in"]}in, '
        f'top: {iv["outer_safe_margin_in"]}in, bottom: {iv["outer_safe_margin_in"]}in),\n'
        f')\n'
    )


def format_latex_snippet(spec: Dict[str, Any]) -> str:
    iv = spec["interior"]
    return (
        f'% Amazon KDP Paperback {spec["trim"]["id"]} ({spec["page_count"]}p, {spec["paper"]["id"]}, '
        f'{"3-side bleed" if spec["bleed"] else "no bleed"})\n'
        f'\\usepackage[\n'
        f'  paperwidth={iv["target_width_in"]}in,\n'
        f'  paperheight={iv["target_height_in"]}in,\n'
        f'  inner={iv["inside_gutter_in"]}in,\n'
        f'  outer={iv["outer_safe_margin_in"]}in,\n'
        f'  top={iv["outer_safe_margin_in"]}in,\n'
        f'  bottom={iv["outer_safe_margin_in"]}in,\n'
        f'  twoside\n'
        f']{{geometry}}\n'
    )
