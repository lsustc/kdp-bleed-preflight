"""Zero-dependency pure-Python read-only PDF page-box reader.

Extracts MediaBox, CropBox, TrimBox, BleedBox, Rotate, and UserUnit for every page
in document reading order, supporting inherited /Pages attributes and FlateDecode /ObjStm
compressed object streams using Python standard library only.
"""

from __future__ import annotations

import re
import zlib
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

_OBJ_RE = re.compile(rb"(?:^|[\r\n])\s*(\d+)\s+(\d+)\s+obj\b(.*?)\bendobj\b", re.DOTALL)
_ROOT_RE = re.compile(rb"/Root\s+(\d+)\s+\d+\s+R\b")
_REF_RE = re.compile(rb"(\d+)\s+\d+\s+R\b")
_NUM_RE = rb"[+-]?(?:\d+(?:\.\d*)?|\.\d+)"
_BOX_NAMES = ("MediaBox", "CropBox", "TrimBox", "BleedBox")


def _extract_dict_body(raw: bytes) -> bytes:
    """Return dictionary header bytes before 'stream' if object is a stream."""
    idx = raw.find(b"stream")
    return raw[:idx] if idx != -1 else raw


def _parse_int_field(body: bytes, name: bytes) -> Optional[int]:
    m = re.search(rb"/" + name + rb"\s+([+-]?\d+)\b", body)
    return int(m.group(1)) if m else None


def _parse_float_field(body: bytes, name: bytes) -> Optional[float]:
    m = re.search(rb"/" + name + rb"\s+(" + _NUM_RE + rb")\b", body)
    return float(m.group(1)) if m else None


def _parse_box_value(body: bytes, box_name: str, objects: Dict[int, bytes]) -> Optional[Tuple[float, float, float, float]]:
    key = box_name.encode("ascii")
    m_arr = re.search(
        rb"/" + key + rb"\s*\[\s*(" + _NUM_RE + rb")\s+(" + _NUM_RE + rb")\s+(" + _NUM_RE + rb")\s+(" + _NUM_RE + rb")\s*\]",
        body,
    )
    if m_arr:
        return tuple(float(m_arr.group(i)) for i in range(1, 5))  # type: ignore[return-value]
    m_ref = re.search(rb"/" + key + rb"\s+(\d+)\s+\d+\s+R\b", body)
    if m_ref:
        ref_raw = objects.get(int(m_ref.group(1)), b"")
        m_inner = re.search(
            rb"\[\s*(" + _NUM_RE + rb")\s+(" + _NUM_RE + rb")\s+(" + _NUM_RE + rb")\s+(" + _NUM_RE + rb")\s*\]",
            ref_raw,
        )
        if m_inner:
            return tuple(float(m_inner.group(i)) for i in range(1, 5))  # type: ignore[return-value]
    return None


def _unpack_objstm(raw: bytes, objects: Dict[int, bytes]) -> None:
    """Decompress FlateDecode /ObjStm streams and populate inner objects."""
    header = _extract_dict_body(raw)
    if not re.search(rb"/Type\s*/ObjStm\b", header):
        return
    n = _parse_int_field(header, b"N")
    first = _parse_int_field(header, b"First")
    if n is None or first is None or n <= 0:
        return
    m_stream = re.search(rb"stream\r?\n(.*?)\r?\n?endstream", raw, re.DOTALL)
    if not m_stream:
        return
    stream_bytes = m_stream.group(1)
    if re.search(rb"/FlateDecode\b", header):
        try:
            data = zlib.decompress(stream_bytes)
        except zlib.error:
            return
    elif re.search(rb"/Filter\b", header):
        return
    else:
        data = stream_bytes

    tokens = data[:first].split()
    if len(tokens) < n * 2:
        return
    entries: List[Tuple[int, int]] = []
    for i in range(n):
        try:
            entries.append((int(tokens[2 * i]), int(tokens[2 * i + 1])))
        except ValueError:
            return
    for idx, (obj_num, rel_off) in enumerate(entries):
        start = first + rel_off
        end = first + entries[idx + 1][1] if idx + 1 < len(entries) else len(data)
        if 0 <= start <= end <= len(data):
            objects[obj_num] = data[start:end].strip()


def _parse_kids(body: bytes, objects: Dict[int, bytes]) -> List[int]:
    m_inline = re.search(rb"/Kids\s*\[(.*?)\]", body, re.DOTALL)
    if m_inline:
        return [int(x) for x in _REF_RE.findall(m_inline.group(1))]
    m_ref = re.search(rb"/Kids\s+(\d+)\s+\d+\s+R\b", body)
    if m_ref:
        arr_raw = objects.get(int(m_ref.group(1)), b"")
        return [int(x) for x in _REF_RE.findall(arr_raw)]
    return []


