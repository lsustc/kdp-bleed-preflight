// Official Amazon KDP US Paperback specs (read-only rule table, zero external dependencies).
// Independent open-source tool (MIT License), not affiliated with Amazon KDP.

window.KDP_RULES = (() => {
  const PT_PER_IN = 72;
  const MM_PER_IN = 25.4;
  const SIZE_TOLERANCE_PT = 0.5;
  const BLEED_EDGE_IN = 0.125;
  const NO_BLEED_OUTER_IN = 0.25;
  const BLEED_LEM_OUTER_IN = 0.375;
  const SPINE_TEXT_MIN_PAGES = 79;
  const SPINE_SAFE_IN = 0.0625;
  const BARCODE_W_IN = 2.0;
  const BARCODE_H_IN = 1.2;
  const BARCODE_OFFSET_IN = 0.25;

  const TRIMS = [
    { id: "5x8", label: '5" x 8" (Digest Novel)', w: 5.0, h: 8.0 },
    { id: "5.06x7.81", label: '5.06" x 7.81" (Compact Fiction)', w: 5.06, h: 7.81 },
    { id: "5.25x8", label: '5.25" x 8" (Trade Fiction)', w: 5.25, h: 8.0 },
    { id: "5.5x8.5", label: '5.5" x 8.5" (US Digest)', w: 5.5, h: 8.5 },
    { id: "6x9", label: '6" x 9" (US Trade · Popular)', w: 6.0, h: 9.0 },
    { id: "6.14x9.21", label: '6.14" x 9.21" (Royal)', w: 6.14, h: 9.21 },
    { id: "6.69x9.61", label: '6.69" x 9.61" (Pinched Crown)', w: 6.69, h: 9.61 },
    { id: "7x10", label: '7" x 10" (Workbook / Non-Fiction)', w: 7.0, h: 10.0 },
    { id: "7.44x9.69", label: '7.44" x 9.69" (Crown Quarto)', w: 7.44, h: 9.69 },
    { id: "7.5x9.25", label: '7.5" x 9.25" (Manual / Guide)', w: 7.5, h: 9.25 },
    { id: "8x10", label: '8" x 10" (Illustrated)', w: 8.0, h: 10.0 },
    { id: "8.25x6", label: '8.25" x 6" (Landscape Picture)', w: 8.25, h: 6.0 },
    { id: "8.25x8.25", label: '8.25" x 8.25" (Small Square)', w: 8.25, h: 8.25 },
    { id: "8.27x11.69", label: '8.27" x 11.69" (A4 Workbook)', w: 8.27, h: 11.69 },
    { id: "8.5x8.5", label: '8.5" x 8.5" (Square Picture Book)', w: 8.5, h: 8.5 },
    { id: "8.5x11", label: '8.5" x 11" (US Letter / Coloring)', w: 8.5, h: 11.0 },
  ];

  const PAPERS = [
    { id: "white", label: "White Paper (Black & White)", caliper: 0.002252, min: 24, max: 828 },
    { id: "cream", label: "Cream Paper (Black & White)", caliper: 0.0025, min: 24, max: 776 },
    { id: "standard_color", label: "Standard Color (White)", caliper: 0.002252, min: 72, max: 600 },
    { id: "premium_color", label: "Premium Color (White)", caliper: 0.002347, min: 24, max: 828 },
  ];

  // Amazon KDP GVBQ3CMEQW3W2VL6 trim-specific caps for the 5 oversize & A4 trims.
  const OVERSIZE_LIMITS = {
    "8.25x6": { white: [24, 800], cream: [24, 750], standard_color: [72, 600], premium_color: [24, 800] },
    "8.25x8.25": { white: [24, 800], cream: [24, 750], standard_color: [72, 600], premium_color: [24, 800] },
    "8.5x8.5": { white: [24, 590], cream: [24, 550], standard_color: [72, 600], premium_color: [24, 590] },
    "8.5x11": { white: [24, 590], cream: [24, 550], standard_color: [72, 600], premium_color: [24, 590] },
    "8.27x11.69": { white: [24, 780], cream: [24, 730], standard_color: null, premium_color: [24, 590] },
  };

  const r4 = (v) => Number(v.toFixed(4));
  const r2 = (v) => Number(v.toFixed(2));

  function getGutterIn(pages) {
    const n = Math.max(1, Math.round(pages));
    if (n <= 150) return 0.375;
    if (n <= 300) return 0.5;
    if (n <= 500) return 0.625;
    if (n <= 700) return 0.75;
    return 0.875;
  }

  function getLimits(trimId, paperId) {
    const ov = OVERSIZE_LIMITS[trimId];
    if (ov && Object.prototype.hasOwnProperty.call(ov, paperId)) {
      return ov[paperId] ? { min: ov[paperId][0], max: ov[paperId][1] } : null;
    }
    const p = PAPERS.find((x) => x.id === paperId) || PAPERS[0];
    return { min: p.min, max: p.max };
  }

  function computeSpec({ trimId = "6x9", paperId = "white", pages = 120, bleed = false }) {
    const trim = TRIMS.find((t) => t.id === trimId) || TRIMS[4];
    const paper = PAPERS.find((p) => p.id === paperId) || PAPERS[0];
    const n = Math.max(1, Math.round(Number(pages) || 24));
    const limits = getLimits(trim.id, paper.id);
    const issues = [];
    if (!limits) {
      issues.push({
        severity: "error",
        text: `${paper.label} is unavailable for ${trim.w}" x ${trim.h}" (${trim.id}) on Amazon KDP. Switch to White, Cream, or Premium Color.`,
      });
    } else {
      if (n < 24) issues.push({ severity: "error", text: `KDP paperback minimum is 24 pages (entered ${n}).` });
      else if (n < limits.min) issues.push({ severity: "error", text: `${paper.label} requires at least ${limits.min} pages (entered ${n}).` });
      if (n > limits.max) issues.push({ severity: "error", text: `${paper.label} on ${trim.w}" x ${trim.h}" supports up to ${limits.max} pages (entered ${n}).` });
      if (n >= 24 && n % 2 === 1) issues.push({ severity: "warn", text: `Odd page count (${n}): KDP adds 1 blank page at the end to reach ${n + 1} pages.` });
    }

    const gutterIn = getGutterIn(n);
    const outerSafeIn = bleed ? BLEED_LEM_OUTER_IN : NO_BLEED_OUTER_IN;
    const targetWIn = r4(trim.w + (bleed ? BLEED_EDGE_IN : 0));
    const targetHIn = r4(trim.h + (bleed ? BLEED_EDGE_IN * 2 : 0));
    const spinePages = Math.max(24, n);
    const spineWIn = r4(spinePages * paper.caliper);
    const fullWIn = r4(BLEED_EDGE_IN + trim.w + spineWIn + trim.w + BLEED_EDGE_IN);
    const fullHIn = r4(BLEED_EDGE_IN + trim.h + BLEED_EDGE_IN);
    const allowSpineText = spinePages >= SPINE_TEXT_MIN_PAGES;
    const spineTextMaxIn = allowSpineText ? r4(Math.max(0, spineWIn - SPINE_SAFE_IN * 2)) : 0;
    const spineXIn = r4(BLEED_EDGE_IN + trim.w);

    return {
      trim, paper, pages: n, bleed: Boolean(bleed), limits, issues,
      interior: {
        targetWIn, targetHIn,
        targetWMm: r2(targetWIn * MM_PER_IN), targetHMm: r2(targetHIn * MM_PER_IN),
        targetWPt: r2(targetWIn * PT_PER_IN), targetHPt: r2(targetHIn * PT_PER_IN),
        gutterIn, gutterMm: r2(gutterIn * MM_PER_IN), gutterPt: r2(gutterIn * PT_PER_IN),
        outerSafeIn, outerSafeMm: r2(outerSafeIn * MM_PER_IN), outerSafePt: r2(outerSafeIn * PT_PER_IN),
      },
      cover: {
        spineWIn, spineWMm: r2(spineWIn * MM_PER_IN),
        fullWIn, fullHIn,
        fullWMm: r2(fullWIn * MM_PER_IN), fullHMm: r2(fullHIn * MM_PER_IN),
        pxW: Math.round(fullWIn * 300), pxH: Math.round(fullHIn * 300),
        allowSpineText, spineTextMaxIn,
        barcode: {
          x: r4(spineXIn - BARCODE_OFFSET_IN - BARCODE_W_IN),
          y: r4(BLEED_EDGE_IN + trim.h - BARCODE_OFFSET_IN - BARCODE_H_IN),
          w: BARCODE_W_IN, h: BARCODE_H_IN,
        },
      },
    };
  }

  return { TRIMS, PAPERS, PT_PER_IN, SIZE_TOLERANCE_PT, BLEED_EDGE_IN, computeSpec };
})();
