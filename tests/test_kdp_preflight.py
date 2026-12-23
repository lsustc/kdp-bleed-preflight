"""Unit and CLI integration tests for kdp-bleed-preflight (stdlib unittest only)."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path
from typing import List, Optional, Tuple

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from kdp_preflight import preflight_pdf
from kdp_rules import KDP_TRIM_SIZES, compute_spec, get_inside_gutter_in, validate_page_count
from pdf_boxes import inspect_pdf_bytes


def build_minimal_pdf(
    page_boxes: List[Tuple[float, float]],
    *,
    inherit_box: Optional[Tuple[float, float]] = None,
    rotate_pages: Optional[dict[int, int]] = None,
    include_trim_bleed: bool = False,
) -> bytes:
    """Build a valid minimal PDF in memory for read-only preflight tests."""
    rotate_pages = rotate_pages or {}
    objs: List[bytes] = []
    # 1: Catalog, 2: Pages, 3..N+2: Page objects
    kids = " ".join(f"{3 + i} 0 R" for i in range(len(page_boxes)))
    objs.append(b"<< /Type /Catalog /Pages 2 0 R >>")
    parent_box = f" /MediaBox [0 0 {inherit_box[0]} {inherit_box[1]}]" if inherit_box else ""
    objs.append(f"<< /Type /Pages /Kids [{kids}] /Count {len(page_boxes)}{parent_box} >>".encode("ascii"))

    for idx, (w, h) in enumerate(page_boxes):
        parts = ["/Type /Page", "/Parent 2 0 R"]
        if inherit_box is None or (w, h) != inherit_box:
            parts.append(f"/MediaBox [0 0 {w} {h}]")
        if include_trim_bleed:
            parts.append(f"/BleedBox [0 0 {w} {h}]")
            parts.append(f"/TrimBox [0 9 {w - 9} {h - 9}]")
        if (idx + 1) in rotate_pages:
            parts.append(f"/Rotate {rotate_pages[idx + 1]}")
        objs.append(("<< " + " ".join(parts) + " >>").encode("ascii"))

    buf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for i, body in enumerate(objs, start=1):
        offsets.append(len(buf))
        buf.extend(f"{i} 0 obj\n".encode("ascii"))
        buf.extend(body)
        buf.extend(b"\nendobj\n")
    xref_pos = len(buf)
    buf.extend(f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode("ascii"))
    for off in offsets[1:]:
        buf.extend(f"{off:010d} 00000 n \n".encode("ascii"))
    buf.extend(
        f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii")
    )
    return bytes(buf)


def build_objstm_pdf(w: float, h: float) -> bytes:
    """Build a PDF 1.5 file whose /Page dictionary lives inside a FlateDecode /ObjStm."""
    inner_page = f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {w} {h}] >>".encode("ascii")
    header = b"3 0 "
    raw_stm = header + inner_page
    comp = zlib.compress(raw_stm)
    buf = bytearray(b"%PDF-1.5\n")
    buf.extend(b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n")
    buf.extend(b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n")
    buf.extend(
        f"4 0 obj\n<< /Type /ObjStm /N 1 /First {len(header)} /Filter /FlateDecode /Length {len(comp)} >>\nstream\n".encode("ascii")
    )
    buf.extend(comp)
    buf.extend(b"\nendstream\nendobj\n")
    buf.extend(b"trailer\n<< /Root 1 0 R >>\n%%EOF\n")
    return bytes(buf)


class TestKdpRules(unittest.TestCase):
    def test_all_16_trims_and_gutter_tiers(self) -> None:
        self.assertEqual(len(KDP_TRIM_SIZES), 16)
        for pages, expected in [
            (24, 0.375), (150, 0.375),
            (151, 0.5), (300, 0.5),
            (301, 0.625), (500, 0.625),
            (501, 0.75), (700, 0.75),
            (701, 0.875), (828, 0.875),
        ]:
            self.assertEqual(get_inside_gutter_in(pages), expected)

    def test_3side_bleed_and_cover_math(self) -> None:
        spec = compute_spec(trim_id="6x9", page_count=120, paper_id="white", bleed=True)
        self.assertEqual(spec["interior"]["target_width_in"], 6.125)
        self.assertEqual(spec["interior"]["target_height_in"], 9.25)
        self.assertEqual(spec["interior"]["outer_safe_margin_in"], 0.375)
        self.assertEqual(spec["cover"]["spine_width_in"], 0.2702)
        self.assertEqual(spec["cover"]["full_wrap_width_in"], 12.5202)
        self.assertEqual(spec["cover"]["full_wrap_height_in"], 9.25)
        self.assertEqual(spec["cover"]["px_300dpi"], {"width": 3756, "height": 2775})
        self.assertTrue(spec["cover"]["allow_spine_text"])
        self.assertEqual(spec["cover"]["isbn_barcode_zone_in"]["width"], 2.0)
        self.assertEqual(spec["cover"]["isbn_barcode_zone_in"]["height"], 1.2)

    def test_spine_text_79_page_threshold(self) -> None:
        self.assertFalse(compute_spec("6x9", 78, "white")["cover"]["allow_spine_text"])
        self.assertTrue(compute_spec("6x9", 79, "white")["cover"]["allow_spine_text"])

    def test_oversize_and_a4_trim_page_caps(self) -> None:
        # A4 + Standard Color is unavailable on Amazon KDP
        issues = validate_page_count(100, "8.27x11.69", "standard_color")
        self.assertEqual(issues[0]["code"], "PAPER_UNAVAILABLE_FOR_TRIM")
        # 8.5x8.5 white caps at 590 pages
        self.assertEqual(validate_page_count(590, "8.5x8.5", "white"), [])
        self.assertEqual(validate_page_count(591, "8.5x8.5", "white")[0]["code"], "PAGE_COUNT_ABOVE_MAX")
        # 8.25x6 cream caps at 750 pages
        self.assertEqual(validate_page_count(750, "8.25x6", "cream"), [])
        self.assertEqual(validate_page_count(751, "8.25x6", "cream")[0]["code"], "PAGE_COUNT_ABOVE_MAX")
        # 8.27x11.69 premium color caps at 590 pages
        self.assertEqual(validate_page_count(591, "8.27x11.69", "premium_color")[0]["code"], "PAGE_COUNT_ABOVE_MAX")


class TestPdfPreflightAndCli(unittest.TestCase):
    def test_valid_bleed_pdf_passes(self) -> None:
        pdf_bytes = build_minimal_pdf([(621.0, 630.0)] * 24, include_trim_bleed=True)
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "ok_85x85_bleed.pdf"
            p.write_bytes(pdf_bytes)
            rep = preflight_pdf(p, trim_id="8.5x8.5", paper_id="white", bleed=True)
            self.assertTrue(rep["passed"])
            self.assertEqual(rep["page_count"], 24)
            self.assertEqual(rep["box_presence_counts"]["BleedBox"], 24)
            self.assertEqual(rep["mismatched_pages"], [])

    def test_out_of_spec_pdf_catches_exact_pages_and_nonzero_cli(self) -> None:
        boxes = [(621.0, 630.0)] * 24
        boxes[11] = (612.0, 612.0)  # Page 12 missing 3-side bleed
        boxes[18] = (630.0, 630.0)  # Page 19 wrong 4-side bleed
        pdf_bytes = build_minimal_pdf(boxes)
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "bad_85x85.pdf"
            p.write_bytes(pdf_bytes)
            proc = subprocess.run(
                [sys.executable, str(ROOT / "kdp_preflight.py"), "check", str(p), "--trim", "8.5x8.5", "--bleed", "--json"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 1)
            data = json.loads(proc.stdout)
            self.assertFalse(data["passed"])
            bad_pages = [m["page"] for m in data["mismatched_pages"]]
            self.assertEqual(bad_pages, [12, 19])
            self.assertIn("Missing 3-side bleed", data["mismatched_pages"][0]["hint"])
            self.assertIn("4-side bleed", data["mismatched_pages"][1]["hint"])
            self.assertEqual(data["repair_option"]["url"], "https://trimguard.deepfundai.com/?sample=bleed&utm_source=github")

    def test_inherited_mediabox_rotate_and_objstm(self) -> None:
        # 6x9 no-bleed = 432x648 pt; page 2 has Rotate 90 so effective dims swap to 648x432
        pdf_bytes = build_minimal_pdf([(432.0, 648.0)] * 24, inherit_box=(432.0, 648.0), rotate_pages={2: 90})
        info = inspect_pdf_bytes(pdf_bytes)
        self.assertEqual(info["page_count"], 24)
        self.assertEqual((info["pages"][0]["width_pt"], info["pages"][0]["height_pt"]), (432.0, 648.0))
        self.assertEqual((info["pages"][1]["width_pt"], info["pages"][1]["height_pt"]), (648.0, 432.0))

        stm_info = inspect_pdf_bytes(build_objstm_pdf(441.0, 666.0))
        self.assertEqual(stm_info["page_count"], 1)
        self.assertEqual((stm_info["pages"][0]["width_in"], stm_info["pages"][0]["height_in"]), (6.125, 9.25))

    def test_cli_spec_snippets_and_list_trims(self) -> None:
        p1 = subprocess.run(
            [sys.executable, str(ROOT / "kdp_preflight.py"), "spec", "--trim", "6x9", "--pages", "200", "--bleed", "--format", "typst"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(p1.returncode, 0)
        self.assertIn("width: 6.125in", p1.stdout)
        self.assertIn("inside: 0.5in", p1.stdout)

        p2 = subprocess.run(
            [sys.executable, str(ROOT / "kdp_preflight.py"), "spec", "--trim", "8.27x11.69", "--pages", "100", "--paper", "standard_color"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(p2.returncode, 1)

        p3 = subprocess.run(
            [sys.executable, str(ROOT / "kdp_preflight.py"), "spec", "--trim", "6x9", "--pages", "241", "--paper", "cream", "--format", "latex"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(p3.returncode, 0)
        self.assertIn("paperwidth=6.0in", p3.stdout)
        self.assertIn("inner=0.5in", p3.stdout)

        p4 = subprocess.run(
            [sys.executable, str(ROOT / "kdp_preflight.py"), "list-trims", "--json"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(p4.returncode, 0)
        trims = json.loads(p4.stdout)
        self.assertEqual(len(trims), 16)
        a4 = [t for t in trims if t["id"] == "8.27x11.69"][0]
        self.assertIsNone(a4["limits"]["standard_color"])

    def test_odd_page_warning_and_below_min_error(self) -> None:
        self.assertEqual(validate_page_count(23, "6x9", "white")[0]["code"], "PAGE_COUNT_BELOW_MIN")
        odd = validate_page_count(25, "6x9", "white")
        self.assertEqual(len(odd), 1)
        self.assertEqual(odd[0]["severity"], "warning")
        self.assertEqual(odd[0]["code"], "PAGE_COUNT_ODD")
        self.assertEqual(validate_page_count(71, "6x9", "standard_color")[0]["code"], "PAGE_COUNT_PAPER_MIN")


if __name__ == "__main__":
    unittest.main()
