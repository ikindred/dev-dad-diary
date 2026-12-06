#!/usr/bin/env python3
"""Screenshot an episode's built page near the end of every scene, so a run can look at each scene before pushing.

  python3 build.py epNN --dry          (writes episodes/epNN/build/index.html with silent placeholder voice)
  python3 scripts/frames.py epNN       -> episodes/epNN/out/frames/NN-<scene>.png (+ contact.png, all scenes in a row)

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


async def shoot(page_path, times, out_dir):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        errors, shots = [], []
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
            await page.close()
        await browser.close()
    return shots, errors


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: python3 scripts/frames.py epNN")
    ep_dir = ROOT / "episodes" / sys.argv[1]
    build = ep_dir / "build"
    resolved = json.loads((build / "episode.resolved.json").read_text(encoding="utf-8"))
    starts = [s["start"] for s in resolved["scenes"]] + [resolved["duration"]]
    times = [(s["id"], round(b - 0.3, 2)) for s, b in zip(resolved["scenes"], starts[1:])]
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
        shots, errors = asyncio.run(shoot(page, times, out_dir))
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
    if errors:
        sys.exit("page errors:\n" + "\n".join(errors))


if __name__ == "__main__":
    main()
