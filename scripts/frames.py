#!/usr/bin/env python3
"""Screenshot an episode's built page near the end of every scene, so a run can look at each scene before pushing.

  python3 build.py epNN --dry          (writes episodes/epNN/build/index.html with silent placeholder voice)
  python3 scripts/frames.py epNN       -> episodes/epNN/out/frames/NN-<scene>.png (+ contact.png, all scenes in a row)

Spacing check (every frame): fails when visible scene content overlaps the caption box, or when readable content
reaches into the bottom guard (y > 1660, covered by the Reels / TikTok / Shorts username, caption and comment bar).
Caption check (every caption fully up): fails when two caption lines' ink boxes overlap each other, when caption text
leaves the side guard (x 150-930; the Reels like / comment / share rail sits at x≈940-1060), when a caption wraps to
more than 3 lines, or when it touches the Dad Lessons footer.

Quality check (every scene, every STEP seconds, not only its last frame: the ep245 mitten labels and the ep246 taxi wheels
were wrong in the middle of a scene, where nobody looked): fails when a label in a drawing hangs half on, half off a shape's
outline, when two texts overlap, when a shape covers the baby's face (ep246: dad's arm), when text spills out of its card
or pill, is covered, is smaller than MIN_TEXT or too pale on its background, or when a part that spins a full turn travels away from its own centre (wrong pivot).
The sampled frames are saved as out/frames/qc-sheet-N.png contact sheets: look at every one before pushing.

Needs Playwright with Chromium (pip install playwright && python3 -m playwright install chromium) and npm (for a local
gsap copy, so the page works without the CDN). Media files are stripped from a temp copy: frames show layout only.
"""
import asyncio
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


