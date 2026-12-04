"""Scene types for episode.json: the fixed JSON shape of each type and its validation.

validate(scene) returns a list of plain-language errors (empty = fine). build.py runs it before any voice is paid for.
The shapes (and one example each) are documented in README.md; template/index.html draws them. Limits on text length
exist so a line never wraps or overflows the 1080x1920 frame.

Beats: a key named "at" or ending in "At" is seconds from the scene start (a number) or a caption anchor such as
"c2" / "c2+0.35" (start of that scene's caption 2, plus seconds). Anchors are checked here against the caption count.
"""
import re

BEAT = re.compile(r"c(\d+)([+-]\d+(?:\.\d+)?)?")
SCENE_TYPES = ["hook", "day", "app", "cta", "list", "quote", "compare", "stat"]
MAX_SCENES = 10  # the progress bar has one segment per scene

# Keys every scene of a type must have. The four original types are only checked for presence.
REQUIRED = {
    "hook": ["headline", "command", "termAt", "typeAt"],
    "day": ["headline", "lanes", "sleep"],
    "app": ["headline", "name", "sub", "buttons", "taps", "parents", "parentsAt", "bubble"],
    "cta": ["headline", "sub", "small", "subAt", "smallAt"],
    "list": ["headline", "items"],
    "quote": ["quote", "by", "quoteAt", "byAt"],
    "compare": ["headline", "left", "right"],
    "stat": ["headline", "value", "label", "valueAt", "labelAt"],
}
LIMITS = {  # max characters, so text stays on its line(s); (low, high) = allowed entry counts
    "list.items": (2, 5), "list.text": 30, "list.sub": 40,
    "quote.quote": 110, "quote.by": 40, "quote.label": 24,
    "compare.items": (1, 4), "compare.title": 14, "compare.text": 30,
    "app.taps": 2, "cta.headline": 16,
    "stat.value": 8, "stat.label": 40, "stat.affix": 4,
}


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def is_text(value):
    return isinstance(value, str) and bool(value.strip())


class Check:
    """Collects the errors of one scene; every message names the scene and the path to the bad field."""

    def __init__(self, scene):
        self.errors = []
        self.name = f"scene {scene.get('id', '?')} ({scene.get('type', '?')})"
        self.captions = len(scene.get("captions") or [])

    def error(self, path, message):
        self.errors.append(f"{self.name}: {path} {message}")

    def text(self, node, key, path, limit, required=True):
        value = node.get(key) if isinstance(node, dict) else None
        if value is None and not required:
            return
        if not is_text(value):
            return self.error(f"{path}{key}", "must be non-empty text")
        if len(value) > limit:
            self.error(f"{path}{key}", f"is {len(value)} characters, the limit is {limit} (it would overflow the frame)")

    def beat(self, path, value):
        if is_number(value):
            if value < 0:
                self.error(path, f"is {value}: a beat cannot be before the scene starts")
            return
        m = BEAT.fullmatch(value) if isinstance(value, str) else None
        if not m:
            return self.error(path, f"'{value}' is not a beat: use seconds like 1.5, or a caption anchor like 'c2' or 'c2+0.35'")
        if int(m[1]) >= self.captions:
            self.error(path, f"'{value}' points at caption {m[1]} but the scene has {self.captions} (c0..c{self.captions - 1})")

    def has_beat(self, node, key, path):
        """Presence only: the value itself is checked for every 'at' key by check_every_beat."""
        if key not in node:
            self.error(f"{path}{key}", "is missing")

    def entries(self, node, key, path, limits):
        items = node.get(key)
        low, high = limits
        if not isinstance(items, list) or not low <= len(items) <= high:
            self.error(f"{path}{key}", f"must be a list of {low} to {high} entries")
            return []
        return items


