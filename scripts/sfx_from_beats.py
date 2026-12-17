"""Writes a rich `sfx` list for an episode from its own beats and motions, so everything that appears or moves on
screen has a sound.

  python3 scripts/sfx_from_beats.py ep207          # print the cues
  python3 scripts/sfx_from_beats.py ep207 --write  # replace "sfx" in episodes/ep207/episode.json

Rules: a whoosh at every scene change; every list item / card / step / chip / stamp beat gets its own cue (chips `ding`,
stamps `stamp`, a rattle card `rattle`, sparkle cards `sparkle`, page-turn cards `page`); every continuous motion in
motions.SOUND_MOTIONS (numbers counting, bars filling, typing, clocks, mics, doodles drawing...) gets a cue train spread
over its real duration; the last scene ends on a `success`. A mix guard keeps at most 3 cues playing at once (the
quietest drops) and ducks tick trains under a stamp or success. Cues are anchored to captions, so they follow the voice
if it is re-recorded."""
import json
import math
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build  # noqa: E402
import motions  # noqa: E402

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
       "boing": 0.4, "tick": 0.35, "tock": 0.35, "success": 0.35, "key": 0.45, "zip": 0.4, "blip": 0.45,
       "count": 0.3, "count-2": 0.3, "count-3": 0.3, "count-4": 0.3, "fill": 0.3, "fill-long": 0.3, "drain": 0.35,
       "hum": 0.15, "ring": 0.35, "swish": 0.3, "plop": 0.35, "bubble": 0.2, "scribble": 0.35, "scribble-short": 0.3}
COUNT_PITCHES = ("count", "count-2", "count-3", "count-4")  # low to high, so a countup climbs
MAX_RATE = 12          # blips or keys per second, at most
MAX_OVERLAP = 3        # cues playing at once, at most
CONTINUOUS = {"hum", "fill", "fill-long", "drain"}
CONTINUOUS_MAX = 0.5   # voice plays at 1.0: continuous sounds stay at least 6 dB under it
TIMER_VOL = 0.2        # a running timer ticks softer than a wall clock
DUPLICATE = 0.06       # a motion cue this close to a beat cue is the same moment
# Repeating kinds: (sound, default period, shortest period so a sound never stacks on itself).
PERIODIC = {"clock": ("tick", 0.8, 0.8), "timer": ("tick", 1.0, 0.5), "wave": ("hum", 1.0, 1.0),
            "ring": ("ring", 1.0, 0.8), "float": ("bubble", 1.2, 0.6)}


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


def beat_cues(source):
    """The per-beat cues: a whoosh per scene, then every beat's own sound."""
    cues = []
    for i, scene in enumerate(source["scenes"]):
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
            name = name or KEY_SOUND.get(key) or "pop"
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
    return cues


def every(a, b, period):
    """a, a+period, ... while there is room before b; always at least one."""
    n = max(1, math.ceil((b - a - 0.2) / period)) if b > a else 1
    return [a + k * period for k in range(n)]


def evenly(a, b, n, rng=None):
    """n times spread across [a, b] (centred in equal slots), each nudged up to +-15% of a slot when rng is given."""
    slot = (b - a) / n
    return [a + slot * (k + 0.5) + (rng.uniform(-0.15, 0.15) * slot if rng else 0) for k in range(n)]