GUARD_Y = 1660  # below this the platforms draw their own UI (username, post caption)
SLACK = 6       # px of overlap forgiven (shadows, anti-aliasing)
SIDE_X = (150, 930)  # caption text stays inside this band (Reels action rail on the right)
MAX_LINES = 3
STEP = 0.8      # seconds between quality-check samples
QC_JS = """() => {
  const out = [], shown = (n) => { let o = 1; for (let a = n; a && a !== document.documentElement; a = a.parentElement) {
    const cs = getComputedStyle(a); if (cs.display === "none" || cs.visibility === "hidden") return false; o *= parseFloat(cs.opacity); } return o >= 0.6; };
  const name = (n) => '"' + n.textContent.trim().slice(0, 30) + '"';
  const scenes = [...document.querySelectorAll(".scene")].filter(shown);
  const texts = [];
  for (const sc of scenes) for (const n of sc.querySelectorAll("svg text")) {
    if (!n.textContent.trim() || !shown(n)) continue;
    const b = n.getBBox(), m = n.getScreenCTM(); if (!m || b.width < 1) continue;
    const fs = parseFloat(getComputedStyle(n).fontSize), base = b.y + b.height * 0.78;  // cap letters: baseline up to ~0.7 em
    const pts = []; for (const fx of [0.04, 0.35, 0.65, 0.96]) for (const y of [base - fs * 0.64, base - fs * 0.06]) pts.push(new DOMPoint(b.x + b.width * fx, y).matrixTransform(m));
    const xs = pts.map((p) => p.x), ys = pts.map((p) => p.y);
    const r = { n, pts, l: Math.min(...xs), r: Math.max(...xs), t: Math.min(...ys), b: Math.max(...ys) };
    texts.push(r);
    if (r.b - r.t < 9) continue;  // tiny decoration inside an icon
    const svg = n.ownerSVGElement;
    // nearest shape under the label first: once one holds the whole label, anything below it is hidden
    const all = [...svg.querySelectorAll("rect, circle, ellipse, path")];
    const under = all.filter((g) => n.compareDocumentPosition(g) & Node.DOCUMENT_POSITION_PRECEDING).reverse();
    const over = all.filter((g) => n.compareDocumentPosition(g) & Node.DOCUMENT_POSITION_FOLLOWING);
    for (const g of [...over, ...under]) {
      const cs = getComputedStyle(g); if (cs.stroke === "none" || cs.fill === "none" || !shown(g)) continue;
      const q = g.getScreenCTM(); if (!q) continue; const inv = q.inverse();
      const hit = pts.filter((p) => g.isPointInFill(new DOMPoint(p.x, p.y).matrixTransform(inv))).length;
      if (hit > 0 && hit < pts.length) { out.push("label crosses the outline of a shape: " + name(n)); break; }
      if (hit === pts.length && under.includes(g)) break;
    }
  }
  for (const sc of scenes) { const w = document.createTreeWalker(sc, NodeFilter.SHOW_TEXT); let t;
    while ((t = w.nextNode())) { const e = t.parentElement; if (!t.textContent.trim() || e.closest("svg") || !shown(e)) continue;
      const fs = parseFloat(getComputedStyle(e).fontSize), rg = document.createRange(); rg.selectNodeContents(t);
      for (const c of rg.getClientRects()) { const k = Math.max(0, (c.height - fs * 0.72) / 2); texts.push({ n: e, l: c.left, r: c.right, t: c.top + k, b: c.bottom - k }); } } }
  for (let i = 0; i < texts.length; i++) for (let j = i + 1; j < texts.length; j++) { const a = texts[i], b = texts[j]; if (a.n === b.n) continue;
    if (![a, b].every((x) => /[\\p{L}\\p{N}]/u.test(x.n.textContent))) continue;  // a tick or emoji stamped on a number is meant
    const w = Math.min(a.r, b.r) - Math.max(a.l, b.l), h = Math.min(a.b, b.b) - Math.max(a.t, b.t);
    if (w > 6 && h > 6) out.push("texts overlap: " + name(a.n) + " and " + name(b.n)); }
  return [...new Set(out)];
}"""
MIN_TEXT = 18    # px on the 1080 canvas: smaller text can't be read on a phone
MIN_CONTRAST = 2.5  # text against the colour right behind it (the brand's amber on teal is 2.8)
READ_JS = """([minText, minContrast]) => {
  // faces covered by an arm or a prop, text that spills out of its card / pill, is covered, too small or too pale
  const out = [], shown = (n) => { let o = 1; for (let a = n; a && a !== document.documentElement; a = a.parentElement) {
    const cs = getComputedStyle(a); if (cs.display === "none" || cs.visibility === "hidden") return false; o *= parseFloat(cs.opacity); } return o >= 0.6; };
  const rgba = (c) => { const m = /rgba?\\(([^)]+)\\)/.exec(c); if (!m) return null; const v = m[1].split(/[ ,/]+/).map(Number); return [v[0], v[1], v[2], v.length > 3 ? v[3] : 1]; };
  const lum = (c) => { const f = c.slice(0, 3).map((x) => { x /= 255; return x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4; }); return 0.2126 * f[0] + 0.7152 * f[1] + 0.0722 * f[2]; };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  const name = (s) => '"' + s.trim().slice(0, 30) + '"';
  const solid = (g, p, inv) => { const cs = getComputedStyle(g), q = p.matrixTransform(inv);
    const f = rgba(cs.fill), k = rgba(cs.stroke);
    return (f && f[3] * cs.fillOpacity > 0.6 && g.isPointInFill(q)) || (k && k[3] * cs.strokeOpacity > 0.6 && g.isPointInStroke(q)); };
  const scenes = [...document.querySelectorAll(".scene")].filter(shown);
  for (const sc of scenes) {
    // a doodle baby's head is a circle followed by two blush cheeks
    for (const hd of sc.querySelectorAll("svg circle")) {
      const ck = hd.nextElementSibling, ck2 = ck && ck.nextElementSibling; if (!ck2 || ck.tagName !== "circle" || ck2.tagName !== "circle") continue;
      const col = getComputedStyle(ck).fill, r = hd.r.baseVal.value, cr = ck.r.baseVal.value;
      if (col !== getComputedStyle(ck2).fill || cr !== ck2.r.baseVal.value || cr > r * 0.35 || ck.cy.baseVal.value !== ck2.cy.baseVal.value || ck.cy.baseVal.value <= hd.cy.baseVal.value) continue;
      if (Math.abs(ck.cx.baseVal.value + ck2.cx.baseVal.value - 2 * hd.cx.baseVal.value) > r * 0.2 || !shown(hd)) continue;
      const m = hd.getScreenCTM(); if (!m) continue; const R = r * Math.hypot(m.a, m.b); if (R < 14) continue;
      const cx = hd.cx.baseVal.value, cy = hd.cy.baseVal.value, pts = [new DOMPoint(cx, cy)];
      for (const k of [0.4, 0.75]) for (let i = 0; i < 12; i++) pts.push(new DOMPoint(cx + r * k * Math.cos(i * Math.PI / 6), cy + r * k * Math.sin(i * Math.PI / 6)));
      const at = pts.map((p) => p.matrixTransform(m)), hit = new Set();
      let root = hd.ownerSVGElement; while (root.parentElement && root.parentElement.closest("svg")) root = root.parentElement.closest("svg");
      for (const g of root.querySelectorAll("rect, circle, ellipse, path, polygon")) {
        if (!(hd.compareDocumentPosition(g) & Node.DOCUMENT_POSITION_FOLLOWING) || g.closest("defs, clipPath, mask") || !shown(g)) continue;
        const b = g.getBoundingClientRect(); if (Math.max(b.width, b.height) <= R * 2.3) continue;  // hair, bow, eyes, pacifier
        const q = g.getScreenCTM(); if (!q) continue; const inv = q.inverse();
        at.forEach((p, i) => { if (solid(g, p, inv)) hit.add(i); });
      }
      if (hit.size >= 3) out.push("baby's face is covered by a shape drawn over it (" + Math.round(hit.size / pts.length * 100) + "% of the face)");
    }
    const w = document.createTreeWalker(sc, NodeFilter.SHOW_TEXT); let t;
    while ((t = w.nextNode())) {
      const e = t.parentElement, s = t.textContent; if (!e || !/[\\p{L}\\p{N}]/u.test(s) || e.closest("style, defs") || !shown(e)) continue;
      const cs = getComputedStyle(e), svg = e.closest("svg"), fs = parseFloat(cs.fontSize);
      const rg = document.createRange(); rg.selectNodeContents(t); const rects = [...rg.getClientRects()].filter((r) => r.width > 1); if (!rects.length) continue;
      let k = 1;
      if (svg) { const m = e.getScreenCTM(); k = m ? Math.hypot(m.c, m.d) : 1; }
      else { const o = e.offsetHeight, b = e.getBoundingClientRect(); if (o > 4) k = Math.min(b.height / o, 1.5); }
      const px = fs * k; if (px < minText - 0.5 && s.trim().length > 1) out.push("text too small to read (" + Math.round(px) + "px, min " + minText + "): " + name(s));
      const l = Math.min(...rects.map((r) => r.left)), r = Math.max(...rects.map((r) => r.right));
      const tp = Math.min(...rects.map((c) => c.top + Math.max(0, (c.height - px * 0.72) / 2))), bt = Math.max(...rects.map((c) => c.bottom - Math.max(0, (c.height - px * 0.72) / 2)));
      if (l < -2 || r > 1082) out.push("text runs off the screen: " + name(s));
      if (svg) continue;
      const top = [];  // painted above the text: a card, a pill or a drawing that hides it
      for (const c of rects) for (const f of [0.1, 0.5, 0.9]) { let hid = false;
        for (const g of document.elementsFromPoint(c.left + c.width * f, (c.top + c.bottom) / 2)) { if (g === e || g.contains(e)) break; if (e.contains(g) || !sc.contains(g) || !shown(g)) continue;
          const gs = getComputedStyle(g), v = g instanceof SVGGeometryElement ? rgba(gs.fill) : rgba(gs.backgroundColor); if (v && v[3] > 0.6) { hid = true; break; } }
        top.push(hid); }
      if (s.trim().length > 1 && top.filter(Boolean).length * 3 >= top.length) out.push("text is covered by something drawn over it: " + name(s));
      let bg = null, boxed = false;
      for (let a = e; a && a !== sc; a = a.parentElement) {
        const c = getComputedStyle(a), f = rgba(c.backgroundColor), border = parseFloat(c.borderLeftWidth) > 0 && parseFloat(c.borderRightWidth) > 0;
        if (!bg && c.backgroundImage !== "none") bg = "image"; if (!bg && f && f[3] > 0.9) bg = f;
        if (!boxed && c.display !== "inline" && (border || (f && f[3] > 0.5) || c.overflowX !== "visible")) { boxed = true; const b = a.getBoundingClientRect();
          if (l < b.left - 3 || r > b.right + 3 || tp < b.top - 3 || bt > b.bottom + 3) out.push("text doesn't fit in its box: " + name(s)); }
      }
      const col = rgba(cs.webkitTextFillColor || cs.color);
      // a drawn badge (svg) behind the text: its colour is not a css background, so contrast is judged by eye
      for (let a = e, d = 0; a && a !== sc && d < 2; a = a.parentElement, d++) for (const g of a.parentElement.children) { if (g.tagName !== "svg") continue;
        const b = g.getBoundingClientRect(); if (b.left <= l && b.right >= r && b.top <= tp && b.bottom >= bt) bg = "image"; }
      if (bg !== "image" && col && col[3] > 0.9 && cs.webkitTextStrokeWidth === "0px" && cs.textShadow === "none") {
        const q = ratio(col, bg || [247, 246, 242]); if (q < minContrast) out.push("text too pale on its background (contrast " + q.toFixed(1) + ", min " + minContrast + "): " + name(s)); }
    }
  }
  return [...new Set(out)];
}"""
SPIN_JS = """() => {
  const tl = window.__timelines.main, out = new Set(), seen = new Set();
  const centre = (n) => { const b = n.getBBox(), t = n.transform.baseVal.consolidate(), p = new DOMPoint(b.x + b.width / 2, b.y + b.height / 2);
    return { p: t ? p.matrixTransform(t.matrix) : p, size: Math.max(b.width, b.height) }; };
  for (const w of tl.getChildren(true, true, false)) { const r = w.vars.rotation; if (typeof r !== "number" || Math.abs(r) < 300) continue;
    for (const n of w.targets()) { if (!(n instanceof SVGGraphicsElement) || n.tagName === "svg" || seen.has(n)) continue; seen.add(n);
      let a = w.startTime(); for (let q = w.parent; q && q !== tl; q = q.parent) a += q.startTime();
      const d = w.duration(), c = [0.02, 0.25, 0.5, 0.75].map((k) => { tl.seek(a + d * k); return centre(n); });
      const far = Math.max(...c.map((x) => Math.hypot(x.p.x - c[0].p.x, x.p.y - c[0].p.y)));
      if (c[0].size > 1 && far > c[0].size * 0.2) out.add("spins around the wrong point at " + a.toFixed(1) + "s (moves " + Math.round(far / c[0].size * 100) + "% of its size): ." + (n.getAttribute("class") || n.tagName)); } }
  return [...out];
}"""
CAPTION_JS = """([sideL, sideR, maxLines, slack]) => {
  const out = [];
  const spans = [...document.querySelectorAll("#cap .c")].filter((c) => parseFloat(getComputedStyle(c).opacity) >= 0.05)
    .flatMap((c) => [...c.querySelectorAll("span")]);
  for (const sp of spans) {
    const lines = [...sp.getClientRects()].filter((r) => r.width > 0 && r.height > 0);
    if (!lines.length) continue;
    const text = '"' + sp.textContent.trim().slice(0, 40) + '"';
    if (lines.length > maxLines) out.push("caption wraps to " + lines.length + " lines (max " + maxLines + "): " + text);
    for (let i = 1; i < lines.length; i++) {
      const h = lines[i - 1].bottom - lines[i].top;
      if (h > 0) out.push("caption lines overlap by " + Math.round(h) + "px: " + text);
    }
    for (const r of lines) {
      if (r.left < sideL - slack || r.right > sideR + slack) { out.push("caption leaves the side guard (x " + Math.round(r.left) + "-" + Math.round(r.right) + "): " + text); break; }
    }
    const foot = document.querySelector("#foot.on");
    if (foot && getComputedStyle(foot).display !== "none" && foot.textContent.trim()) {
      const f = foot.getBoundingClientRect(), last = lines[lines.length - 1];
      if (last.bottom > f.top) out.push("caption touches the footer: " + text);
    }
  }
  return [...new Set(out)];
}"""
SPACING_JS = """([guard, slack]) => {
  const shown = (el) => { for (let n = el; n && n !== document.documentElement; n = n.parentElement) {
    const cs = getComputedStyle(n); if (cs.display === "none" || cs.visibility === "hidden" || parseFloat(cs.opacity) < 0.05) return false; } return true; };
  const caps = [...document.querySelectorAll("#cap .c span, #cap .c")].filter(shown)
    .map((c) => c.getBoundingClientRect()).filter((r) => r.width > 0 && r.height > 0);
  const owned = (n) => [...n.childNodes].some((c) => c.nodeType === 3 && c.textContent.trim());
  const name = (n) => (typeof n.className === "string" && n.className ? "." + n.className.trim().split(/\\s+/)[0] : n.tagName.toLowerCase())
    + (n.textContent.trim() ? ' "' + n.textContent.trim().slice(0, 30) + '"' : "");
  const out = [];
  document.querySelectorAll(".scene .inner, .scene .lift, .scene .kinsafe").forEach((inner) => {
    inner.querySelectorAll("*").forEach((n) => {
      if (n.closest("svg") && n.tagName.toLowerCase() !== "svg") return;
      if (!(owned(n) || ["svg", "img"].includes(n.tagName.toLowerCase()))) return;
      if (!shown(n)) return;
      const b = n.getBoundingClientRect(), r = { left: b.left, top: b.top, right: b.right, bottom: b.bottom };
      for (let a = n.parentElement; a && a !== document.documentElement; a = a.parentElement) {  // clipped by a phone, card...
        const cs = getComputedStyle(a);
        if (cs.overflow !== "visible" || cs.overflowX !== "visible" || cs.overflowY !== "visible") {
          const q = a.getBoundingClientRect();
          r.left = Math.max(r.left, q.left); r.top = Math.max(r.top, q.top); r.right = Math.min(r.right, q.right); r.bottom = Math.min(r.bottom, q.bottom);
        }
      }
      if (r.right - r.left < 2 || r.bottom - r.top < 2) return;
      for (const c of caps) {
        const w = Math.min(r.right, c.right) - Math.max(r.left, c.left), h = Math.min(r.bottom, c.bottom) - Math.max(r.top, c.top);
        if (w > slack && h > slack) { out.push("overlaps the caption: " + name(n)); break; }
      }
      if (r.bottom > guard + slack && r.top < 1920) out.push("in the bottom guard (y " + Math.round(r.bottom) + "): " + name(n));
    });
  });
  return [...new Set(out)];
}"""