def check_every_beat(node, check, path=""):
    """Whatever the type, any 'at' / '...At' key must hold a valid beat."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "at" or key.endswith("At"):
                check.beat(f"{path}{key}", value)
            else:
                check_every_beat(value, check, f"{path}{key}.")
    elif isinstance(node, list):
        for i, value in enumerate(node):
            check_every_beat(value, check, f"{path[:-1]}[{i}].")


def check_list(scene, c):
    for i, item in enumerate(c.entries(scene, "items", "", LIMITS["list.items"])):
        where = f"items[{i}]."
        if not isinstance(item, dict):
            c.error(f"items[{i}]", "must be an object like {\"text\": \"...\", \"at\": \"c0\"}")
            continue
        c.text(item, "text", where, LIMITS["list.text"])
        c.text(item, "sub", where, LIMITS["list.sub"], required=False)
        c.has_beat(item, "at", where)


def check_quote(scene, c):
    c.text(scene, "quote", "", LIMITS["quote.quote"])
    c.text(scene, "by", "", LIMITS["quote.by"])
    c.text(scene, "label", "", LIMITS["quote.label"], required=False)


def check_compare(scene, c):
    for side in ("left", "right"):
        node = scene[side]
        if not isinstance(node, dict):
            c.error(side, "must be an object like {\"title\": \"...\", \"items\": [\"...\"], \"at\": \"c1\"}")
            continue
        c.text(node, "title", f"{side}.", LIMITS["compare.title"])
        c.has_beat(node, "at", f"{side}.")
        for i, item in enumerate(c.entries(node, "items", f"{side}.", LIMITS["compare.items"])):
            if not is_text(item):
                c.error(f"{side}.items[{i}]", "must be non-empty text")
            elif len(item) > LIMITS["compare.text"]:
                c.error(f"{side}.items[{i}]", f"is {len(item)} characters, the limit is {LIMITS['compare.text']}")


def check_stat(scene, c):
    value = scene["value"]
    if not (is_number(value) and value >= 0 or is_text(value)):
        c.error("value", "must be a number (counts up from 0) or short text such as \"2:58\"")
    elif len(str(value)) > LIMITS["stat.value"]:
        c.error("value", f"is {len(str(value))} characters, the limit is {LIMITS['stat.value']}")
    c.text(scene, "label", "", LIMITS["stat.label"])
    for key in ("prefix", "suffix"):
        c.text(scene, key, "", LIMITS["stat.affix"], required=False)


def check_app(scene, c):
    if isinstance(scene["taps"], list) and len(scene["taps"]) > LIMITS["app.taps"]:
        c.error("taps", f"has {len(scene['taps'])} taps, the limit is {LIMITS['app.taps']} (a third log row sits under the speech bubble)")


def check_cta(scene, c):
    visible = re.sub(r"[*_]", "", scene["headline"]) if isinstance(scene["headline"], str) else ""
    if len(visible) > LIMITS["cta.headline"]:
        c.error("headline", f"is {len(visible)} characters, the limit is {LIMITS['cta.headline']} (it wraps into the handle)")


CLIP_FILE = re.compile(r"[\w.-]+\.(mp4|webm|mov)")
CLIP_PLACES = ("card", "full")
MAX_CLIPS = 3


def check_clips(scene, c):
    """Optional on every type: video clips (OpenMotion exports, HyperFrames renders) from episodes/epNN/clips/."""
    clips = scene.get("clips")
    if clips is None:
        return
    if not isinstance(clips, list) or not 1 <= len(clips) <= MAX_CLIPS:
        return c.error("clips", f"must be a list of 1 to {MAX_CLIPS} clips")
    for i, clip in enumerate(clips):
        where = f"clips[{i}]"
        if not isinstance(clip, dict):
            c.error(where, "must be an object like {\"file\": \"thermo.mp4\", \"at\": \"c1\"}")
            continue
        unknown = set(clip) - {"file", "at", "endAt", "place", "from"}
        if unknown:
            c.error(where, f"has unknown keys {sorted(unknown)} (allowed: file, at, endAt, place, from)")
        if not isinstance(clip.get("file"), str) or not CLIP_FILE.fullmatch(clip["file"]):
            c.error(f"{where}.file", "must be a file name like \"thermo.mp4\" (mp4, webm or mov) in the episode's clips/ folder")
        if clip.get("place", "card") not in CLIP_PLACES:
            c.error(f"{where}.place", f"must be one of {list(CLIP_PLACES)}")
        if "from" in clip and not (is_number(clip["from"]) and clip["from"] >= 0):
            c.error(f"{where}.from", "must be seconds into the clip, 0 or more")


CHECKS = {"app": check_app, "cta": check_cta, "list": check_list, "quote": check_quote, "compare": check_compare, "stat": check_stat}


def validate(scene):
    """Errors for one scene (see the module docstring). Needs scene["type"] to be one of SCENE_TYPES."""
    c = Check(scene)
    missing = [key for key in REQUIRED[scene["type"]] if key not in scene]
    if missing:
        return [f"{c.name}: missing {missing}"]
    if "headline" in scene and not is_text(scene["headline"]):
        c.error("headline", "must be non-empty text")
    if scene["type"] in CHECKS:
        CHECKS[scene["type"]](scene, c)
    check_clips(scene, c)
    check_every_beat({k: v for k, v in scene.items() if k != "captions"}, c)
    return c.errors
