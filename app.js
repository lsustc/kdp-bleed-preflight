// UI controller, SVG blueprints, snippet copier, and read-only client-side PDF page-box inspector.
(() => {
  const { TRIMS, PAPERS, PT_PER_IN, SIZE_TOLERANCE_PT, BLEED_EDGE_IN, computeSpec } = window.KDP_RULES;
  const $ = (id) => document.getElementById(id);

  const state = { trimId: "8.5x8.5", paperId: "white", pages: 120, bleed: true };
  let lastPdfBytes = null;
  let lastPdfName = "";

  function populateSelects() {
    $("trimSelect").innerHTML = TRIMS.map((t) => `<option value="${t.id}">${t.label}</option>`).join("");
    $("paperSelect").innerHTML = PAPERS.map((p) => `<option value="${p.id}">${p.label}</option>`).join("");
    $("trimSelect").value = state.trimId;
    $("paperSelect").value = state.paperId;
    $("pagesInput").value = String(state.pages);
  }

  function renderKv(el, rows) {
    el.innerHTML = rows
      .map(([k, v]) => `<div class="kv"><span class="k">${k}</span><span class="v">${v}</span></div>`)
      .join("");
  }

  function renderInteriorSvg(spec) {
    const iv = spec.interior;
    const b = spec.bleed;
    const bleedRects = b
      ? `<rect x="18" y="14" width="124" height="10" fill="#fed7aa"/><rect x="18" y="142" width="124" height="10" fill="#fed7aa"/><rect x="18" y="14" width="10" height="138" fill="#fed7aa"/>
         <rect x="178" y="14" width="124" height="10" fill="#fed7aa"/><rect x="178" y="142" width="124" height="10" fill="#fed7aa"/><rect x="292" y="14" width="10" height="138" fill="#fed7aa"/>`
      : "";
    $("interiorSvg").innerHTML = `
      <svg viewBox="0 0 320 176" role="img" aria-label="Even and odd mirrored page spread">
        <rect x="18" y="14" width="124" height="138" fill="#fff" stroke="#18181b" stroke-width="1.2"/>
        <rect x="178" y="14" width="124" height="138" fill="#fff" stroke="#18181b" stroke-width="1.2"/>
        ${bleedRects}
        <rect x="116" y="14" width="26" height="138" fill="rgba(15,118,110,0.16)"/>
        <rect x="178" y="14" width="26" height="138" fill="rgba(15,118,110,0.16)"/>
        <rect x="34" y="28" width="82" height="110" fill="none" stroke="#0f766e" stroke-dasharray="4 3" stroke-width="1.2"/>
        <rect x="204" y="28" width="82" height="110" fill="none" stroke="#0f766e" stroke-dasharray="4 3" stroke-width="1.2"/>
        <line x1="160" y1="8" x2="160" y2="158" stroke="#71717a" stroke-dasharray="3 3" stroke-width="1"/>
        <text x="75" y="78" text-anchor="middle" font-size="9" font-weight="700" fill="#18181b">EVEN (LEFT)</text>
        <text x="75" y="92" text-anchor="middle" font-size="7.5" fill="#52525b">Gutter: ${iv.gutterIn}&quot;</text>
        <text x="245" y="78" text-anchor="middle" font-size="9" font-weight="700" fill="#18181b">ODD (RIGHT)</text>
        <text x="245" y="92" text-anchor="middle" font-size="7.5" fill="#52525b">Gutter: ${iv.gutterIn}&quot;</text>
        <text x="160" y="170" text-anchor="middle" font-size="8.2" fill="#52525b">Inside spine bleed = 0&quot; · Outer/Top/Bottom safe >= ${iv.outerSafeIn}&quot;</text>
      </svg>`;
  }

  function renderCoverSvg(spec) {
    const cv = spec.cover;
    $("coverSvg").innerHTML = `
      <svg viewBox="0 0 320 176" role="img" aria-label="Full wrap paperback cover blueprint">
        <rect x="12" y="14" width="296" height="138" fill="#fed7aa" stroke="#c2410c" stroke-width="1"/>
        <rect x="20" y="22" width="280" height="122" fill="#fff" stroke="#18181b" stroke-width="1.2"/>
        <rect x="143" y="22" width="34" height="122" fill="rgba(180,83,9,0.16)" stroke="#b45309" stroke-dasharray="4 3" stroke-width="1"/>
        <rect x="88" y="106" width="46" height="28" fill="#fef08a" stroke="#a16207" stroke-width="1"/>
        <text x="111" y="123" text-anchor="middle" font-size="7.5" font-weight="700" fill="#854d0e">ISBN 2x1.2&quot;</text>
        <text x="81" y="76" text-anchor="middle" font-size="9.2" font-weight="700" fill="#18181b">BACK COVER</text>
        <text x="239" y="76" text-anchor="middle" font-size="9.2" font-weight="700" fill="#18181b">FRONT COVER</text>
        <text x="160" y="84" text-anchor="middle" font-size="7" font-weight="700" fill="#92400e">SPINE</text>
        <text x="160" y="168" text-anchor="middle" font-size="8.2" fill="#52525b">Wrap ${cv.fullWIn}&quot; x ${cv.fullHIn}&quot; · Spine ${cv.spineWIn}&quot; · 0.125&quot; outer bleed</text>
      </svg>`;
  }

  function buildSnippets(spec) {
    const iv = spec.interior;
    const cv = spec.cover;
    const plain = [
      `KDP Paperback Spec — ${spec.trim.label} | ${spec.pages}p | ${spec.paper.label}`,
      `Bleed: ${spec.bleed ? '3-side (+0.125" outer width, +0.25" height, 0" inside spine)' : "No bleed"}`,
      `Interior PDF: ${iv.targetWIn}" x ${iv.targetHIn}" (${iv.targetWMm} x ${iv.targetHMm} mm | ${iv.targetWPt} x ${iv.targetHPt} pt)`,
      `Mirrored Inside Gutter: ${iv.gutterIn}" (${iv.gutterMm} mm) | Outer/Top/Bottom Safe Margin: ${iv.outerSafeIn}"`,
      `Cover Full Wrap: ${cv.fullWIn}" x ${cv.fullHIn}" (${cv.pxW}x${cv.pxH} px @ 300 DPI) | Spine: ${cv.spineWIn}" (${cv.spineWMm} mm)`,
      `Spine Text: ${cv.allowSpineText ? `Allowed (max width ${cv.spineTextMaxIn}")` : "Not allowed under 79 pages"}`,
      `ISBN Barcode Exclusion: 2.0" x 1.2" at back cover lower-right (0.25" from spine & bottom trim)`,
    ].join("\n");

    const typst = `// KDP Paperback ${spec.trim.id} (${spec.pages}p, ${spec.paper.id}, ${spec.bleed ? "3-side bleed" : "no bleed"})\n#set page(\n  width: ${iv.targetWIn}in,\n  height: ${iv.targetHIn}in,\n  margin: (inside: ${iv.gutterIn}in, outside: ${iv.outerSafeIn}in, top: ${iv.outerSafeIn}in, bottom: ${iv.outerSafeIn}in),\n)`;

    const latex = `% KDP Paperback ${spec.trim.id} (${spec.pages}p, ${spec.paper.id}, ${spec.bleed ? "3-side bleed" : "no bleed"})\n\\usepackage[\n  paperwidth=${iv.targetWIn}in,\n  paperheight=${iv.targetHIn}in,\n  inner=${iv.gutterIn}in,\n  outer=${iv.outerSafeIn}in,\n  top=${iv.outerSafeIn}in,\n  bottom=${iv.outerSafeIn}in,\n  twoside\n]{geometry}`;

    const cli = `python kdp_preflight.py check book.pdf --trim ${spec.trim.id} --paper ${spec.paper.id}${spec.bleed ? " --bleed" : ""}`;
    return { plain, typst, latex, cli };
  }

  function render() {
    const spec = computeSpec(state);
    const iv = spec.interior;
    const cv = spec.cover;

    $("btnNoBleed").classList.toggle("active", !state.bleed);
    $("btnBleed").classList.toggle("active", state.bleed);
    $("bleedPill").textContent = state.bleed ? "3-Side Bleed" : "No Bleed";
    $("spinePill").textContent = cv.allowSpineText ? "79p+ Text OK" : "<79p No Spine Text";

    const vBox = $("validationBox");
    if (spec.issues.length === 0) {
      vBox.innerHTML = `<div class="alert ok">Valid KDP US Paperback trim + paper combination (${spec.limits.min}–${spec.limits.max} pages allowed for ${spec.trim.id} on ${spec.paper.label}).</div>`;
    } else {
      vBox.innerHTML = spec.issues
        .map((i) => `<div class="alert ${i.severity}">${i.text}</div>`)
        .join("");
    }

    renderKv($("interiorKv"), [
      ["Target PDF Box (in)", `${iv.targetWIn}&quot; &times; ${iv.targetHIn}&quot;`],
      ["Target PDF (mm / pt)", `${iv.targetWMm} &times; ${iv.targetHMm} mm (${iv.targetWPt} &times; ${iv.targetHPt} pt)`],
      ["Inside Gutter (mirrored)", `${iv.gutterIn}&quot; (${iv.gutterMm} mm / ${iv.gutterPt} pt)`],
      ["Outer / Top / Bottom Safe", `${iv.outerSafeIn}&quot; (${iv.outerSafeMm} mm / ${iv.outerSafePt} pt)`],
      ["Bleed Edges", state.bleed ? 'Outer +0.125&quot;, Top/Bot +0.125&quot;, Spine 0&quot;' : 'None (0&quot; all edges)'],
      ["Allowed Pages (this trim)", spec.limits ? `${spec.limits.min}–${spec.limits.max} pages` : "Unavailable on KDP"],
    ]);

    renderKv($("coverKv"), [
      ["Full-Wrap Size (in)", `${cv.fullWIn}&quot; &times; ${cv.fullHIn}&quot;`],
      ["Full-Wrap Size (mm)", `${cv.fullWMm} &times; ${cv.fullHMm} mm`],
      ["300 DPI Reference Pixels", `${cv.pxW} &times; ${cv.pxH} px`],
      ["Exact Spine Width", `${cv.spineWIn}&quot; (${cv.spineWMm} mm)`],
      ["Spine Text (79p min)", cv.allowSpineText ? `Allowed (max ${cv.spineTextMaxIn}&quot; wide)` : "Disabled below 79 pages"],
      ["ISBN Barcode Zone", `2.0&quot; &times; 1.2&quot; (x=${cv.barcode.x}&quot;, y=${cv.barcode.y}&quot;)`],
    ]);

    renderInteriorSvg(spec);
    renderCoverSvg(spec);
    $("cliSnippet").textContent = buildSnippets(spec).cli;
    window.__CURRENT_SPEC__ = spec;

    if (lastPdfBytes) {
      runPdfCheck(lastPdfBytes, lastPdfName);
    }
  }


  function decodeLatin1(bytes) {
    let out = "";
    const chunk = 0x8000;
    for (let i = 0; i < bytes.length; i += chunk) {
      out += String.fromCharCode.apply(null, bytes.subarray(i, i + chunk));
    }
    return out;
  }

  function parseBoxFromDict(dict, name, objects) {
    const arrRe = new RegExp(`/${name}\\s*\\[\\s*([+-]?\\d*\\.?\\d+)\\s+([+-]?\\d*\\.?\\d+)\\s+([+-]?\\d*\\.?\\d+)\\s+([+-]?\\d*\\.?\\d+)\\s*\\]`);
    const m = arrRe.exec(dict);
    if (m) return [Number(m[1]), Number(m[2]), Number(m[3]), Number(m[4])];
    const refRe = new RegExp(`/${name}\\s+(\\d+)\\s+\\d+\\s+R\\b`);
    const r = refRe.exec(dict);
    if (r && objects.has(Number(r[1]))) {
      const inner = /\[\s*([+-]?\d*\.?\d+)\s+([+-]?\d*\.?\d+)\s+([+-]?\d*\.?\d+)\s+([+-]?\d*\.?\d+)\s*\]/.exec(objects.get(Number(r[1])));
      if (inner) return [Number(inner[1]), Number(inner[2]), Number(inner[3]), Number(inner[4])];
    }
    return null;
  }

  async function inspectPdfBytesJs(bytes) {
    const text = decodeLatin1(bytes);
    if (!text.startsWith("%PDF-")) throw new Error("Not a valid %PDF- file.");
    const objects = new Map();
    const objRe = /(?:^|[\r\n])\s*(\d+)\s+\d+\s+obj\b([\s\S]*?)\bendobj\b/g;
    let m;
    while ((m = objRe.exec(text)) !== null) {
      objects.set(Number(m[1]), m[2]);
    }

    if (typeof DecompressionStream !== "undefined") {
      for (const raw of Array.from(objects.values())) {
        if (!/\/Type\s*\/ObjStm\b/.test(raw)) continue;
        const nM = /\/N\s+(\d+)/.exec(raw);
        const fM = /\/First\s+(\d+)/.exec(raw);
        const sM = /stream\r?\n([\s\S]*?)\r?\n?endstream/.exec(raw);
        if (!nM || !fM || !sM) continue;
        try {
          let stmStr = sM[1];
          if (/\/FlateDecode\b/.test(raw.slice(0, raw.indexOf("stream")))) {
            const rawArr = new Uint8Array(stmStr.length);
            for (let i = 0; i < stmStr.length; i++) rawArr[i] = stmStr.charCodeAt(i) & 0xff;
            const ds = new DecompressionStream("deflate");
            const ab = await new Response(new Blob([rawArr]).stream().pipeThrough(ds)).arrayBuffer();
            stmStr = decodeLatin1(new Uint8Array(ab));
          }
          const n = Number(nM[1]);
          const first = Number(fM[1]);
          const toks = stmStr.slice(0, first).trim().split(/\s+/);
          const entries = [];
          for (let i = 0; i < n && i * 2 + 1 < toks.length; i++) {
            entries.push([Number(toks[i * 2]), Number(toks[i * 2 + 1])]);
          }
          for (let i = 0; i < entries.length; i++) {
            const start = first + entries[i][1];
            const end = i + 1 < entries.length ? first + entries[i + 1][1] : stmStr.length;
            objects.set(entries[i][0], stmStr.slice(start, end).trim());
          }
        } catch (_) { /* skip unreadable compressed stream */ }
      }
    }

    const roots = [...text.matchAll(/\/Root\s+(\d+)\s+\d+\s+R\b/g)];
    const rootId = roots.length ? Number(roots[roots.length - 1][1]) : null;
    let pagesRoot = null;
    if (rootId && objects.has(rootId)) {
      const pm = /\/Pages\s+(\d+)\s+\d+\s+R\b/.exec(objects.get(rootId));
      if (pm) pagesRoot = Number(pm[1]);
    }

    const pages = [];
    const visited = new Set();
    const buildPage = (body, inh) => {
      const rotM = /\/Rotate\s+([+-]?\d+)/.exec(body);
      const rot = rotM ? Number(rotM[1]) : (inh.rotate || 0);
      const media = parseBoxFromDict(body, "MediaBox", objects) || inh.MediaBox || null;
      const crop = parseBoxFromDict(body, "CropBox", objects) || inh.CropBox || null;
      const trim = parseBoxFromDict(body, "TrimBox", objects);
      const bleed = parseBoxFromDict(body, "BleedBox", objects);
      const eff = crop || media;
      let w = eff ? Math.abs(eff[2] - eff[0]) : 0;
      let h = eff ? Math.abs(eff[3] - eff[1]) : 0;
      if (((rot % 180) + 180) % 180 === 90) [w, h] = [h, w];
      pages.push({ page: pages.length + 1, wPt: w, hPt: h, effName: crop ? "CropBox" : (media ? "MediaBox" : "Missing"), hasTrim: Boolean(trim), hasBleed: Boolean(bleed) });
    };

    const walk = (id, inh) => {
      if (visited.has(id) || !objects.has(id)) return;
      visited.add(id);
      const raw = objects.get(id);
      const si = raw.indexOf("stream");
      const body = si === -1 ? raw : raw.slice(0, si);
      const next = { ...inh };
      const mb = parseBoxFromDict(body, "MediaBox", objects);
      const cb = parseBoxFromDict(body, "CropBox", objects);
      if (mb) next.MediaBox = mb;
      if (cb) next.CropBox = cb;
      const rm = /\/Rotate\s+([+-]?\d+)/.exec(body);
      if (rm) next.rotate = Number(rm[1]);

      if (/\/Type\s*\/Pages\b/.test(body) || (!/\/Type\s*\/Page\b/.test(body) && /\/Kids\b/.test(body))) {
        const km = /\/Kids\s*\[([\s\S]*?)\]/.exec(body);
        const src = km ? km[1] : "";
        for (const rm2 of src.matchAll(/(\d+)\s+\d+\s+R\b/g)) walk(Number(rm2[1]), next);
      } else if (/\/Type\s*\/Page\b/.test(body)) {
        buildPage(body, next);
      }
    };

    if (pagesRoot !== null) walk(pagesRoot, {});
    if (!pages.length) {
      for (const [id, raw] of [...objects.entries()].sort((a, b) => a[0] - b[0])) {
        const body = raw.indexOf("stream") === -1 ? raw : raw.slice(0, raw.indexOf("stream"));
        if (/\/Type\s*\/Page\b/.test(body) && !/\/Type\s*\/Pages\b/.test(body)) buildPage(body, {});
      }
    }
    return pages;
  }

  function makeSampleRejectedPdf() {
    const boxes = Array.from({ length: 24 }, () => [621, 630]);
    boxes[11] = [612, 612]; // Page 12 missing 3-side bleed
    boxes[18] = [630, 630]; // Page 19 wrong 4-side bleed
    const kids = boxes.map((_, i) => `${3 + i} 0 R`).join(" ");
    const parts = [
      "%PDF-1.4\n",
      "1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
      `2 0 obj\n<< /Type /Pages /Kids [${kids}] /Count 24 >>\nendobj\n`,
      ...boxes.map((b, i) => `${3 + i} 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${b[0]} ${b[1]}] >>\nendobj\n`),
      "trailer\n<< /Root 1 0 R >>\n%%EOF\n",
    ];
    return new TextEncoder().encode(parts.join(""));
  }

  async function runPdfCheck(bytes, fileName) {
    lastPdfBytes = bytes;
    lastPdfName = fileName;
    const out = $("pdfResults");
    try {
      const pages = await inspectPdfBytesJs(bytes);
      const spec = computeSpec({ ...state, pages: Math.max(1, pages.length) });
      const expW = spec.interior.targetWPt;
      const expH = spec.interior.targetHPt;
      const bad = [];
      for (const pg of pages) {
        if (Math.abs(pg.wPt - expW) > SIZE_TOLERANCE_PT || Math.abs(pg.hPt - expH) > SIZE_TOLERANCE_PT) {
          let hint = `Expected ${spec.interior.targetWIn}" x ${spec.interior.targetHIn}"`;
          const tw = spec.trim.w * PT_PER_IN;
          const th = spec.trim.h * PT_PER_IN;
          if (spec.bleed && Math.abs(pg.wPt - tw) <= SIZE_TOLERANCE_PT && Math.abs(pg.hPt - th) <= SIZE_TOLERANCE_PT) {
            hint = 'Missing 3-side bleed (+0.125" outer width, +0.25" height)';
          } else if (spec.bleed && Math.abs(pg.wPt - (spec.trim.w + BLEED_EDGE_IN * 2) * PT_PER_IN) <= SIZE_TOLERANCE_PT) {
            hint = '4-side bleed detected (KDP paperback requires 0" bleed on inside spine)';
          }
          bad.push({ ...pg, hint });
        }
      }
      const errIssues = spec.issues.filter((i) => i.severity === "error");
      const passed = pages.length > 0 && bad.length === 0 && errIssues.length === 0;
      const cls = passed ? "ok" : "error";
      const header = passed
        ? `PASS — ${fileName}: ${pages.length} pages match ${spec.trim.id} (${spec.interior.targetWIn}" x ${spec.interior.targetHIn}").`
        : `FAIL — ${fileName}: ${bad.length} page size mismatch(es) and ${errIssues.length} page-count error(s) across ${pages.length} pages.`;
      const listHtml = bad.length
        ? `<ul class="fail-list">${bad.slice(0, 15).map((b) => `<li>Page ${b.page}: ${(b.wPt / 72).toFixed(3)}" &times; ${(b.hPt / 72).toFixed(3)}" (${b.effName}) — ${b.hint}</li>`).join("")}</ul>`
        : "";
      out.innerHTML = `<div class="alert ${cls}"><strong>${header}</strong>${listHtml}</div>`;
    } catch (err) {
      out.innerHTML = `<div class="alert error">Could not inspect PDF: ${String(err.message || err)}</div>`;
    }
  }

  async function copyText(kind) {
    const snippets = buildSnippets(window.__CURRENT_SPEC__);
    const txt = snippets[kind];
    try {
      await navigator.clipboard.writeText(txt);
      $("copyStatus").textContent = `Copied ${kind} spec!`;
    } catch (_) {
      $("copyStatus").textContent = "Clipboard blocked — see CLI/spec above.";
    }
    setTimeout(() => { $("copyStatus").textContent = ""; }, 2500);
  }

  function wireEvents() {
    $("trimSelect").addEventListener("change", (e) => { state.trimId = e.target.value; render(); });
    $("paperSelect").addEventListener("change", (e) => { state.paperId = e.target.value; render(); });
    $("pagesInput").addEventListener("input", (e) => { state.pages = Math.max(1, Number(e.target.value) || 1); render(); });
    $("btnNoBleed").addEventListener("click", () => { state.bleed = false; render(); });
    $("btnBleed").addEventListener("click", () => { state.bleed = true; render(); });
    document.querySelectorAll(".chip[data-pages]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.pages = Number(btn.dataset.pages);
        $("pagesInput").value = String(state.pages);
        render();
      });
    });
    $("copyPlainBtn").addEventListener("click", () => copyText("plain"));
    $("copyTypstBtn").addEventListener("click", () => copyText("typst"));
    $("copyLatexBtn").addEventListener("click", () => copyText("latex"));

    $("pickPdfBtn").addEventListener("click", () => $("pdfFileInput").click());
    $("pdfFileInput").addEventListener("change", async (e) => {
      const f = e.target.files && e.target.files[0];
      if (!f) return;
      runPdfCheck(new Uint8Array(await f.arrayBuffer()), f.name);
    });
    $("samplePdfBtn").addEventListener("click", () => {
      state.trimId = "8.5x8.5";
      state.paperId = "white";
      state.bleed = true;
      state.pages = 24;
      $("trimSelect").value = "8.5x8.5";
      $("paperSelect").value = "white";
      $("pagesInput").value = "24";
      render();
      runPdfCheck(makeSampleRejectedPdf(), "sample-8.5x8.5-rejected.pdf");
    });

    const dz = $("dropzone");
    dz.addEventListener("dragover", (e) => { e.preventDefault(); dz.classList.add("over"); });
    dz.addEventListener("dragleave", () => dz.classList.remove("over"));
    dz.addEventListener("drop", async (e) => {
      e.preventDefault();
      dz.classList.remove("over");
      const f = e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files[0];
      if (!f) return;
      runPdfCheck(new Uint8Array(await f.arrayBuffer()), f.name);
    });
  }

  populateSelects();
  wireEvents();
  render();
})();