def train(kind, a, b, x, seed):
    """-> [(sound, seconds, volume)] for one motion window [a, b] (film seconds); x as in motions.windows()."""
    if kind == "countup":
        steps = max(1, int(x or 24))
        blips, last = [], -1.0
        for k in range(1, steps):
            t = a + (b - a) * k / steps
            if t - last >= 1 / MAX_RATE - 1e-6:
                blips.append((COUNT_PITCHES[min(3, 4 * k // steps)], t, VOL["count"]))
                last = t
        return blips + [("ding", b, VOL["ding"])]
    if kind == "typing":
        span = max(0.12, b - a)
        n = max(1, min(round((x or span / 0.06) / 2), math.floor(span * MAX_RATE) or 1))
        return [("key", t, VOL["key"]) for t in evenly(a, a + span, n, random.Random(seed))]
    if kind in PERIODIC:
        name, period, shortest = PERIODIC[kind]
        period = max(shortest, x or period)
        vol = TIMER_VOL if kind == "timer" else VOL[name]
        return [("tock" if kind == "clock" and k % 2 else name, t, vol) for k, t in enumerate(every(a, b, period))]
    if kind == "fill":
        return [("fill-long" if b - a >= 1.0 else "fill", a, VOL["fill"])]
    one = {"drain": "drain", "draw": "scribble" if b - a >= 0.8 else "scribble-short", "scroll": "swish", "drop": "plop"}
    return [(one[kind], a, VOL[one[kind]])]


def anchor_at(scene, t):
    """Film time t -> an anchor on the latest caption at or before it (else the scene start), so it follows the voice."""
    caps = [(i, c[0]) for i, c in enumerate(scene.get("captions") or []) if c[0] <= t + 1e-9]
    if caps:
        i, c0 = caps[-1]
        off = round(t - c0, 2)
        return f"{scene['id']}.c{i}" + (f"+{off:g}" if off else "")
    return f"{scene['id']}+{round(t - scene['start'], 2):g}"


def motion_cues(resolved, taken):
    """Cue trains for every motion in the film, skipping any that land on a beat cue already in `taken` (film seconds)."""
    cues = []
    for scene, kind, el, a, b, x in motions.episode_motions(resolved):
        for name, t, vol in train(kind, a, b, x, f"{scene['id']}:{el}:{a:.2f}"):
            if not any(abs(t - u) < DUPLICATE for u in taken):
                cues.append([name, anchor_at(scene, t), vol, True])
    return cues


def mix(cues, resolved):
    """The mix guard. cues: [name, anchor, volume, is_motion]. Caps continuous sounds under the voice, ducks ticks under
    a stamp or success, and keeps at most MAX_OVERLAP playing at once (the quietest drops; on a tie a motion cue drops
    before a beat cue, and the newest before one already playing)."""
    by_id = {s["id"]: s for s in resolved["scenes"]}
    timed = sorted(([build.cue_time(c[1], by_id), *c] for c in cues), key=lambda c: c[0])
    loud = [(t, t + build.SFX_DURATION[n]) for t, n, *_ in timed if n in ("stamp", "success")]
    kept = []
    for t, name, at, vol, is_motion in timed:
        vol = min(vol, CONTINUOUS_MAX) if name in CONTINUOUS else vol
        if name in ("tick", "tock") and any(a <= t < b for a, b in loud):
            vol = round(vol * 0.5, 3)
        cue = (t, t + build.SFX_DURATION[name], name, at, vol, is_motion)
        playing = [k for k in kept if k[1] > t]
        if len(playing) >= MAX_OVERLAP:
            quietest = min(playing + [cue], key=lambda k: (k[4], not k[5], -k[0]))  # ties: a motion cue, the newest
            if quietest is cue:
                continue
            kept.remove(quietest)
        kept.append(cue)
    return [[name, at, vol] for _, _, name, at, vol, _ in kept]


def cues_for(source, resolved):
    """source: the episode.json as written; resolved: build.resolve_episode(source, ...) (for timings)."""
    by_id = {s["id"]: s for s in resolved["scenes"]}
    beat = beat_cues(source) + [["success", f"{source['scenes'][-1]['id']}.c0+0.3", VOL["success"]]]
    taken = [build.cue_time(at, by_id) for _, at, _ in beat]
    return mix([c + [False] for c in beat] + motion_cues(resolved, taken), resolved)


def main():
    ep_id = sys.argv[1]
    d = ROOT / "episodes" / ep_id
    source = json.loads((d / "episode.json").read_text(encoding="utf-8"))
    build.load_env()
    durations, alignments = build.ensure_voice(source, d, need_alignment=build.is_derived(source))
    ep = build.resolve_episode(source, durations, alignments)
    cues = cues_for(source, ep)
    print(f"{len(cues)} cues")
    if "--write" not in sys.argv:
        print(json.dumps(cues))
        return
    path = d / "episode.json"
    text = path.read_text(encoding="utf-8")
    body = ",\n".join("    " + json.dumps(c) for c in cues)
    # the block ends "  ]," or, when "sfx" is the last key, "  ]"
    new, n = re.subn(r'"sfx": \[.*?\n  \](,?)\n', lambda m: '"sfx": [\n' + body + "\n  ]" + m.group(1) + "\n", text, count=1, flags=re.S)
    if n != 1:
        sys.exit("could not find the sfx block")
    json.loads(new)
    path.write_text(new, encoding="utf-8")


if __name__ == "__main__":
    main()