async def shoot(page_path, times, out_dir, caption_times=(), spans=()):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        errors, shots, spacing = [], [], []
        for name, t in times:
            page = await browser.new_page(viewport={"width": 1080, "height": 1920})
            page.on("pageerror", lambda e: errors.append(str(e)))
            await page.goto(page_path.as_uri(), wait_until="commit")
            await page.wait_for_timeout(1200)
            await page.evaluate(f"void window.__timelines.main.seek({t})")  # void: a timeline object would hang serialising
            await page.wait_for_timeout(150)
            shot = out_dir / f"{len(shots) + 1:02d}-{name}.png"
            await page.screenshot(path=str(shot), timeout=15000)
            shots.append(shot)
            spacing += [f"{shot.name}: {msg}" for msg in await page.evaluate(SPACING_JS, [GUARD_Y, SLACK])]
            await page.close()
        # spacing again with every caption fully up (a caption can cover content that the end-of-scene frame shows clear)
        page = await browser.new_page(viewport={"width": 1080, "height": 1920})
        await page.goto(page_path.as_uri(), wait_until="commit")
        await page.wait_for_timeout(1200)
        for name, t in caption_times:
            await page.evaluate(f"void window.__timelines.main.seek({t})")
            await page.wait_for_timeout(80)
            spacing += [f"{name} @ {t:g}s: {msg}" for msg in await page.evaluate(SPACING_JS, [GUARD_Y, SLACK])]
            spacing += [f"{name} @ {t:g}s: {msg}" for msg in await page.evaluate(CAPTION_JS, [*SIDE_X, MAX_LINES, 0])]
        # quality check: the whole scene, not only its end
        quality, found, qc_shots = [], {}, []
        for name, start, end in spans:
            t = start + 0.7  # entrances have landed
            while t < end - 0.35:
                await page.evaluate(f"void window.__timelines.main.seek({t:.2f})")
                await page.wait_for_timeout(40)
                for msg in await page.evaluate(QC_JS) + await page.evaluate(READ_JS, [MIN_TEXT, MIN_CONTRAST]):
                    found.setdefault((name, msg), []).append(round(t, 1))
                shot = out_dir / f"qc-{len(qc_shots):03d}.png"
                await page.screenshot(path=str(shot), timeout=15000)
                qc_shots.append(shot)
                t += STEP
        # one sample alone can be a label flying past; a real fault stays for two or more
        quality += [f"{name} @ {ts[0]:g}s: {msg}" for (name, msg), ts in found.items() if len(ts) > 1]
        quality += await page.evaluate(SPIN_JS)
        await page.close()
        await browser.close()
    return shots, errors, list(dict.fromkeys(spacing)), quality, qc_shots


