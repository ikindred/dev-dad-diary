"""Writes a rich `sfx` list for an episode from its own beats, so every item that appears on screen has a sound.

  python3 scripts/sfx_from_beats.py ep207          # print the cues
  python3 scripts/sfx_from_beats.py ep207 --write  # replace "sfx" in episodes/ep207/episode.json

Rules: a whoosh at every scene change; every list item / card / step / chip / stamp beat gets its own cue (chips `ding`,
stamps `stamp`, a rattle card `rattle`, sparkle cards `sparkle`, page-turn cards `page`); scenes built around a clock
get a tick-tock for as long as they last; the last scene ends on a `success`. Cues are anchored to captions, so they
follow the voice if it is re-recorded."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build  # noqa: E402

CLOCK_TYPES = {"nightfeed", "cartnight", "minutedial", "tummyclock", "burpclock", "povcard", "duskroom", "shiftq", "bothup", "deskpile"}
ICON_SOUND = {"toy": "rattle", "diaper": "sparkle", "towel": "page", "chest": "boing"}
KEY_SOUND = {"stampAt": "stamp", "chipAt": "ding", "noteAt": "ding", "askAt": "ding", "moveAt": "whoosh",
             "timeAt": "pop", "waveAt": "pop", "leftAt": "ding", "snapAt": "pop", "sentAt": "pop", "bestAt": "sparkle", "pingAt": "ding", "offAt": "whoosh", "editAt": "page", "approveAt": "stamp", "planAt": "ding", "meterAt": "tick", "pickAt": "sparkle", "sendAt": "pop",
             "keysAt": "key", "boldAt": "key", "sortAt": "whoosh", "redAt": "ding", "blockAt": "boing", "circleAt": "scribble",
             "stickerAt": "stamp", "countAt": "tock", "toastAt": "ding"}
# Per-type beat sounds for components whose items do more than appear (offsets in seconds from the item's beat).
# triphone: the tap, the packet zipping up to the hub, the hub's sparkle, the fan-out zip, the landing blip.
ITEM_SOUNDS = {"triphone": [("key", 0), ("zip", 0.1), ("sparkle", 0.55), ("zip", 0.65), ("blip", 1.1), ("ding", 1.15)],
               "tapgrid": [("key", 0), ("pop", 0.18)],
               "triblame": [("pop", 0), ("boing", 0.4)],
               "talkwave": [("pop", 0), ("tick", 0.7)],   # the spoken words land, then turn into a ticked action
               "usagejar": [("ding", 0)]}
# extLogo "bounce-float" (ChatGPT-feature episodes): template/index.html drops the logo in at LOGO_AT 0.35 s after the
# scene starts and it first lands 0.22 s later; a soft boing goes on that landing.
LOGO_LANDING = 0.57
VOL = {"pop": 0.4, "ding": 0.3, "stamp": 0.5, "whoosh": 0.3, "rattle": 0.75, "sparkle": 0.35, "page": 0.3,
       "boing": 0.4, "tick": 0.35, "tock": 0.35, "success": 0.35, "key": 0.45, "zip": 0.4, "blip": 0.45, "scribble": 0.35}


def anchor(scene_id, ref, plus=0.0):
    if isinstance(ref, (int, float)):
        return f"{scene_id}+{ref + plus:g}"
    m = re.fullmatch(r"c(\d+)(?:\+(\d+(?:\.\d+)?))?", ref)
    off = float(m[2] or 0) + plus
    return f"{scene_id}.c{m[1]}" + (f"+{off:g}" if off else "")


def beats(node, key=None, entry=None):
    """Yields (key, ref, entry) for every beat, where entry is the list item (or scene) the beat belongs to."""
    if isinstance(node, dict):
        for k, v in node.items():
            if isinstance(v, str) and (k == "at" or k.endswith("At")):
                yield k, v, entry if entry is not None else node
            elif isinstance(v, (int, float)) and not isinstance(v, bool) and (k == "at" or k.endswith("At")):
                yield k, v, entry if entry is not None else node
            elif isinstance(v, list):
                for item in v:
                    if isinstance(item, dict):
                        yield from beats(item, k, item)
            elif isinstance(v, dict):
                yield from beats(v, k, entry)


def cues_for(source, starts):
    cues = []
    scenes = source["scenes"]
    for i, scene in enumerate(scenes):
        sid = scene["id"]
        cues.append(["whoosh", 0.05 if i == 0 else f"{sid}-0.15", VOL["whoosh"]])
        seen = set()
        for key, ref, entry in beats(scene):
            if key == "cryAt":
                continue
            if key == "at" and scene["type"] in ITEM_SOUNDS:
                for name, off in ITEM_SOUNDS[scene["type"]]:
                    vol = 0.2 if name == "ding" else VOL[name]
                    cues.append([name, anchor(sid, ref, off), vol])
                continue
            name = ICON_SOUND.get(entry.get("icon")) if key == "at" and isinstance(entry, dict) else None
            name = name or KEY_SOUND.get(key) or ("pop" if key == "at" else "pop")
            when = anchor(sid, ref)
            if (name, when) in seen:
                continue
            seen.add((name, when))
            cues.append([name, when, VOL[name]])
            if name == "rattle":  # a second shake
                cues.append(["rattle", anchor(sid, ref, 0.6), 0.55])
        logo = source.get("extLogo") or {}
        if logo.get("scene") == sid and logo.get("motion") == "bounce-float":
            cues.append(["boing", f"{sid}+{LOGO_LANDING:g}", 0.3])
        if scene["type"] in CLOCK_TYPES:
            length = (starts[i + 1] if i + 1 < len(starts) else starts[-1] + 3) - starts[i]
            t, n = 0.4, 0
            while t < length - 0.8:
                cues.append(["tick" if n % 2 == 0 else "tock", f"{sid}+{t:g}", VOL["tick"]])
                t, n = t + 0.8, n + 1
    cues.append(["success", f"{scenes[-1]['id']}.c0+0.3", VOL["success"]])
    return cues


def main():
    ep_id = sys.argv[1]
    d = ROOT / "episodes" / ep_id
    source = json.loads((d / "episode.json").read_text(encoding="utf-8"))
    build.load_env()
    durations, alignments = build.ensure_voice(source, d, need_alignment=build.is_derived(source))
    ep = build.resolve_episode(source, durations, alignments)
    starts = [s["start"] for s in ep["scenes"]] + [ep["duration"]]
    cues = cues_for(source, starts[:-1] + [ep["duration"]])
    print(f"{len(cues)} cues")
    if "--write" not in sys.argv:
        print(json.dumps(cues))
        return
    path = d / "episode.json"
    text = path.read_text(encoding="utf-8")
    body = ",\n".join("    " + json.dumps(c) for c in cues)
    new, n = re.subn(r'"sfx": \[.*?\n  \],', lambda _: '"sfx": [\n' + body + "\n  ],", text, count=1, flags=re.S)
    if n != 1:
        sys.exit("could not find the sfx block")
    json.loads(new)
    path.write_text(new, encoding="utf-8")


if __name__ == "__main__":
    main()
