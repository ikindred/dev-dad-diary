#!/usr/bin/env python3
"""Screenshot an episode's built page near the end of every scene, so a run can look at each scene before pushing.

  python3 build.py epNN --dry          (writes episodes/epNN/build/index.html with silent placeholder voice)
  python3 scripts/frames.py epNN       -> episodes/epNN/out/frames/NN-<scene>.png (+ contact.png, all scenes in a row)

Spacing check (every frame): fails when visible scene content overlaps the caption box, or when readable content
reaches into the bottom guard (y > 1660, covered by the Reels / TikTok / Shorts username, caption and comment bar).
Caption check (every caption fully up): fails when two caption lines' ink boxes overlap each other, when caption text
leaves the side guard (x 150-930; the Reels like / comment / share rail sits at x≈940-1060), when a caption wraps to
more than 3 lines, or when it touches the Dad Lessons footer.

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


async def shoot(page_path, times, out_dir, caption_times=()):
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
        await page.close()
        await browser.close()
    return shots, errors, list(dict.fromkeys(spacing))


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
        shots, errors, spacing = asyncio.run(shoot(page, times, out_dir, caption_times))
    try:
        from PIL import Image
        thumbs = [Image.open(s).resize((360, 640)) for s in shots]
        sheet = Image.new("RGB", (360 * len(thumbs), 640), "white")
        for i, im in enumerate(thumbs):
            sheet.paste(im, (360 * i, 0))
        sheet.save(out_dir / "contact.png")
    except ImportError:
        pass
    print("\n".join(str(s) for s in shots))
    problems = []
    if errors:
        problems.append("page errors:\n" + "\n".join(errors))
    if spacing:
        problems.append("spacing (move the content up or shorten the caption):\n" + "\n".join(spacing))
    if problems:
        sys.exit("\n".join(problems))


if __name__ == "__main__":
    main()