def _rect_dims(rect: Tuple[float, float, float, float], rotate: int, user_unit: float) -> Tuple[float, float]:
    w = abs(rect[2] - rect[0]) * user_unit
    h = abs(rect[3] - rect[1]) * user_unit
    if rotate % 180 == 90:
        return (round(h, 4), round(w, 4))
    return (round(w, 4), round(h, 4))


def inspect_pdf_bytes(data: bytes) -> Dict[str, Any]:
    """Read PDF bytes and return per-page MediaBox/CropBox/TrimBox/BleedBox metadata."""
    if not data.startswith(b"%PDF-"):
        raise ValueError("Input does not start with a valid %PDF- header.")

    objects: Dict[int, bytes] = {}
    for m in _OBJ_RE.finditer(data):
        objects[int(m.group(1))] = m.group(3)

    for raw in list(objects.values()):
        if b"/ObjStm" in raw:
            _unpack_objstm(raw, objects)

    # Detect encryption dictionary (best-effort notice)
    encrypted = bool(re.search(rb"/Encrypt\s+\d+\s+\d+\s+R\b|/Encrypt\s*<<", data[-4096:]))

    root_matches = _ROOT_RE.findall(data)
    root_id = int(root_matches[-1]) if root_matches else None
    pages_root_id: Optional[int] = None
    if root_id and root_id in objects:
        m_pages = re.search(rb"/Pages\s+(\d+)\s+\d+\s+R\b", _extract_dict_body(objects[root_id]))
        if m_pages:
            pages_root_id = int(m_pages.group(1))

    pages_out: List[Dict[str, Any]] = []
    visited: set[int] = set()

    def build_page_entry(obj_id: int, body: bytes, inherited: Dict[str, Any]) -> Dict[str, Any]:
        rotate = _parse_int_field(body, b"Rotate")
        if rotate is None:
            rotate = inherited.get("rotate", 0)
        user_unit = _parse_float_field(body, b"UserUnit") or inherited.get("user_unit", 1.0)
        boxes: Dict[str, Optional[List[float]]] = {}
        for name in _BOX_NAMES:
            rect = _parse_box_value(body, name, objects)
            if rect is None and name in ("MediaBox", "CropBox"):
                rect = inherited.get(name)
            boxes[name] = list(rect) if rect is not None else None

        eff_rect = tuple(boxes["CropBox"]) if boxes["CropBox"] is not None else (
            tuple(boxes["MediaBox"]) if boxes["MediaBox"] is not None else None
        )
        w_pt, h_pt = _rect_dims(eff_rect, rotate, user_unit) if eff_rect else (0.0, 0.0)
        return {
            "page": len(pages_out) + 1,
            "object_id": obj_id,
            "rotate": rotate % 360,
            "user_unit": user_unit,
            "boxes_pt": boxes,
            "effective_box": "CropBox" if boxes["CropBox"] is not None else ("MediaBox" if boxes["MediaBox"] is not None else "Missing"),
            "width_pt": w_pt,
            "height_pt": h_pt,
            "width_in": round(w_pt / 72.0, 4),
            "height_in": round(h_pt / 72.0, 4),
        }

    def walk(node_id: int, inherited: Dict[str, Any]) -> None:
        if node_id in visited or node_id not in objects:
            return
        visited.add(node_id)
        body = _extract_dict_body(objects[node_id])
        next_inh = dict(inherited)
        for name in ("MediaBox", "CropBox"):
            r = _parse_box_value(body, name, objects)
            if r is not None:
                next_inh[name] = r
        rot = _parse_int_field(body, b"Rotate")
        if rot is not None:
            next_inh["rotate"] = rot
        uu = _parse_float_field(body, b"UserUnit")
        if uu is not None:
            next_inh["user_unit"] = uu

        if re.search(rb"/Type\s*/Pages\b", body) or (not re.search(rb"/Type\s*/Page\b", body) and b"/Kids" in body):
            for kid in _parse_kids(body, objects):
                walk(kid, next_inh)
        elif re.search(rb"/Type\s*/Page\b", body):
            pages_out.append(build_page_entry(node_id, body, next_inh))

    if pages_root_id is not None:
        walk(pages_root_id, {})

    if not pages_out:
        # Fallback for linearized/partial PDFs without standard /Root -> /Pages tree
        for oid in sorted(objects.keys()):
            body = _extract_dict_body(objects[oid])
            if re.search(rb"/Type\s*/Page\b", body) and not re.search(rb"/Type\s*/Pages\b", body):
                pages_out.append(build_page_entry(oid, body, {}))

    return {
        "page_count": len(pages_out),
        "encrypted": encrypted,
        "pages": pages_out,
    }


def inspect_pdf_file(path: str | Path) -> Dict[str, Any]:
    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(f"PDF file not found: {p}")
    return inspect_pdf_bytes(p.read_bytes())