def contact_sheets(qc_shots, out_dir, columns=6, per_sheet=24):
    """Tile the sampled frames into qc-N.png sheets (big enough to read labels) and drop the single frames."""
    from PIL import Image
    for k in range(0, len(qc_shots), per_sheet):
        group = [Image.open(s).convert("RGB").resize((324, 576)) for s in qc_shots[k:k + per_sheet]]
        sheet = Image.new("RGB", (324 * columns, 576 * -(-len(group) // columns)), "white")
        for i, im in enumerate(group):
            sheet.paste(im, (324 * (i % columns), 576 * (i // columns)))
        sheet.save(out_dir / f"qc-sheet-{k // per_sheet + 1}.png")
    for s in qc_shots:
        s.unlink()


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: python3 scripts/frames.py epNN")
    ep_dir = ROOT / "episodes" / sys.argv[1]
    build = ep_dir / "build"
    resolved = json.loads((build / "episode.resolved.json").read_text(encoding="utf-8"))
    starts = [s["start"] for s in resolved["scenes"]] + [resolved["duration"]]
    times = [(s["id"], round(b - 0.3, 2)) for s, b in zip(resolved["scenes"], starts[1:])]
    caption_times = [(s["id"], round(c[1] - 0.12, 2)) for s in resolved["scenes"] for c in s.get("captions", [])
                     if isinstance(c, list) and len(c) >= 2]
    out_dir = ep_dir / "out" / "frames"
    shutil.rmtree(out_dir, ignore_errors=True)
    out_dir.mkdir(parents=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        subprocess.run(["npm", "i", "--silent", "--prefix", str(tmp), "gsap@3.15.0"], check=True, capture_output=True)
        html = (build / "index.html").read_text(encoding="utf-8")
        html = re.sub(r'https://cdn\.jsdelivr\.net/npm/gsap@[\d.]+/dist/gsap\.min\.js', "node_modules/gsap/dist/gsap.min.js", html)
        html = re.sub(r"<(audio|video)\b[^>]*>(\s*</\1>)?", "", html)
        shutil.copytree(build / "assets", tmp / "assets", dirs_exist_ok=True)
        page = tmp / "index.html"
        page.write_text(html, encoding="utf-8")
        spans = [(s["id"], a, b) for s, a, b in zip(resolved["scenes"], starts, starts[1:])]
        shots, errors, spacing, quality, qc_shots = asyncio.run(shoot(page, times, out_dir, caption_times, spans))
    try:
        from PIL import Image
        thumbs = [Image.open(s).resize((360, 640)) for s in shots]
        sheet = Image.new("RGB", (360 * len(thumbs), 640), "white")
        for i, im in enumerate(thumbs):
            sheet.paste(im, (360 * i, 0))
        sheet.save(out_dir / "contact.png")
        contact_sheets(qc_shots, out_dir)
    except ImportError:
        pass
    print("\n".join(str(s) for s in shots))
    problems = []
    if errors:
        problems.append("page errors:\n" + "\n".join(errors))
    if spacing:
        problems.append("spacing (move the content up or shorten the caption):\n" + "\n".join(spacing))
    if quality:
        problems.append("quality check (fix the drawing or animation in template/index.html):\n" + "\n".join(quality))
    if problems:
        sys.exit("\n".join(problems))


if __name__ == "__main__":
    main()
