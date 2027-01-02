#!/usr/bin/env python3
"""Build one Dev Dad Diary episode: episode.json -> voice -> timings -> index.html -> render -> loudnorm -> preview.

Usage: python3 build.py ep01 [--html-only | --dry]
  --dry  silent stand-in voice (no ElevenLabs credits, never touches voice/), html, and a contact sheet of frames
Outputs: episodes/ep01/out/ep01.mp4 (final, -14 LUFS), ep01-preview.mp4 (crf 28, < 50 MB) and ep01-thumbnail.jpg.
The thumbnail (template/thumbnail.html, filled from the optional "thumbnail" key) is also burned into frame 0 of the mp4:
TikTok and Instagram default the cover to the first frame. YouTube takes the jpg (publish.py sends it to Upload-Post).
Needs: node/npx, ffmpeg, ffprobe. Voice generation needs ELEVENLABS_API_KEY + ELEVENLABS_VOICE_ID
(environment, or a gitignored .env in the repo root).

Scenes: 1 to 10, any order, of the types in scenes.py (hook day app cta list quote compare stat); scenes.py holds each
type's fields and validation, template/index.html draws them. epNN is a published episode; _name (episodes/_demo) is a
local scratch episode that the build workflow never touches.

episode.json timing has two modes, one per episode, never mixed:
  explicit  every scene has "start", "voice": {"start", "text"} and captions as [start, end, "text"],
            plus a top-level "duration". Used by ep01 (hand-timed to its takes).
  derived   scenes have neither "start" nor "voice"; captions are "text" or {"say": spoken, "show": on-screen}.
            The script is the captions' spoken text. Scene starts, caption times and duration come from the
            ElevenLabs character timestamps of each take.
Anchors work in both modes. A beat ("at" or any key ending in "At") is seconds from its scene start, or
"c2" / "c2+0.35" = start of that scene's caption 2, plus seconds. An sfx time is absolute seconds, or
"day" / "day-0.15" / "day.c0+0.15" = that scene's start, or its caption 0, plus seconds.
Optional "thumbnail": {"headline", "command", "cards": [[label, value], ...] (max 3), "note"}; every field is optional,
the headline defaults to the first scene headline (or the title). It only draws frame 0 and the jpg.
Optional "series" ("tt" Tiny Toes, the default; "adh" AI Dad Hacks; "dl" Dad Lessons), all in the doodle look except Tiny Toes
EP 01 and EP 02 (kinetic, as posted), "theme" to override the look,
and "seriesNumber" (the number on the series pill; defaults to "number").
Optional "hold" on a scene of a derived episode: the scene stays up at least that many seconds.
Optional "clips" on any scene: muted video layers from episodes/epNN/clips (OpenMotion exports, HyperFrames renders),
see scenes.py and README.md; place_clips() turns their beats into film times.
Optional top-level keys that never reach the video: "caption" and "posts" (post text, see posts.py), and
"locked": true, which marks a published episode: build.py and the build workflow both refuse to rebuild it.
"""
import base64
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

import motions
import posts
import scenes as scene_types

ROOT = Path(__file__).resolve().parent
TEMPLATE = ROOT / "template"
STORY_MAX_CUT, STORY_CARD = 25, 3.5  # seconds of episode in the Story teaser, then the end card
HYPERFRAMES = "hyperframes@0.10.10"  # pinned so re-renders stay identical
EPISODE_ID = r"ep\d{2,}|_[a-z][a-z0-9]*"  # epNN is published; _name (e.g. _demo) is a local-only scratch episode
# Play length per SFX cue (seconds), as tuned in the ep01 template; tails past this are cut.
SFX_DURATION = {"whoosh": 0.39, "key": 0.3, "pop": 0.32, "tick": 0.15, "success": 1.4, "ding": 1.6,
                "page": 1.11, "scribble": 1.0, "scribble-short": 0.6,
                "rattle": 0.7, "boing": 0.55, "sparkle": 0.7, "stamp": 0.4, "tock": 0.15,
                "zip": 0.35, "blip": 0.4,
                # motion sounds from scripts/make_sfx.py (see motions.py)
                "count": 0.09, "count-2": 0.09, "count-3": 0.09, "count-4": 0.09, "fill": 0.6, "fill-long": 1.4,
                "drain": 0.9, "hum": 1.0, "ring": 0.6, "swish": 0.25, "plop": 0.2, "bubble": 0.12}
MOTION_PAD = 0.1  # a motion's sound may start this much before or end this much after it
# Derived-mode pacing (seconds), taken from how ep01 was cut.
VOICE_LEAD = 0.2  # scene start -> first word
SCENE_GAP = 0.25  # end of a take -> next scene start
TAIL = 1.5        # end of the last take -> end of the film
BEAT = scene_types.BEAT
CUE = re.compile(r"([a-z][a-z0-9]*)(?:\.c(\d+))?([+-]\d+(?:\.\d+)?)?")
TARGET_LUFS, TRUE_PEAK, LRA = -14, -1.5, 11
PREVIEW_CRF = 28
PREVIEW_MAX_BYTES = 50 * 1024 * 1024  # Telegram bot upload limit
ELEVENLABS_MODEL = "eleven_multilingual_v2"  # default; an episode may pick another with "voiceModel"
VOICE_MODELS = {"eleven_multilingual_v2", "eleven_v3", "eleven_v4"}
TAG_MODELS = {"eleven_v3", "eleven_v4"}  # models that read [audio tags] as directions instead of saying them
V3_STABILITY = {0.0, 0.5, 1.0}  # eleven_v3 presets: creative, natural, robust
AUDIO_TAG = re.compile(r"\[[A-Za-z][A-Za-z ,\-']*\]\s*")  # [excited], [Quick, light, playful pace]
V4_SETTINGS = {"stability", "similarity"}  # eleven_v4 uses these two; pace and emotion come from audio tags
ALIGNMENT_KEYS = ("characters", "character_start_times_seconds", "character_end_times_seconds")
THUMB_KEYS = {"headline", "command", "cards", "note"}
# Look of the whole film. "kinetic" is the original Tiny Toes look; "doodle" is the AI Dad Hacks look (Shantell Sans,
# ink-outlined cards, logo header, series pill, Clawd).
THEMES = ("doodle", "kinetic")
SERIES_THEME = {"tt": "doodle", "adh": "doodle", "dl": "doodle"}  # each series has its own look; "theme" in episode.json overrides it


KINETIC_TT = {1, 2}  # Tiny Toes EP 01 and EP 02 were posted in the kinetic look and keep it; EP 03 on is doodle (2026-12-07)


def theme_of(ep):
    if ep.get("theme"):
        return ep["theme"]
    if ep.get("series", DEFAULT_SERIES) == "tt" and ep.get("number") in KINETIC_TT:
        return "kinetic"
    return SERIES_THEME.get(ep.get("series", DEFAULT_SERIES), "doodle")
# Series pill (doodle theme, top right): label and pill colour. Episode ids stay global (epNN); the pill shows
# "seriesNumber" if set, else "number".
# Each series has its own pill color; "numColor" is the episode number on the pill, "footer" a line on every frame.
SERIES = {"tt": {"label": "TINY TOES", "color": "#0b6e75", "numColor": "#e9a23b"},
          "adh": {"label": "AI DAD HACKS", "color": "#15191c", "numColor": "#e9a23b"},
          "dl": {"label": "DAD LESSON", "color": "#e2735a", "numColor": "#15191c",
                 "footer": "Batay sa research · Hindi kapalit ng payo ng pedia"}}
RESEARCHED = {"adh", "dl"}  # series whose claims must be sourced and separately reviewed (check_verified)
FRESH = {"adh", "dl"}       # series whose episodes each get their own scene types (check_fresh)
STANDALONE = {"adh", "dl"}  # series whose endings never tease the next episode (check_continuity)
DEFAULT_SERIES = "tt"
THUMB_MAX_CARDS = 3
CLIP_MAX_BYTES = 25_000_000  # clips live in git; OpenMotion / HyperFrames exports of a few seconds fit easily
CLIP_MIN_SECONDS = 0.3


def fail(message):
    sys.exit(f"build.py: {message}")


def run(cmd, **kwargs):
    return subprocess.run([str(c) for c in cmd], check=True, **kwargs)


def load_env():
    """Read KEY=VALUE lines from .env without overriding the real environment (CI secrets win)."""
    env_file = ROOT / ".env"
    if not env_file.exists():
        return
    for line in env_file.read_text().splitlines():
        key, sep, value = line.strip().partition("=")
        if sep and key and not key.startswith("#"):
            os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


def spoken(caption):
    return caption["say"] if isinstance(caption, dict) else caption


def untagged(text):
    return AUDIO_TAG.sub("", text)


VOICE_DEFAULTS_FILE = ROOT / "voice.json"  # channel voice defaults for derived episodes
LEGACY_VOICE = {"model": ELEVENLABS_MODEL, "settings": None, "takes": "scene"}  # explicit episodes (ep01) keep this
TAKE_MODES = {"single", "scene"}
SINGLE_TAKE_MAX_CHARS = 5000  # one ElevenLabs request; longer scripts use "voiceTakes": "scene"
SINGLE_LEAD, SINGLE_GAP = 0.15, 0.0  # a single take already carries its own pauses between scenes


def voice_defaults():
    if not VOICE_DEFAULTS_FILE.exists():
        return LEGACY_VOICE
    return {**LEGACY_VOICE, **json.loads(VOICE_DEFAULTS_FILE.read_text(encoding="utf-8"))}


def voice_config(ep):
    """Model, settings, take mode and optional own recording: the episode's keys over voice.json (derived episodes)."""
    base = voice_defaults() if is_derived(ep) else LEGACY_VOICE
    model = ep.get("voiceModel", base["model"])
    inherited = base.get("settings") if model == base["model"] else None  # defaults are tuned for their own model
    return {"model": model, "settings": ep.get("voiceSettings", inherited),
            "takes": ep.get("voiceTakes", base.get("takes", "scene")), "file": ep.get("voiceFile")}


def voice_model(ep):
    return voice_config(ep)["model"]


def single_take(ep):
    cfg = voice_config(ep)
    return is_derived(ep) and (cfg["file"] is not None or cfg["takes"] == "single")


def shown(caption):
    return caption["show"] if isinstance(caption, dict) else caption


def is_derived(ep):
    return not any("start" in scene for scene in ep["scenes"])


def script(scene):
    return scene["voice"]["text"] if "voice" in scene else " ".join(spoken(c) for c in scene["captions"])


# Optional top-level "voiceSettings": our key -> (ElevenLabs voice_settings key, min, max).
VOICE_SETTINGS = {"speed": ("speed", 0.7, 1.2), "stability": ("stability", 0.0, 1.0),
                  "similarity": ("similarity_boost", 0.0, 1.0), "style": ("style", 0.0, 1.0)}


def check_voice_settings(settings, model=ELEVENLABS_MODEL):
    """-> errors for the optional "voiceSettings" object (eleven_v3 takes only a stability preset)."""
    if settings is None:
        return []
    if not isinstance(settings, dict) or not settings:
        return ["voiceSettings must be a non-empty object like {\"speed\": 1.1, \"stability\": 0.35}"]
    errors = []
    for key, value in settings.items():
        if key not in VOICE_SETTINGS:
            errors.append(f"voiceSettings.{key}: unknown key (use {', '.join(VOICE_SETTINGS)})")
            continue
        _api, low, high = VOICE_SETTINGS[key]
        if not (isinstance(value, (int, float)) and not isinstance(value, bool) and low <= value <= high):
            errors.append(f"voiceSettings.{key} must be a number from {low:g} to {high:g}")
    if model == "eleven_v4" and isinstance(settings, dict):
        errors += [f"voiceSettings.{k}: not supported by eleven_v4 (use stability and similarity, and audio tags for pace)"
                   for k in settings if k in VOICE_SETTINGS and k not in V4_SETTINGS]
    if model == "eleven_v3" and isinstance(settings, dict):
        errors += [f"voiceSettings.{k}: not supported by eleven_v3 (use stability, and audio tags for delivery)"
                   for k in settings if k in VOICE_SETTINGS and k != "stability"]
        if settings.get("stability", 0.5) not in V3_STABILITY:
            errors.append("voiceSettings.stability for eleven_v3 must be 0 (creative), 0.5 (natural) or 1 (robust)")
    return errors


def check_voice_model(ep):
    """-> errors for "voiceModel" and for [audio tags] in the script."""
    model = voice_model(ep)
    if model not in VOICE_MODELS:
        return [f"voiceModel must be one of {sorted(VOICE_MODELS)}, got {model!r}"]
    errors = []
    for scene in ep["scenes"]:
        for caption in scene["captions"] if is_derived(ep) else []:
            said = spoken(caption)
            if not AUDIO_TAG.search(said):
                continue
            if model not in TAG_MODELS:
                errors.append(f"scene {scene['id']}: audio tag in {said!r} needs \"voiceModel\": \"eleven_v3\" or \"eleven_v4\" (other models read it aloud)")
            elif not isinstance(caption, dict) or "[" in caption["show"]:
                errors.append(f"scene {scene['id']}: a caption with an audio tag must be {{\"say\": \"[tag] ...\", \"show\": \"... without the tag\"}}")
            elif not untagged(said).strip():
                errors.append(f"scene {scene['id']}: caption {said!r} is only tags; it needs words")
    return errors


def api_voice_settings(settings):
    """ElevenLabs voice_settings for a take, or None to use the voice's saved defaults."""
    if not settings:
        return None
    return {**{VOICE_SETTINGS[k][0]: v for k, v in settings.items()}, "use_speaker_boost": True}


PRONOUNCE = json.loads((ROOT / "pronounce.json").read_text(encoding="utf-8"))  # word -> IPA, for every new take
PRONOUNCE_WORD = re.compile(r"(?<![\w/-])(" + "|".join(map(re.escape, sorted(PRONOUNCE, key=len, reverse=True))) + r")(?![\w/-])", re.I)


def pronounced(text, model):
    """The text sent to ElevenLabs: words in pronounce.json become inline /IPA/, which only TAG_MODELS read."""
    return PRONOUNCE_WORD.sub(lambda m: f"/{PRONOUNCE[m.group(1).lower()]}/", text) if model in TAG_MODELS else text


def script_alignment(alignment, text, model, audio):
    """Timestamps of the pronounced text, mapped back onto the script so captions and scene cuts still line up."""
    if pronounced(text, model) == text or not alignment:
        return alignment
    timed = "".join(alignment["characters"])
    if timed in (text, untagged(text)):
        return alignment
    for base in (text, untagged(text)):
        if timed != pronounced(base, model):
            continue
        starts, ends = alignment["character_start_times_seconds"], alignment["character_end_times_seconds"]
        new_starts, new_ends, at, sent_at = [], [], 0, 0
        for m in PRONOUNCE_WORD.finditer(base):
            plain, size, word = m.start() - at, len(pronounced(m.group(), model)), len(m.group())
            new_starts += starts[sent_at:sent_at + plain]
            new_ends += ends[sent_at:sent_at + plain]
            sent_at += plain
            a, b = starts[sent_at], ends[sent_at + size - 1]
            new_starts += [round(a + (b - a) * i / word, 3) for i in range(word)]
            new_ends += [round(a + (b - a) * (i + 1) / word, 3) for i in range(word)]
            at, sent_at = m.end(), sent_at + size
        return {"characters": list(base), "character_start_times_seconds": new_starts + starts[sent_at:],
                "character_end_times_seconds": new_ends + ends[sent_at:]}
    # ElevenLabs timed some other form of the IPA: align the finished audio with the plain script instead
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "take.mp3"
        path.write_bytes(audio)
        return force_align(path, untagged_text(text))


def voice_take(synth, text, settings, model):
    audio, alignment = synth(pronounced(text, model), settings, model)
    return audio, script_alignment(alignment, text, model, audio)


def take_digest(scene, settings, model=ELEVENLABS_MODEL):
    """Changes when the spoken text, the voice settings or the model change, so the take is re-voiced. With the
    defaults it is the hash of the text alone, so takes voiced before these options existed stay valid."""
    text = pronounced(script(scene), model)
    if settings:
        text += "\n" + json.dumps(settings, sort_keys=True)
    if model != ELEVENLABS_MODEL:
        text += "\nmodel=" + model
    return hashlib.sha256(text.encode()).hexdigest()


def check_shape(ep):
    """Structure checks that need no timings; runs before any voice is paid for."""
    scenes = ep.get("scenes", [])
    if not isinstance(scenes, list) or not 1 <= len(scenes) <= scene_types.MAX_SCENES:
        fail(f"'scenes' must be a list of 1 to {scene_types.MAX_SCENES} scenes")
    for s in scenes:
        if not isinstance(s, dict):
            fail(f"each scene must be an object, got {s!r}")
        if s.get("type") not in scene_types.SCENE_TYPES:
            fail(f"scene {s.get('id', '?')}: type must be one of {scene_types.SCENE_TYPES}, got {s.get('type')!r}")
    if not isinstance(ep.get("number"), int) or not ep.get("title"):
        fail("episode needs an integer 'number' and a 'title'")
    errors = check_look(ep) + check_verified(ep) + check_adh_caption(ep) + check_dl(ep) + check_ai_tool(ep)
    guides = [s["guide"].get("motion") for s in scenes if isinstance(s.get("guide"), dict)]
    if len(guides) != len(set(guides)):
        errors.append("the guide character never moves the same way twice: give each scene's guide its own motion")
    for s in scenes:
        if "hold" in s and not (isinstance(s["hold"], (int, float)) and not isinstance(s["hold"], bool) and 0 < s["hold"] <= 30):
            errors.append(f"scene {s.get('id', '?')}: hold must be seconds, above 0 and at most 30")
        elif "hold" in s and "start" in s:
            errors.append(f"scene {s.get('id', '?')}: hold only works with derived timing (no 'start')")
    if errors:
        fail("; ".join(errors))
    if len({s.get("id") for s in scenes}) != len(scenes) or not all(re.fullmatch(r"[a-z][a-z0-9]*", s.get("id", "")) for s in scenes):
        fail("scene ids must be unique and match [a-z][a-z0-9]* (they name voice files and sfx anchors)")
    if len({"start" in s for s in scenes}) != 1:
        fail("mixed timing: either every scene has 'start' (explicit) or none does (derived)")
    derived = is_derived(ep)
    if not derived and not isinstance(ep.get("duration"), (int, float)):
        fail("explicit timing needs a top-level 'duration'")
    for s in scenes:
        captions = s.get("captions") or fail(f"scene {s['id']}: needs at least one caption")
        if derived:
            if "voice" in s:
                fail(f"scene {s['id']}: derived timing takes the script from captions; remove 'voice'")
            if not all(isinstance(c, str) and c.strip() or isinstance(c, dict) and str(c.get("say", "")).strip() and "show" in c for c in captions):
                fail(f"scene {s['id']}: derived captions must be text or {{'say', 'show'}}")
        else:
            if not all(isinstance(c, list) and len(c) == 3 for c in captions):
                fail(f"scene {s['id']}: explicit captions must be [start, end, text]")
            if not isinstance(s.get("voice", {}).get("start"), (int, float)) or not str(s["voice"].get("text", "")).strip():
                fail(f"scene {s['id']}: explicit timing needs voice.start and voice.text")
        errors = scene_types.validate(s)
        if errors:
            fail("\n  ".join(errors))
    for cue in ep.get("sfx", []):
        if len(cue) != 3 or cue[0] not in SFX_DURATION or not (TEMPLATE / "assets/sfx" / f"{cue[0]}.wav").exists():
            fail(f"bad sfx cue {cue}: expected [name, time, volume] with a known name")
    if not (TEMPLATE / "assets" / ep["music"]["file"]).exists():
        fail(f"music file not found: {ep['music']['file']}")
    cfg = voice_config(ep)
    errors = check_voice_model(ep) or check_voice_settings(cfg["settings"], cfg["model"])
    if cfg["takes"] not in TAKE_MODES:
        errors.append(f"voiceTakes must be one of {sorted(TAKE_MODES)}, got {cfg['takes']!r}")
    if cfg["file"] is not None and not (derived and isinstance(cfg["file"], str) and re.fullmatch(r"[\w.-]+\.(mp3|wav|m4a)", cfg["file"])):
        errors.append("voiceFile must be a file name like \"my-take.mp3\" next to episode.json, in a derived episode")
    if single_take(ep) and len(" ".join(script(s) for s in scenes)) > SINGLE_TAKE_MAX_CHARS:
        errors.append(f"the script is over {SINGLE_TAKE_MAX_CHARS} characters for one take; set \"voiceTakes\": \"scene\"")
    if errors:
        fail("; ".join(errors))
    errors = check_thumbnail(ep.get("thumbnail"))
    if errors:
        fail("; ".join(errors))
    errors, warnings = posts.validate(ep)
    if errors:
        fail("; ".join(errors))
    for warning in warnings:
        print(f"warning: {warning}")


TAGS_PER_EPISODE = 5
LONG_FILM = 180  # seconds: the YouTube Shorts limit; longer still renders but posts as a regular video


DEAD_AIR = 5.0  # seconds of narration over a screen where nothing new appears


def _beats(node):
    """Every resolved beat (seconds from the scene start) in a scene, captions aside."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "captions":
                continue
            if (key == "at" or key.endswith("At")) and isinstance(value, (int, float)):
                yield value
            else:
                yield from _beats(value)
    elif isinstance(node, list):
        for value in node:
            yield from _beats(value)


# These types spread their own animation across the scene's length (typing, lines, counters), so they have no beats.
SELF_PACED = {"heleq", "helepov", "helenorm", "helesteps", "helesame", "heledrowsy", "helesafe", "heletier", "helerefs", "helecard", "algq", "algwhy", "algcheck", "algday", "algstamp", "algdo", "algtier", "algrefs", "algcard", "subq", "subpov", "subwhy", "subbawal", "subrules", "subbatt", "subtier", "subrefs", "subcard", "chat", "title", "counter", "storybook", "payoff", "outro", "lockscreen", "nightlog", "toolrun", "stickies", "call", "voicenote", "fridge", "battery", "photochat", "mealboard", "receipt", "budgetbar", "askcard", "shirtspot", "splitflow", "facegrid", "flagstack", "refcard", "pediacard", "povcard", "bagspread", "snapask", "packcheck", "nightmorning", "seesaw", "taskpile", "voicecup", "dutyboard", "sendshot", "memjar", "monthcal", "nightmic", "letterfold", "onehand", "armmic", "standup3", "callread", "checkcry", "duskroom", "ruleof3", "cuebaby", "monthpath", "soothekit", "breakcard", "alertladder", "shelfrefs", "heartnote", "swirlhook", "feedscroll", "agegate", "swapcards", "lolacall", "pinboard", "stethnote", "hichook", "threadhead", "normalnote", "feedpause", "sourcescan", "flagsplit", "refclip", "armscard", "pagestuck", "cribside", "explain3", "quizcard", "pathook", "airbelly", "burphold", "burpclock", "bikelegs", "pediaalarm", "tickrefs", "wavebye", "aislewin", "listscraps", "doormic", "aislesort", "startlepov", "nightsearch", "moroname", "triggertiles", "fadecurve", "swaddlecheck", "stoplight", "stamprefs", "nightlight", "shiftq", "bothup", "couchmic", "shiftbar", "phonepeek", "qrbeam", "approvetap", "laptopawake", "packmyth", "cartnight", "shotpick", "unitrank", "nightfeed", "watchloop", "firstping", "okfirst", "lidshut", "repopick", "strollerwalk", "branchcard", "fridgenote", "lolabuzz", "walkmic", "sitsheet", "hotdraft", "sinkstack", "pastecalm", "tonedial", "deskpile", "micplan", "searchtabs", "datetrail", "qflip", "whovoice", "napdesk", "connplug", "scriptvoice", "hopcut", "minutedial", "matcry", "musclemap", "tummyclock", "trickgrid", "awakerule", "headcheck", "matrefs", "chesthug", "powdermyth", "balotbaby", "sweatpore", "rashmap", "coolkit", "skipshelf", "rashtiers", "sampayrefs", "breezecard", "diaperpeek", "changemat", "daystrip", "milkpair", "swatchfan", "alarmswatch", "wipesrefs", "cleancard", "vibelist", "shnscroll", "cablelink", "vibeprompt", "finetags", "stumphook", "cordworry", "airfold", "spongebath", "stumpdays", "navelalarm", "kitrefs", "navelcard", "twominds", "twosetup", "nightsend", "assignlist", "nightcheck", "mcardq", "linkonce", "brewsend", "optpick", "exportduo", "printpage", "capswitch", "bookprompt", "qaloop", "pdfdrop", "rcptfan", "snapstack", "sheetask", "cellgrid", "weekloop", "billq", "billprompt", "boardbuild", "pinhome", "wgtcatch", "askloop", "nlinkset", "famprompt", "pagebuild", "shareedit", "learnq", "waveicon", "tutorsay", "hushmode", "recapflip", "grabhand", "dayclock", "lidrule", "planbadge", "reviewgate", "retypestack", "remembernote", "nightask", "memtopics", "memoff", "tlclaim", "langpick", "kyramic", "hatilist", "micwave", "tabdoc", "gcflood", "docprompt", "tabfill", "linkshare", "qwcold", "qwswitch", "qwkeyhold", "qwspeak", "qwrules", "cpjam", "cpdash", "cpask", "cpdoc", "cppark", "scamq", "shotguard", "redask", "flagpins", "antiscam", "ctrfirst", "pdfpick", "clauseask", "pagecite", "askclient", "plkq", "plkwave", "plkplan", "plkstall", "plkleft", "kpq", "kpconn", "kpplug", "kpslash", "kpdocx", "toothmyth", "droolbib", "toothtime", "nocause", "gumsigns", "coolring", "toothalarm", "toothrefs", "smilecard", "triblame", "tapgrid", "triphone", "zerodrop", "lolacup", "milkfill", "eggtummy", "scoopcheck", "sunswitch", "cupday", "wetalarm", "jugrefs", "bottlecard", "soloclick", "talkwave", "sheetsnap", "calslide", "circlehint", "holdup", "usagejar", "eyeq", "crossnap", "eyelearn", "foldpeek", "whycheck", "eyealarm", "eyerefs", "peekcard", "spotq", "chestnap", "skullmap", "pulsefeel", "spotclose", "domealarm", "bonnetrefs", "palmcard", "breathq", "cribwatch", "pausewave", "noisecheck", "calmcheck", "lungalarm", "mobilerefs", "breathcard", "flatq", "crownpat", "platemap", "pillowx", "turnweek", "tiltflag", "quiltrefs", "cuddlecard", "sabinila", "downup", "crymeter", "bigverdict", "cribbreak", "crytalk", "verdictrefs", "lolahug", "ulanq", "rainpane", "dropscope", "splashstamp", "sinksuds", "umbreltier", "puddlerefs", "payongcard", "bumpcount", "mirrorpeek", "twinbumps", "bumpclock", "dodont", "skinladder", "soaprefs", "kisscard", "flakepov", "towelhair", "capnamed", "softbrush", "nopickx", "hairgrow", "capflags", "combrefs", "brushcard", "andq", "walkwhy", "walkcheck", "walkhazard", "walkstamp", "walkswap", "walktier", "wheelrefs", "walkcard", "tintq", "lolawindow", "bilidown", "lightlook", "sunnope", "feedclock", "tintflags", "lamprefs", "glowcard", "tearq", "mutamorn", "ductmap", "cottonsteps", "swabmaybe", "ductyear", "eyetiers", "tissuerefs", "eyecard", "bigkisq", "pusodwhy", "holecheck", "closeyears", "bandstamp", "letbe", "bulgetier", "sashrefs", "pusodcard", "kukoq", "kukonap", "wavehand", "trimtools", "naptrim", "tippress", "nailcal", "nailtiers", "clipperrefs", "kukocard", "tihayaq", "cribnight", "posecards", "pipeslide", "barecrib", "roomnear", "rollboth", "sleeptiers", "moonrefs", "tihayacard", "wikaq", "wikawhy", "wikacheck", "wikawords", "wikastamp", "wikatalk", "wikatier", "wikarefs", "wikacard", "halikq", "halikwhy", "halikcheck", "halikheal", "halikstamp", "halikdo", "haliktier", "halikrefs", "halikcard", "tsupq", "tsupcry", "tsupwhen", "tsupnap", "tsupfeed", "honeyx", "tsupsafe", "tsuptiers", "tsuprefs", "tsupcard", "pjq", "pjshelf", "pjrules", "pjnight", "pjcarry", "paligoq", "pawisdad", "tubweek", "toptail", "elbowdip", "handstay", "tubtiers", "bubblerefs", "towelcard", "dilaq", "dilapov", "dilavs", "dilawipe", "dilawhy", "dilamom", "dilatiers", "dilarefs", "dilacard", "tbiq", "tbiwhy", "tbicheck", "tbivs", "tbistamp", "tbido", "tbitier", "tbirefs", "tbicard", "tgtq", "tgtwhy", "tgtcheck", "tgthours", "tgtstamp", "tgtdo", "tgttier", "tgtrefs", "tgtcard", "lmgq", "lmgwhy", "lmgcheck", "lmgfeel", "lmgstamp", "lmgdo", "lmgtier", "lmgrefs", "lmgcard", "skgq", "skgwhy", "skgcheck", "skgage", "skgstamp", "skgdo", "skgtier", "skgrefs", "skgcard", "sakq", "sakwhy", "sakcheck", "sakshield", "sakstamp", "sakdo", "saktier", "sakrefs", "sakcard", "tngq", "tngwhy", "tngcheck", "tngrisk", "tngstamp", "tnghold", "tngtier", "tngrefs", "tngcard", "cerq", "cerwhy", "cercheck", "cerrisk", "cerstamp", "cerdo", "certier", "cerrefs", "cercard", "sapatq", "sapatpov", "sapatcue", "sapatfeed", "sapatdiaper", "sapatweigh", "sapattiers", "sapatrefs", "sapatcard", "layoq", "layopov", "layoage", "layowhy", "layopeek", "layobye", "layotier", "layorefs", "layocard", "sldq", "sldpov", "sldage", "sldsigns", "sldvs", "sldfirst", "sldtier", "sldrefs", "sldcard", "dprq", "dprpov", "dprwhy", "dprsteps", "dprskip", "dprtier", "dprrefs", "dprcard", "kstq", "kstpov", "kstarms", "kstrear", "kstfit", "kstride", "ksttier", "kstrefs", "kstcard", "blnq", "blnpov", "blnvs", "blnwhy", "blnseat", "blncut", "blnready", "blntier", "blnrefs", "blncard", "ngpq", "ngppov", "ngpgum", "ngpstart", "ngpsmear", "ngpday", "ngpbote", "ngptier", "ngprefs", "ngpcard", "duaq", "duapov", "duawhy", "duaflat", "duanot", "duamove", "duatier", "duarefs", "duacard", "hlgq", "hlgpov", "hlgwhy", "hlgnever", "hlgdo", "hlgafter", "hlgtier", "hlgrefs", "hlgcard", "balq", "balpov", "balname", "balvs", "balyear", "balother", "baltier", "balrefs", "balcard", "cluq", "clupov", "cluwhat", "clumilk", "clusign", "cluhelp", "clutier", "clurefs", "clucard", "ngitiq", "ngitipov", "ngititwo", "ngitiplay", "ngiticheck", "ngitikorek", "ngititier", "ngitirefs", "ngiticard", "iriq", "iripov", "iriwhy", "iritest", "iriweek", "irihelp", "iritier", "irirefs", "iricard", "puyatq", "puyatpov", "puyatwomb", "puyatsun", "puyatmoon", "puyatnap", "puyatweeks", "puyattier", "puyatrefs", "puyatcard", "tiraq", "tirasnap", "tiraask", "tiramenu", "tirarules", "phxq", "phxapps", "phxalarm", "phxcards", "phxtips", "bshq", "bshask", "bshgrid", "bshnight", "bshtips", "wbdq", "wbdask", "wbdsort", "wbdtime", "wbdtips", "gcdq", "gcdlink", "gcdask", "gcdadd", "gcdtips", "lskq", "lskset", "lsktalk", "lskdoc", "lsktips", "inbq", "inblink", "inbask", "inbsend", "inbtips", "acdq", "acdadd", "acdask", "acdstep", "acdtips", "ulmq", "ulmset", "ulmask", "ulmtool", "ulmtips"}


def dead_air(resolved):
    """Stretches over DEAD_AIR seconds where the voice keeps talking but nothing new comes on screen."""
    out = []
    scenes = (resolved or {}).get("scenes") or []
    for i, sc in enumerate(scenes):
        if "start" not in sc or not sc.get("captions") or sc["type"] in SELF_PACED:
            continue
        end = scenes[i + 1]["start"] if i + 1 < len(scenes) else resolved["duration"]
        talk_end = max(b for _, b, _ in sc["captions"]) - sc["start"]
        implicit = {"app": [1.0], "hook": [sc.get("typeAt", 0) + 1.2] if isinstance(sc.get("typeAt"), (int, float)) else []}
        marks = sorted({0.3, *implicit.get(sc["type"], []), *(b for b in _beats(sc) if b >= 0)})
        marks = [m for m in marks if m < end - sc["start"]] + [talk_end]
        for a, b in zip(marks, marks[1:]):
            if b - a > DEAD_AIR:
                out.append(f"scene {sc['id']}: {b - a:.1f}s of voice ({a:.1f}s to {b:.1f}s into the scene) with nothing new "
                           f"on screen; add a prop, an item or split the scene")
    return out


def silent_motions(resolved):
    """Motions (motions.SOUND_MOTIONS) with no sound cue anywhere in their window, padded by MOTION_PAD seconds."""
    if not resolved or "sfx" not in resolved or not all("start" in s for s in resolved.get("scenes", [])):
        return []
    times = [t for _, t, _ in resolved["sfx"]]
    return [f"sfx: {scene['id']} {kind} has no sound (run scripts/sfx_from_beats.py epNN --write)"
            for scene, kind, _, a, b, _ in motions.episode_motions(resolved)
            if not any(a - MOTION_PAD <= t <= b + MOTION_PAD for t in times)]


def episode_warnings(ep, resolved=None):
    """Advice that never blocks: audio tag use (3-5 per film, at most one per scene, varied) and film length."""
    warnings, tags, last = [], 0, None
    for scene in ep.get("scenes", []):
        found = [m.group(0).strip() for c in scene.get("captions", []) if not isinstance(c, list)
                 for m in AUDIO_TAG.finditer(spoken(c))]
        tags += len(found)
        if len(found) > 1:
            warnings.append(f"scene {scene.get('id')} has {len(found)} audio tags; keep it to one per scene")
        for tag in found:
            if "," in tag:
                warnings.append(f"scene {scene.get('id')}: {tag} stacks directions; use one natural reaction like [chuckles]")
            if tag == last:
                warnings.append(f"scene {scene.get('id')}: {tag} repeats the previous tag; vary them")
            last = tag
    if tags > TAGS_PER_EPISODE:
        warnings.append(f"{tags} audio tags; keep it to {TAGS_PER_EPISODE} or fewer so the voice stays natural")
    for warning in dead_air(resolved):
        warnings.append(warning)
    scenes = len(ep.get("scenes", []))
    if not ep.get("locked") and len(ep.get("sfx", [])) < 3 * scenes:
        warnings.append(f"only {len(ep.get('sfx', []))} sound cues for {scenes} scenes: run "
                        f"python3 scripts/sfx_from_beats.py epNN --write so every beat has a sound")
    if not ep.get("locked"):
        warnings += silent_motions(resolved)
    if resolved and resolved.get("duration", 0) > LONG_FILM:
        warnings.append(f"film is {resolved['duration']:g}s, over {LONG_FILM}s: YouTube posts it as a regular video, not a Short")
    return warnings


def check_thumbnail(thumb):
    """-> errors for the optional "thumbnail" object."""
    if thumb is None:
        return []
    if not isinstance(thumb, dict):
        return ["thumbnail must be an object"]
    errors = [f"thumbnail.{k}: unknown key (use {', '.join(sorted(THUMB_KEYS))})" for k in thumb if k not in THUMB_KEYS]
    for key in ("headline", "command", "note"):
        if key in thumb and not (isinstance(thumb[key], str) and thumb[key].strip()):
            errors.append(f"thumbnail.{key} must be non-empty text")
    cards = thumb.get("cards", [])
    if not (isinstance(cards, list) and len(cards) <= THUMB_MAX_CARDS
            and all(isinstance(c, list) and len(c) == 2 and all(isinstance(x, str) and x.strip() for x in c) for c in cards)):
        errors.append(f"thumbnail.cards must be up to {THUMB_MAX_CARDS} [label, value] text pairs")
    return errors


def check_look(ep):
    """-> errors for the optional top-level "theme", "series" and "seriesNumber"."""
    errors = []
    if theme_of(ep) not in THEMES:
        errors.append(f"theme must be one of {list(THEMES)}, got {ep.get('theme')!r}")
    if ep.get("series", DEFAULT_SERIES) not in SERIES:
        errors.append(f"series must be one of {list(SERIES)} ({', '.join(v['label'] for v in SERIES.values())}), got {ep.get('series')!r}")
    said = " ".join(caption_text(s) for s in ep.get("scenes", [])).lower()
    if ep.get("series") == "adh" and ep.get("aiTool") == "chatgpt":
        if "chatgpt" not in said:
            errors.append('a ChatGPT-feature episode ("aiTool": "chatgpt") must name ChatGPT in its narration')
    elif ep.get("series") == "adh" and "claude" not in said:
        errors.append("an AI Dad Hacks episode must name Claude in its narration (Claude alone, or Claude and ChatGPT)")
    sn = ep.get("seriesNumber")
    if sn is not None and not (isinstance(sn, int) and not isinstance(sn, bool) and sn >= 1):
        errors.append("seriesNumber must be a whole number, 1 or more")
    return errors


def caption_text(scene):
    """Everything said or shown in a scene's captions, in either timing mode."""
    out = []
    for c in scene.get("captions") or []:
        if isinstance(c, str):
            out.append(c)
        elif isinstance(c, dict):
            out += [str(c.get("say", "")), str(c.get("show", ""))]
        elif isinstance(c, list) and c:
            out.append(str(c[-1]))
    voice = scene.get("voice")
    if isinstance(voice, dict):
        out.append(str(voice.get("text", "")))
    return " ".join(out)


def look(ep):
    """What the template needs to draw the theme and the series pill."""
    series = ep.get("series", DEFAULT_SERIES)
    return {"theme": theme_of(ep), "series": series, "seriesLabel": SERIES[series]["label"],
            "seriesColor": SERIES[series]["color"], "seriesNumColor": SERIES[series]["numColor"],
            "seriesFooter": SERIES[series].get("footer", ""), "seriesNumber": ep.get("seriesNumber", ep["number"])}


def thumbnail_spec(ep):
    """The data template/thumbnail.html draws; the headline falls back to the first scene headline, then the title."""
    thumb = ep.get("thumbnail") or {}
    fallback = next((s["headline"] for s in ep["scenes"] if isinstance(s.get("headline"), str)), ep["title"])
    return {"number": ep["number"], "headline": thumb.get("headline", fallback), **look(ep),
            **{k: thumb[k] for k in ("command", "cards", "note") if k in thumb}}


def render_thumbnail_html(ep):
    payload = json.dumps(thumbnail_spec(ep), ensure_ascii=False).replace("</", "<\\/")
    html = (TEMPLATE / "thumbnail.html").read_text(encoding="utf-8")
    if html.count("__THUMBNAIL__") != 1:
        fail("template/thumbnail.html must contain __THUMBNAIL__ exactly once")
    return html.replace("__THUMBNAIL__", payload)


def check_unlocked(ep, ep_id):
    """A published episode carries "locked": true: rebuilding it would re-render a video that is already out."""
    if ep.get("locked"):
        fail(f"{ep_id} is locked (already published). Set \"locked\": false in episode.json to rebuild it.")


def check_timing(ep):
    """Range checks on the fully resolved episode."""
    starts = [s["start"] for s in ep["scenes"]] + [ep["duration"]]
    if starts != sorted(starts):
        fail("scene starts must increase and stay below duration")
    for s in ep["scenes"]:
        for a, b, _text in s["captions"]:
            if not 0 <= a < b <= ep["duration"]:
                fail(f"scene {s['id']}: caption [{a}, {b}] is outside 0..{ep['duration']}")
    for name, at, _volume in ep["sfx"]:
        if not 0 <= at < ep["duration"]:
            fail(f"sfx '{name}' at {at} is outside the episode")


def derive_timings(ep, durations, alignments, lead=VOICE_LEAD, gap=SCENE_GAP):
    """Lay scenes end to end and time each caption from its take's character timestamps."""
    scenes, cursor = [], 0.0
    for scene in ep["scenes"]:
        said = [spoken(c) for c in scene["captions"]]
        alignment = alignments[scene["id"]] or fail(f"scene {scene['id']}: take has no timestamps; delete its mp3 to regenerate")
        starts, ends = alignment["character_start_times_seconds"], alignment["character_end_times_seconds"]
        if len(starts) != len(" ".join(said)) and len(starts) == len(" ".join(untagged(t) for t in said)):
            said = [untagged(t) for t in said]  # the model timed the words only, not the [audio tags]
        if len(starts) != len(" ".join(said)):
            fail(f"scene {scene['id']}: timestamps cover {len(starts)} characters, script has {len(' '.join(said))}")
        voice_start = round(cursor + lead, 2)
        captions, offset = [], 0
        for caption, text in zip(scene["captions"], said):
            captions.append([round(voice_start + starts[offset], 2), round(voice_start + ends[offset + len(text) - 1], 2), shown(caption)])
            offset += len(text) + 1  # the joining space
        scenes.append({**scene, "start": round(cursor, 2), "voice": {"start": voice_start, "text": " ".join(said)}, "captions": captions})
        after_voice, held = voice_start + durations[scene["id"]] + gap, cursor + (scene.get("hold") or 0)
        if held > after_voice:  # "hold": the scene stays up at least this long; its last caption stays with it
            captions[-1][1] = round(held - gap, 2)
        cursor = max(after_voice, held)
    return {**ep, "scenes": scenes, "duration": math.ceil((cursor - gap + TAIL) * 10) / 10}


def caption_start(scene, index, ref):
    if int(index) >= len(scene["captions"]):
        fail(f"anchor '{ref}': scene {scene['id']} has no caption {index}")
    return scene["captions"][int(index)][0]


def beat_time(ref, scene):
    m = BEAT.fullmatch(ref) or fail(f"scene {scene['id']}: bad beat anchor '{ref}' (expected like 'c2' or 'c2+0.35')")
    return round(caption_start(scene, m[1], ref) + float(m[2] or 0) - scene["start"], 2)


def resolve_beats(node, scene):
    if isinstance(node, dict):
        return {k: beat_time(v, scene) if isinstance(v, str) and (k == "at" or k.endswith("At")) else resolve_beats(v, scene)
                for k, v in node.items()}
    if isinstance(node, list):
        return [resolve_beats(v, scene) for v in node]
    return node


def cue_time(ref, scenes_by_id):
    if not isinstance(ref, str):
        return ref
    m = CUE.fullmatch(ref) or fail(f"bad sfx anchor '{ref}' (expected like 'day', 'day-0.15' or 'day.c0+0.15')")
    scene = scenes_by_id.get(m[1]) or fail(f"sfx anchor '{ref}': no scene '{m[1]}'")
    base = caption_start(scene, m[2], ref) if m[2] else scene["start"]
    return max(0.0, round(base + float(m[3] or 0), 2))  # a lead-in before 0:00 plays at 0:00


def resolve_anchors(ep):
    scenes = [resolve_beats(scene, scene) for scene in ep["scenes"]]
    by_id = {scene["id"]: scene for scene in scenes}
    return {**ep, "scenes": scenes, "sfx": [[name, cue_time(at, by_id), volume] for name, at, volume in ep["sfx"]]}


def audio_tags(ep, voice_durations):
    def tag(id_, src, start, duration, volume, track, extra=""):
        return (f'      <audio id="{id_}" src="assets/{src}" data-start="{start:g}" data-duration="{duration:g}" '
                f'data-volume="{volume:g}"{extra} data-track-index="{track}"></audio>')

    music = ep["music"]
    fades = f' data-fade-in="{music["fadeIn"]:g}" data-fade-out="{music["fadeOut"]:g}"'
    tags = [tag("music", music["file"], 0, ep["duration"], music["volume"], 1, fades)]
    for i, scene in enumerate(ep["scenes"]):
        tags.append(tag(f"v{i + 1}", f"voice/{scene['id']}.mp3", scene["voice"]["start"], voice_durations[scene["id"]], 1, 5))
    for i, (name, at, volume) in enumerate(ep["sfx"]):
        tags.append(tag(f"a{i}", f"sfx/{name}.wav", at, SFX_DURATION[name], volume, 2 + i % 3))
    return "\n".join(tags)


# Which motions suit which scene type, best first. assign_looks walks these before falling back to any unused one.
MOTION_FIT = {
    "hook": ["mask", "type", "slide", "flip"], "day": ["slide", "rise", "mask"], "app": ["drop", "pop", "rise"],
    "cta": ["pop", "blur", "mask"], "list": ["slide", "flip", "rise", "pop"], "quote": ["blur", "mask", "rise"],
    "compare": ["flip", "slide", "pop"], "stat": ["pop", "drop", "mask"], "code": ["type", "mask", "slide"], "chat": ["rise", "pop", "type"],
    "steps": ["drop", "slide", "rise"], "chart": ["rise", "pop", "flip"],
}
TRANSITION_FIT = {"cta": ["sweep", "zoom-out"], "quote": ["fade", "rise"], "code": ["sweep", "push-up"], "chat": ["push-up", "rise"]}


def _pick(preferred, pool, used, shift, avoid=None):
    """First entry of preferred (rotated by shift) not used yet, else the first unused of pool (rotated),
    else, once everything is used, the rotated pool entry that differs from avoid (the previous scene's)."""
    rot = lambda xs: xs[shift % len(xs):] + xs[:shift % len(xs)] if xs else xs
    for name in rot(list(preferred)) + rot(list(pool)):
        if name not in used:
            return name
    return next(n for n in rot(list(pool)) if n != avoid) if len(pool) > 1 else pool[0]


def assign_looks(ep):
    """Every scene gets a motion, a transition and a bg: its own if episode.json names one, otherwise one that fits its
    type and that no other scene in this episode uses yet. Rotated by episode number so consecutive episodes differ."""
    shift = int(ep.get("number", 0) or 0)
    if theme_of(ep) == "doodle":  # the doodle look is plain dotted paper unless a scene names a bg
        ep = {**ep, "scenes": [{"bg": "plain", **s} for s in ep["scenes"]]}
    used = {k: {s[k] for s in ep["scenes"] if k in s} for k in ("motion", "transition", "bg")}
    prev, scenes = {}, []
    for i, scene in enumerate(ep["scenes"]):
        scene = dict(scene)
        fits = {"motion": MOTION_FIT.get(scene["type"], []), "transition": TRANSITION_FIT.get(scene["type"], []), "bg": []}
        pools = {"motion": list(scene_types.MOTIONS), "transition": [t for t in scene_types.TRANSITIONS if t != "fade"] + ["fade"],
                 "bg": list(scene_types.BGS)}
        for key in ("motion", "transition", "bg"):
            if key not in scene:
                if used[key] >= set(pools[key]):  # pool spent: start a fresh round, still never the same as the scene before
                    used[key] = set()
                scene[key] = _pick(fits[key], pools[key], used[key], shift + i, prev.get(key))
                used[key].add(scene[key])
            prev[key] = scene[key]
        scenes.append(scene)
    return {**ep, "scenes": scenes}


def loop_music(src, dst, length, crossfade=2.0):
    """Write src to dst repeated (with a crossfade at each seam) until it covers length seconds."""
    track = duration_of(src)
    copies = max(2, math.ceil((length - crossfade) / (track - crossfade)) + 1)
    inputs = sum((["-i", str(src)] for _ in range(copies)), [])
    chain, last = [], "[0:a]"
    for k in range(1, copies):
        out = f"[x{k}]"
        chain.append(f"{last}[{k}:a]acrossfade=d={crossfade}:c1=tri:c2=tri{out}")
        last = out
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *inputs, "-filter_complex", ";".join(chain),
                    "-map", last, "-t", f"{length + 0.5:.2f}", "-c:a", "libmp3lame", "-q:a", "3", str(dst)], check=True)


NEXT_TEASE = re.compile(r"\bnext (episode|week|time|up)\b|\babangan\b", re.I)


def check_continuity(ep, ep_dir):
    """Teasers stay visual: an episode that sets "next" shows that prop in its last scene, and the episode after it
    brings the same prop back in its first scene (EP 02 ends on the sleep moon, so EP 03 opens with it)."""
    errors = []
    prop_kinds = lambda scene: {p.get("kind") for p in scene.get("props", []) if isinstance(p, dict)}
    nxt = ep.get("next")
    if ep.get("series") in STANDALONE:
        # AI Dad Hacks and Dad Lessons episodes stand alone: the ending never names the next episode (Kindred's call on ep101)
        if nxt is not None:
            errors.append("an AI Dad Hacks or Dad Lessons episode never teases the next episode; remove 'next' and its prop from the ending")
        last = " ".join(c if isinstance(c, str) else str(c.get("say", "")) for c in ep["scenes"][-1].get("captions", []))
        if NEXT_TEASE.search(last):
            errors.append(f"the last scene ({ep['scenes'][-1]['id']}) names the next episode; AI Dad Hacks and Dad Lessons endings don't tease")
    elif nxt is not None:
        if not (isinstance(nxt, dict) and isinstance(nxt.get("topic"), str) and nxt.get("prop") in scene_types.PROP_KINDS):
            errors.append(f"'next' must be like {{\"topic\": \"sleep tracking\", \"prop\": \"sleep\"}} with prop one of {list(scene_types.PROP_KINDS)}")
        elif nxt["prop"] not in prop_kinds(ep["scenes"][-1]):
            errors.append(f"the ending teases '{nxt['topic']}' but the last scene ({ep['scenes'][-1]['id']}) has no "
                          f"{nxt['prop']} prop; add {{\"kind\": \"{nxt['prop']}\", \"at\": \"cN\"}} on the line that names it")
    m = re.fullmatch(r"ep(\d+)", ep_dir.name)
    prev_file = ep_dir.parent / f"ep{int(m[1]) - 1:02d}" / "episode.json" if m and int(m[1]) > 1 else None
    if prev_file and prev_file.exists():
        teased = (json.loads(prev_file.read_text(encoding="utf-8")).get("next") or {})
        if teased.get("prop") and teased["prop"] not in prop_kinds(ep["scenes"][0]):
            errors.append(f"{prev_file.parent.name} ended teasing '{teased.get('topic')}' with the {teased['prop']} prop; "
                          f"open this episode's first scene ({ep['scenes'][0]['id']}) with the same prop so the payoff matches the teaser")
    if errors:
        fail("\n  ".join(errors))


# AI Dad Hacks must really work. Every "adh" episode carries the research that proves it, checked before any voice is paid for.
ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


def check_verified(ep):
    """-> errors for an AI Dad Hacks episode's "verified" block: when it was checked, where it works, the docs it rests on,
    every claim the video makes, and the separate review that re-checked those claims against the docs."""
    if ep.get("series") not in RESEARCHED:
        return []
    dl = ep.get("series") == "dl"
    v = ep.get("verified")
    if not isinstance(v, dict):
        return ['an AI Dad Hacks episode needs "verified": {"checked", "worksIn", "sources", "claims", "review"} '
                "(the hack must really work: research it in the official docs, then have it reviewed; see README "
                "'AI Dad Hacks must really work')"]
    errors = []
    if not (isinstance(v.get("checked"), str) and ISO_DATE.fullmatch(v["checked"])):
        errors.append('verified.checked must be the date the hack was checked, like "2026-12-06"')
    if not dl and not (isinstance(v.get("worksIn"), str) and v["worksIn"].strip()):
        errors.append('verified.worksIn must name where the hack works, e.g. "Claude Code + Atlassian MCP"')
    sources = v.get("sources")
    if not (isinstance(sources, list) and sources and all(isinstance(s, dict) and isinstance(s.get("title"), str)
            and s["title"].strip() and isinstance(s.get("url"), str) and s["url"].startswith("https://") for s in sources)):
        errors.append('verified.sources must list at least one {"title", "url": "https://..."} official doc the hack rests on')
    elif dl:
        off = [s["url"] for s in sources if not health_source(s["url"])]
        if off:
            errors.append(f"Dad Lessons claims rest on official health bodies or hospital pages only ({', '.join(HEALTH_HOSTS)}); "
                          f"not: {off}")
    claims = v.get("claims")
    if not (isinstance(claims, list) and claims and all(isinstance(c, str) and c.strip() for c in claims)):
        errors.append("verified.claims must list every claim the video makes about what the AI can do")
    review = v.get("review")
    if not (isinstance(review, dict) and review.get("by") in ("kindred", "subagent") and isinstance(review.get("on"), str)
            and ISO_DATE.fullmatch(review["on"]) and isinstance(review.get("result"), str) and review["result"].strip()
            and not review["result"].lower().startswith("pending")):
        errors.append('verified.review must be {"by": "subagent" or "kindred", "on": "YYYY-MM-DD", "result": "..."}: '
                      "a separate check of every claim against the sources, done (not pending) before the episode is pushed")
    return errors


# Dad Lessons claims rest on official health bodies (primary) and children's hospitals (cross-checks), never blogs or forums.
HEALTH_HOSTS = ("healthychildren.org", "aap.org", "nih.gov", "medlineplus.gov", "cdc.gov", "who.int", "nhs.uk", "doh.gov.ph",
                "pps.org.ph", "seattlechildrens.org", "mayoclinic.org", "clevelandclinic.org", "childrenshospital.org",
                "chop.edu", "rch.org.au", "aboutkidshealth.ca", "nidirect.gov.uk", "healthdirect.gov.au",
                "pubmed.ncbi.nlm.nih.gov", "pmc.ncbi.nlm.nih.gov", "doi.org")


def health_source(url):
    host = re.sub(r"^https://([^/]+).*$", r"\1", url).lower()
    return any(host == h or host.endswith("." + h) for h in HEALTH_HOSTS)


DL_PEDIA = re.compile(r"\bpedia\b", re.I)


def check_dl(ep):
    """-> errors for a Dad Lessons episode: the narration and the caption both send parents to their pedia, the caption
    links the sources, and no pedia review is claimed that didn't happen (light-delivery disclaimer rule)."""
    if ep.get("series") != "dl":
        return []
    errors = []
    said = " ".join(caption_text(s) for s in ep.get("scenes", []))
    if not DL_PEDIA.search(said):
        errors.append('a Dad Lessons episode must say in its narration that the pedia is the best one to ask '
                      '(e.g. "Dad research lang \'to, hindi kapalit ng pedia")')
    caption = ep.get("caption")
    if not isinstance(caption, str) or not DL_PEDIA.search(caption) or "https://" not in caption:
        errors.append('a Dad Lessons "caption" must link its sources (https://...) and tell parents to ask their pedia')
    v = ep.get("verified") if isinstance(ep.get("verified"), dict) else {}
    pr = v.get("pediaReview")
    if not isinstance(pr, str) or not pr.strip():
        errors.append('verified.pediaReview must say who reviewed it as a pedia, or "none (light-delivery disclaimer rule applies)"')
    return errors


# AI Dad Hacks captions are short: a little story, then "Prompt:" and the exact prompt in quotes (Kindred's call on ep101).
ADH_CAPTION_STORY_MAX = 280
ADH_PROMPT_BLOCK = re.compile(r'\n\nPrompt:\n"[^"\n]+"')


def check_adh_caption(ep):
    """-> errors for an AI Dad Hacks caption: a short story part, then a Prompt: block with the quoted prompt."""
    if ep.get("series") != "adh":
        return []
    caption = ep.get("caption")
    if not isinstance(caption, str):
        return ['an AI Dad Hacks episode needs a "caption": a short story, then "Prompt:" and the prompt in quotes '
                "(see README 'AI Dad Hacks rules')"]
    block = ADH_PROMPT_BLOCK.search(caption)
    if not block:
        return ['the caption needs a blank line, then "Prompt:" on its own line, then the exact prompt in double quotes '
                "on the next line"]
    if block.start() > ADH_CAPTION_STORY_MAX:
        return [f"the caption's story part (before Prompt:) is {block.start()} characters; keep it to "
                f"{ADH_CAPTION_STORY_MAX} and move setup or safety detail on screen or to a pinned comment"]
    return []


# ChatGPT-feature episodes (opt-in per episode, Kindred 2026-12-16): an AI Dad Hacks episode about a ChatGPT feature may
# drop Clawd ("mascot": "none") and show the official ChatGPT logo once ("extLogo"), untouched. Without these keys
# nothing changes: the narration names Claude, Clawd acts are allowed, and no third-party logo is drawn.
AI_TOOLS = {"chatgpt"}
EXT_LOGO_KEYS = {"file", "scene", "motion"}
EXT_LOGO_MOTIONS = ("none", "fade", "bounce-float")
EXT_LOGO_HINT = "Add the official ChatGPT logo from openai.com/brand at assets/ext/chatgpt-logo.png"
CHATGPT_TRADEMARK = "Not sponsored. ChatGPT is a trademark of OpenAI."
# The logo layer may only move (translateY), fade and scale uniformly. Anything that bends, recolors, masks or
# outlines it fails the lint, in the template's .xlogo CSS and in the JS between "// xlogo:begin" and "// xlogo:end".
XLOGO_FORBIDDEN_JS = re.compile(r"rotat|skew|scaleX|scaleY|filter|blend|mask|clip|rough|stroke|hue|saturat|invert|sepia|"
                                r"brightness|contrast|grayscale|background|shadow|outline|border|color|objectFit|objectPosition|"
                                r"matrix|width|height|aspect|scale\s*\(|\bx\s*:", re.I)
XLOGO_ALLOWED_CSS = {"position", "left", "top", "height", "width", "z-index", "opacity", "pointer-events", "display"}


def is_clawd_clip(name):
    return name.startswith("clawd") or (ACTS_DIR / name).is_file()


def lint_ext_logo(html):
    """-> errors if the template's logo layer (.xlogo) could be bent, recolored, masked, cropped or drawn over, sits on
    anything but plain paper, or renders taller than the Dev Dad Diary header logo."""
    errors = []
    rules = re.findall(r"([^{}]*\.xlogo[^{}]*)\{([^}]*)\}", html)
    if not rules:
        errors.append("template/index.html has no .xlogo CSS rule for the logo layer")
    heights = []
    for selector, body in rules:
        for decl in filter(None, (d.strip() for d in body.split(";"))):
            prop, _, value = (p.strip() for p in decl.partition(":"))
            if prop not in XLOGO_ALLOWED_CSS:
                errors.append(f"the logo layer ({selector.strip()}) may not set {prop!r}: no transforms, filters, blend "
                              "modes, masks, crops, outlines or card art on the official logo")
            elif prop == "width" and value != "auto":
                errors.append("the logo layer's width must be auto (the height sets a uniform size, never squashed)")
            elif prop == "height":
                m = re.fullmatch(r"(\d+(?:\.\d+)?)px", value)
                heights.append(float(m[1]) if m else None)
                if not m:
                    errors.append("the logo layer's height must be in px")
    if rules and len(heights) != 1:
        errors.append("the logo layer needs exactly one height (in px) across its .xlogo rules, so its size is known")
    height = heights[0] if len(heights) == 1 else None
    block = re.search(r"// xlogo:begin(.*?)// xlogo:end", html, re.S)
    if not block:
        errors.append('template/index.html must draw the logo between "// xlogo:begin" and "// xlogo:end"')
    else:
        bad = sorted({m.group(0) for m in XLOGO_FORBIDDEN_JS.finditer(block[1])})
        if bad:
            errors.append(f"the logo layer's animation uses {bad}; only y (translateY), opacity and uniform scale are allowed")
        outside = html[:block.start()] + html[block.end():]
        script_outside = "".join(re.findall(r"<script\b[^>]*>(.*?)</script>", outside, re.S))
        if "xlogo" in script_outside:
            errors.append("only the xlogo block may touch the logo layer")
    header = re.search(r'<div id="hdr"><svg width="\d+" height="(\d+)"', html)
    safe = re.search(r"#safe \{[^}]*scale\(([\d.]+)\)", html)
    if not (header and safe):
        errors.append('the logo size check needs the header logo (<div id="hdr"><svg ... height=...>) and #safe scale() in '
                      "template/index.html")
    elif height is not None and height * float(safe[1]) > float(header[1]) + 0.5:
        errors.append(f"the logo renders {height * float(safe[1]):.0f}px tall; keep it at or under the header logo "
                      f"({header[1]}px)")
    return errors


def check_ai_tool(ep, template_html=None):
    """-> errors for the opt-in ChatGPT-feature keys: "aiTool", "mascot" and "extLogo" (README 'ChatGPT-feature episodes')."""
    tool, mascot, logo = ep.get("aiTool"), ep.get("mascot"), ep.get("extLogo")
    if tool is None and mascot is None and logo is None:
        return []
    errors = []
    if tool is not None and tool not in AI_TOOLS:
        errors.append(f"aiTool must be one of {sorted(AI_TOOLS)}, got {tool!r}")
    if mascot is not None:
        if mascot != "none":
            errors.append(f'mascot may only be "none" (drop Clawd), got {mascot!r}')
        elif tool != "chatgpt":
            errors.append("mascot override only for ChatGPT-feature episodes")
        else:
            for s in ep.get("scenes", []):
                clawd = [c.get("file") for c in s.get("clips") or [] if isinstance(c, dict) and is_clawd_clip(str(c.get("file", "")))]
                if clawd:
                    errors.append(f'scene {s.get("id", "?")}: "mascot": "none" means no Clawd, but it plays {clawd}')
    if logo is not None:
        if tool != "chatgpt":
            errors.append("extLogo only for ChatGPT-feature episodes")
        elif not isinstance(logo, dict) or set(logo) != EXT_LOGO_KEYS:
            errors.append(f"extLogo must be {{{', '.join(sorted(EXT_LOGO_KEYS))}}}")
        else:
            matches = [s for s in ep.get("scenes", []) if s.get("id") == logo["scene"]]
            if len(matches) != 1:
                errors.append(f"extLogo.scene must name exactly one scene, got {logo['scene']!r}")
            elif matches[0].get("bg", "plain") != "plain":
                errors.append(f'scene {logo["scene"]}: the logo sits on plain dotted paper; remove its "bg"')
            if logo["motion"] not in EXT_LOGO_MOTIONS:
                errors.append(f"extLogo.motion must be one of {list(EXT_LOGO_MOTIONS)}, got {logo['motion']!r}")
            path = TEMPLATE / str(logo["file"])
            if logo["file"] != "assets/ext/chatgpt-logo.png" or not path.is_file():
                errors.append(EXT_LOGO_HINT)
            errors += lint_ext_logo(template_html if template_html is not None else (TEMPLATE / "index.html").read_text(encoding="utf-8"))
    if tool == "chatgpt" and CHATGPT_TRADEMARK not in str(ep.get("caption", "")):
        errors.append(f'a ChatGPT-feature caption must contain "{CHATGPT_TRADEMARK}"')
    return errors


# AI Dad Hacks episodes each get their own components: a scene type one episode uses is off limits to every other.
# The outro (brand lockup), props (continuity) and Clawd clips are shared on purpose.
SHARED_TYPES = {"outro"}


def check_fresh(ep, ep_dir):
    """An AI Dad Hacks or Dad Lessons episode may not reuse a scene type that another one already uses. A Tiny Toes
    episode only gets a warning when it reuses one from another Tiny Toes episode (fresh eyes where possible)."""
    if ep.get("series", DEFAULT_SERIES) == "tt":
        mine = {s.get("type") for s in ep.get("scenes", [])} - SHARED_TYPES
        for other in sorted(ep_dir.parent.glob("ep*/episode.json")):
            if other.parent.name == ep_dir.name or not re.fullmatch(r"ep\d+", other.parent.name):
                continue
            data = json.loads(other.read_text(encoding="utf-8"))
            clash = sorted(mine & {s.get("type") for s in data.get("scenes", [])}) if data.get("series", DEFAULT_SERIES) == "tt" else []
            if clash:
                print(f"warning: {other.parent.name} already uses {clash}; Tiny Toes episodes look fresher with new "
                      f"components where possible (README 'Fresh components')")
        return
    if ep.get("series") not in FRESH:
        return
    mine = {s.get("type") for s in ep.get("scenes", [])} - SHARED_TYPES
    errors = []
    for other in sorted(ep_dir.parent.glob("ep*/episode.json")):
        if other.parent.name == ep_dir.name or not re.fullmatch(r"ep\d+", other.parent.name):
            continue
        data = json.loads(other.read_text(encoding="utf-8"))
        if data.get("series") not in FRESH:
            continue
        clash = sorted(mine & {s.get("type") for s in data.get("scenes", [])})
        if clash:
            errors.append(f"{other.parent.name} already uses {clash}; give this episode its own scene types "
                          f"(new components in scenes.py and template/index.html, see README 'Fresh components')")
    if errors:
        fail("AI Dad Hacks and Dad Lessons episodes each get fresh components:\n  " + "\n  ".join(errors))


ACTS_DIR = ROOT / "clawd" / "acts"  # shared Clawd act library (clawd/make_acts.sh), used by AI Dad Hacks episodes


def clip_path(ep_dir, name):
    """A clip lives in the episode's clips/ folder, or (Clawd acts) in the shared clawd/acts/ library."""
    own = ep_dir / "clips" / name
    return own if own.is_file() or not (ACTS_DIR / name).is_file() else ACTS_DIR / name


def check_clip_files(ep, ep_dir):
    """Every clip a scene names must exist in episodes/epNN/clips/ (or clawd/acts/) and stay small enough to live in git."""
    errors = []
    for scene in ep["scenes"]:
        for clip in scene.get("clips", []):
            path = clip_path(ep_dir, clip["file"])
            if not path.is_file():
                errors.append(f"scene {scene['id']}: clip file not found: episodes/{ep_dir.name}/clips/{clip['file']} (or clawd/acts/)")
            elif path.stat().st_size > CLIP_MAX_BYTES:
                errors.append(f"scene {scene['id']}: clip {clip['file']} is {path.stat().st_size / 1e6:.1f} MB, "
                              f"the limit is {CLIP_MAX_BYTES // 1_000_000} MB (re-export it shorter or at a lower bitrate)")
    if errors:
        fail("\n  ".join(errors))


def place_clips(ep, ep_dir, length_of=None):
    """Absolute film times for every scene clip: from its 'at' to its 'endAt' (default: the scene's end),
    cut short when the file runs out. Beats are already seconds from the scene start here."""
    length_of = length_of or (lambda name: duration_of(clip_path(ep_dir, name)))
    starts = [s["start"] for s in ep["scenes"]] + [ep["duration"]]
    placed = []
    for i, scene in enumerate(ep["scenes"]):
        scene_end = starts[i + 1]
        for clip in scene.get("clips", []):
            start = round(scene["start"] + clip.get("at", 0), 2)
            end = scene_end if "endAt" not in clip else min(scene_end, round(scene["start"] + clip["endAt"], 2))
            offset = clip.get("from", 0)
            end = min(end, round(start + length_of(clip["file"]) - offset, 2))
            if end - start < CLIP_MIN_SECONDS:
                fail(f"scene {scene['id']}: clip {clip['file']} would show for {max(end - start, 0):.2f}s "
                     f"(check its at/endAt/from and the file length)")
            wanted = scene_end if "endAt" not in clip else min(scene_end, round(scene["start"] + clip["endAt"], 2))
            if clip.get("place", "card").startswith("char-") and wanted - end > 0.5:
                print(f"warning: scene {scene['id']}: {clip['file']} runs out {wanted - end:.1f}s before the scene ends; "
                      f"split the scene or use a longer act")
            placed.append({"file": clip["file"], "start": start, "duration": round(end - start, 2),
                           "from": offset, "place": clip.get("place", "card"), **{k: clip[k] for k in ("x", "y", "w") if k in clip}})
    return {**ep, "clips": placed}


def clip_style(clip):
    """Character overlays may be placed exactly: x, y = top-left corner in frame pixels, w = width (720:498 clips)."""
    parts = [f"{css}:{clip[key]:g}px" for key, css in (("x", "left"), ("y", "top"), ("w", "width")) if key in clip]
    if "w" in clip:
        parts.append(f"height:{clip['w'] * 498 / 720:.0f}px")
    return f' style="{";".join(parts)}"' if parts else ""


def clip_tags(ep):
    """Muted <video> layers the HyperFrames runtime plays and seeks; GSAP in index.html only fades them in and out."""
    return "\n".join(
        f'      <video id="k{i}" class="clip vclip {c["place"]}"{clip_style(c)} src="assets/clips/{c["file"]}" data-start="{c["start"]:g}" '
        f'data-duration="{c["duration"]:g}" data-media-start="{c["from"]:g}" data-track-index="6" muted playsinline></video>'
        for i, c in enumerate(ep.get("clips", [])))


def render_html(ep, voice_durations):
    data = {**{k: ep[k] for k in ("number", "title", "duration", "scenes")}, **look(ep), **({"extLogo": ep["extLogo"]} if "extLogo" in ep else {})}
    # "</" must not appear raw inside <script>, or a caption could close the tag
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html = (TEMPLATE / "index.html").read_text(encoding="utf-8")
    for token, value in (("__DURATION__", f"{ep['duration']:g}"), ("__AUDIO__", "\n".join(filter(None, (audio_tags(ep, voice_durations), clip_tags(ep))))), ("__EPISODE__", payload)):
        if html.count(token) != 1:
            fail(f"template/index.html must contain {token} exactly once")
        html = html.replace(token, value)
    return html


def synthesize(text, settings=None, model=ELEVENLABS_MODEL):
    """One ElevenLabs take. Returns (mp3 bytes, character alignment)."""
    key, voice_id = os.environ.get("ELEVENLABS_API_KEY"), os.environ.get("ELEVENLABS_VOICE_ID")
    if not key or not voice_id:
        fail("voice needs generating but ELEVENLABS_API_KEY / ELEVENLABS_VOICE_ID are not set (fill in .env)")
    request = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}/with-timestamps?output_format=mp3_44100_128",
        data=json.dumps({"text": text, "model_id": model,
                         **({"voice_settings": api_voice_settings(settings)} if settings else {})}).encode(),
        headers={"xi-api-key": key, "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            body = json.load(response)
    except urllib.error.HTTPError as error:
        # status + reason only: the URL holds the voice id and the body may echo request details
        fail(f"ElevenLabs request failed: HTTP {error.code} {error.reason}")
    except urllib.error.URLError as error:
        fail(f"ElevenLabs request failed: {error.reason}")
    alignment = body.get("alignment")
    return base64.b64decode(body["audio_base64"]), alignment and {k: alignment[k] for k in ALIGNMENT_KEYS}


def duration_of(path):
    probe = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True)
    return round(float(probe.stdout), 2)


def ensure_voice(ep, ep_dir, need_alignment, voice_dir=None, synth=None):
    """Make sure every scene has a take. Returns ({id: seconds}, {id: alignment or None}).
    Single-take mode voices the whole script in one request (or uses "voiceFile") and cuts it per scene;
    scene mode voices each scene on its own. A take is redone only when its text, model or settings change."""
    voice_dir = voice_dir or ep_dir / "voice"
    voice_dir.mkdir(parents=True, exist_ok=True)
    synth = synth or synthesize
    cfg = voice_config(ep)
    if single_take(ep):
        return ensure_single_take(ep, ep_dir, voice_dir, cfg, synth)
    manifest_file = voice_dir / "voice.json"
    manifest = json.loads(manifest_file.read_text()) if manifest_file.exists() else {}
    durations, alignments = {}, {}
    for scene in ep["scenes"]:
        mp3, alignment_file = voice_dir / f"{scene['id']}.mp3", voice_dir / f"{scene['id']}.json"
        digest = take_digest(scene, cfg["settings"], cfg["model"])
        if not mp3.exists() or manifest.get(scene["id"]) != digest or (need_alignment and not alignment_file.exists()):
            print(f"voice: generating {scene['id']}")
            audio, alignment = voice_take(synth, script(scene), cfg["settings"], cfg["model"])
            mp3.write_bytes(audio)
            alignment_file.write_text(json.dumps(alignment) + "\n")
            manifest = {**manifest, scene["id"]: digest}
            manifest_file.write_text(json.dumps(manifest, indent=2) + "\n")
        durations[scene["id"]] = duration_of(mp3)
        alignments[scene["id"]] = json.loads(alignment_file.read_text()) if alignment_file.exists() else None
    return durations, alignments


def ensure_single_take(ep, ep_dir, voice_dir, cfg, synth):
    scripts = [script(scene) for scene in ep["scenes"]]
    full = " ".join(scripts)
    own = ep_dir / cfg["file"] if cfg["file"] else None
    if own is not None and not own.exists():
        fail(f"voiceFile {cfg['file']} not found next to episode.json")
    key = own.read_bytes() if own else json.dumps([cfg["model"], cfg["settings"]], sort_keys=True).encode()
    digest = hashlib.sha256(b"single\n" + (full if own else pronounced(full, cfg["model"])).encode() + b"\n" + key).hexdigest()
    manifest_file, take_json = voice_dir / "voice.json", voice_dir / "take.json"
    manifest = json.loads(manifest_file.read_text()) if manifest_file.exists() else {}
    clips = [voice_dir / f"{scene['id']}.mp3" for scene in ep["scenes"]]
    if manifest.get("_take") != digest or not take_json.exists() or not all(c.exists() and c.with_suffix(".json").exists() for c in clips):
        if own:
            print(f"voice: aligning {cfg['file']}")
            audio_path, alignment = own, force_align(own, untagged_text(full))
        else:
            print("voice: generating one take for the whole script")
            audio, alignment = voice_take(synth, full, cfg["settings"], cfg["model"])
            audio_path = voice_dir / "take.mp3"
            audio_path.write_bytes(audio)
        take_json.write_text(json.dumps(alignment) + "\n")
        split_take(audio_path, alignment, scripts, [scene["id"] for scene in ep["scenes"]], voice_dir)
        manifest_file.write_text(json.dumps({"_take": digest}, indent=2) + "\n")
    durations = {scene["id"]: duration_of(clip) for scene, clip in zip(ep["scenes"], clips)}
    alignments = {scene["id"]: json.loads(clip.with_suffix(".json").read_text()) for scene, clip in zip(ep["scenes"], clips)}
    return durations, alignments


def untagged_text(text):
    return untagged(text).strip()


def split_take(audio_path, alignment, scripts, ids, voice_dir):
    """Cut one take into a clip per scene, halfway through the pause between scenes, with each clip's alignment."""
    starts, ends = alignment["character_start_times_seconds"], alignment["character_end_times_seconds"]
    chars = alignment.get("characters") or [""] * len(starts)
    if len(starts) != len(" ".join(scripts)):
        bare = [untagged(s) for s in scripts]
        if len(starts) != len(" ".join(bare)):
            fail(f"the take's timestamps cover {len(starts)} characters, the script has {len(' '.join(scripts))}")
        scripts = bare
    ranges, at = [], 0
    for text in scripts:
        ranges.append((at, at + len(text)))
        at += len(text) + 1
    total = duration_of(audio_path)
    cuts = [0.0] + [round((ends[ranges[i - 1][1] - 1] + starts[ranges[i][0]]) / 2, 3) for i in range(1, len(ranges))] + [total]
    for i, (scene_id, (a, b)) in enumerate(zip(ids, ranges)):
        clip = voice_dir / f"{scene_id}.mp3"
        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", cuts[i], "-to", cuts[i + 1], "-i", audio_path,
             "-c:a", "libmp3lame", "-q:a", "2", clip])
        shift = cuts[i]
        clip.with_suffix(".json").write_text(json.dumps({
            "characters": chars[a:b],
            "character_start_times_seconds": [round(max(0.0, t - shift), 3) for t in starts[a:b]],
            "character_end_times_seconds": [round(max(0.0, t - shift), 3) for t in ends[a:b]],
        }) + "\n")


def force_align(audio_path, text):
    """ElevenLabs forced alignment of an own recording against its script -> the alignment shape synthesize returns."""
    key = os.environ.get("ELEVENLABS_API_KEY") or fail("aligning voiceFile needs ELEVENLABS_API_KEY (fill in .env)")
    boundary = "ddd" + hashlib.sha256(os.urandom(16)).hexdigest()[:24]
    body = b"".join([
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"text\"\r\n\r\n".encode(), text.encode(), b"\r\n",
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{Path(audio_path).name}\"\r\n"
        f"Content-Type: application/octet-stream\r\n\r\n".encode(), Path(audio_path).read_bytes(), b"\r\n",
        f"--{boundary}--\r\n".encode()])
    request = urllib.request.Request("https://api.elevenlabs.io/v1/forced-alignment", data=body,
                                     headers={"xi-api-key": key, "Content-Type": f"multipart/form-data; boundary={boundary}"})
    try:
        with urllib.request.urlopen(request, timeout=300) as response:
            chars = json.load(response)["characters"]
    except urllib.error.HTTPError as error:
        fail(f"ElevenLabs alignment failed: HTTP {error.code} {error.reason}")
    except urllib.error.URLError as error:
        fail(f"ElevenLabs alignment failed: {error.reason}")
    return {"characters": [c["text"] for c in chars], "character_start_times_seconds": [c["start"] for c in chars],
            "character_end_times_seconds": [c["end"] for c in chars]}


def write_project(ep, ep_dir, voice_durations, voice_dir=None):
    build_dir = ep_dir / "build"
    shutil.rmtree(build_dir, ignore_errors=True)
    shutil.copytree(TEMPLATE, build_dir, ignore=shutil.ignore_patterns("scripts", "thumbnail.html"))
    music = TEMPLATE / "assets" / ep["music"]["file"]
    if duration_of(music) < ep["duration"]:  # a long film: loop the bed instead of letting it stop halfway
        loop_music(music, build_dir / "assets" / ep["music"]["file"], ep["duration"])
    (build_dir / "index.html").write_text(render_html(ep, voice_durations), encoding="utf-8")
    # the timings actually used, for checking a derived episode without reading the HTML
    (build_dir / "episode.resolved.json").write_text(json.dumps(ep, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (build_dir / "assets/voice").mkdir()
    for scene in ep["scenes"]:
        shutil.copy2((voice_dir or ep_dir / "voice") / f"{scene['id']}.mp3", build_dir / "assets/voice")
    if ep.get("clips"):
        (build_dir / "assets/clips").mkdir()
        for name in {c["file"] for c in ep["clips"]}:
            shutil.copy2(clip_path(ep_dir, name), build_dir / "assets/clips")
    return build_dir


def write_thumbnail_project(ep, ep_dir):
    """A one-page project next to build/ that reuses the template fonts."""
    thumb_dir = ep_dir / "build" / "thumbnail"
    shutil.rmtree(thumb_dir, ignore_errors=True)
    shutil.copytree(TEMPLATE, thumb_dir, ignore=shutil.ignore_patterns("scripts", "music", "sfx", "index.html", "thumbnail.html"))
    (thumb_dir / "index.html").write_text(render_thumbnail_html(ep), encoding="utf-8")
    return thumb_dir


def render_thumbnail(thumb_dir, jpg):
    """Screenshot the page with the Chrome hyperframes renders with (a hyperframes render of a still stalls)."""
    chrome = run(["npx", "--yes", HYPERFRAMES, "browser", "path"], capture_output=True, text=True).stdout.strip().splitlines()[-1]
    png = thumb_dir / "thumbnail.png"
    run([chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
         "--window-size=1080,1920", "--allow-file-access-from-files", "--virtual-time-budget=5000",
         f"--screenshot={png}", (thumb_dir / "index.html").resolve().as_uri()], capture_output=True)
    if not png.exists():
        fail("thumbnail screenshot was not written")
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", png, "-q:v", "2", jpg])


def burn_cover(source, jpg, target):
    """Replace frame 0 with the thumbnail (no frame added, so audio sync and duration are unchanged)."""
    graph = "[1:v][0:v]scale2ref[t][v];[v][t]overlay=enable='eq(n,0)':format=auto,format=yuv420p"
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", source, "-i", jpg, "-filter_complex", graph,
         "-c:v", "libx264", "-crf", 18, "-preset", "medium", "-c:a", "copy", target])


def loudnorm(source, target):
    """Two-pass EBU R128: measure, then apply a linear gain so the result lands on TARGET_LUFS."""
    base = f"loudnorm=I={TARGET_LUFS}:TP={TRUE_PEAK}:LRA={LRA}"
    measure = run(["ffmpeg", "-hide_banner", "-nostats", "-i", source, "-vn", "-af", f"{base}:print_format=json", "-f", "null", "-"],
                  capture_output=True, text=True).stderr
    m = json.loads(measure[measure.rindex("{"):measure.rindex("}") + 1])
    applied = (f"{base}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
               f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", source, "-c:v", "copy", "-af", applied,
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", target])


def story_cut(ep):
    """Where the Story teaser stops: the last scene boundary within STORY_MAX_CUT seconds, so it ends on a finished
    sentence and before the answer. None when no scene ends in time (no Story is made)."""
    cuts = [s["start"] for s in ep["scenes"][1:3] if 5 <= s["start"] <= STORY_MAX_CUT]
    return max(cuts) if cuts else None


def write_story(ep, final, target):
    """epNN-story.mp4: the opening scenes plus the "full video on our profile" card (Instagram and Facebook allow 60 s)."""
    cut = story_cut(ep)
    if cut is None:
        print("story: no scene ends in time, skipped")
        return
    graph = (f"[0:v]trim=0:{cut:g},setpts=PTS-STARTPTS,fps=30,format=yuv420p,setsar=1[a];"
             "[1:v]scale=1080:1920,fps=30,format=yuv420p,setsar=1[b];[a][b]concat=n=2:v=1:a=0[v];"
             f"[0:a]atrim=0:{cut:g},asetpts=PTS-STARTPTS,afade=t=out:st={cut - 0.3:g}:d=0.3,apad=pad_dur={STORY_CARD:g}[s]")
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", final, "-loop", "1", "-t", STORY_CARD, "-i",
         ROOT / "template" / "story-end.png", "-filter_complex", graph, "-map", "[v]", "-map", "[s]", "-c:v", "libx264",
         "-crf", 20, "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", cut + STORY_CARD,
         "-movflags", "+faststart", target])
    print(f"story: {target} ({cut + STORY_CARD:g}s)")


def resolve_episode(ep, durations, alignments):
    pacing = (SINGLE_LEAD, SINGLE_GAP) if single_take(ep) else (VOICE_LEAD, SCENE_GAP)
    timed = derive_timings(ep, durations, alignments, *pacing) if is_derived(ep) else ep
    resolved = resolve_anchors(timed)
    check_timing(resolved)
    return resolved


DRY_CHAR_SECONDS = 0.065  # roughly how fast the cloned voice talks


def silent_take(text, _settings=None, _model=None):
    """A free stand-in for synthesize(): silence as long as the text would take, with even character timings."""
    spoken_text = untagged_text(text) if AUDIO_TAG.search(text) else text
    seconds = len(spoken_text) * DRY_CHAR_SECONDS + 0.3
    out = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
                          "-t", f"{seconds:.2f}", "-q:a", "9", "-f", "mp3", "-"], check=True, capture_output=True).stdout
    n = len(spoken_text)
    return out, {"characters": list(spoken_text), "character_start_times_seconds": [i * DRY_CHAR_SECONDS for i in range(n)],
                 "character_end_times_seconds": [(i + 1) * DRY_CHAR_SECONDS for i in range(n)]}


def dry_snapshot(ep, build_dir):
    """Frames at the middle and end of every scene, for checking layout without paying for voice or a render."""
    starts = [s["start"] for s in ep["scenes"]] + [ep["duration"]]
    times = sorted({round(t, 2) for a, b in zip(starts, starts[1:]) for t in ((a + b) / 2, b - 0.3)})
    os.environ.setdefault("HYPERFRAMES_NO_TELEMETRY", "1")
    result = run(["npx", "--yes", HYPERFRAMES, "snapshot", build_dir, "--at", ",".join(f"{t:g}" for t in times)],
                 capture_output=True, text=True)
    sheet = next((line.strip() for line in result.stdout.splitlines() if "contact-sheet" in line), "(see .hyperframes/artifacts)")
    print(f"dry run, silent voice, {ep['duration']:g}s: frames at {', '.join(f'{t:g}' for t in times)}\ncontact sheet: {sheet}")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1 or not re.fullmatch(EPISODE_ID, args[0]):
        fail("usage: python3 build.py epNN|_name [--html-only|--dry]  (_name = local scratch episode, never built in CI)")
    ep_id = args[0]
    ep_dir = ROOT / "episodes" / ep_id
    if not (ep_dir / "episode.json").exists():
        fail(f"episodes/{ep_id}/episode.json not found")
    load_env()
    source = json.loads((ep_dir / "episode.json").read_text(encoding="utf-8"))
    check_unlocked(source, ep_id)
    check_shape(source)
    check_clip_files(source, ep_dir)
    check_continuity(source, ep_dir)
    check_fresh(source, ep_dir)
    dry ="--dry" in sys.argv
    voice_dir = ep_dir / "out" / "dry-voice" if dry else None  # out/ is gitignored: a dry run never touches voice/
    if dry:
        shutil.rmtree(voice_dir, ignore_errors=True)
    durations, alignments = ensure_voice(source, ep_dir, need_alignment=is_derived(source), voice_dir=voice_dir,
                                         synth=silent_take if dry else None)
    ep = assign_looks(place_clips(resolve_episode(source, durations, alignments), ep_dir))
    for warning in episode_warnings(source, ep):
        print(f"warning: {warning}")
    build_dir = write_project(ep, ep_dir, durations, voice_dir)
    thumb_dir = write_thumbnail_project(ep, ep_dir)
    print(f"html: {build_dir / 'index.html'} ({ep['duration']:g}s), thumbnail: {thumb_dir / 'index.html'}")
    if dry:
        return dry_snapshot(ep, build_dir)
    if "--html-only" in sys.argv:
        return

    out_dir = ep_dir / "out"
    out_dir.mkdir(exist_ok=True)
    raw, covered = out_dir / "raw.mp4", out_dir / "covered.mp4"
    final, preview, thumb = out_dir / f"{ep_id}.mp4", out_dir / f"{ep_id}-preview.mp4", out_dir / f"{ep_id}-thumbnail.jpg"
    os.environ.setdefault("HYPERFRAMES_NO_TELEMETRY", "1")
    run(["npx", "--yes", HYPERFRAMES, "render", build_dir, "--output", raw, "--strict", "--quiet"])
    render_thumbnail(thumb_dir, thumb)
    burn_cover(raw, thumb, covered)
    loudnorm(covered, final)
    raw.unlink()
    covered.unlink()
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", final, "-c:v", "libx264", "-crf", PREVIEW_CRF,
         "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", preview])
    if preview.stat().st_size >= PREVIEW_MAX_BYTES:
        fail(f"preview is {preview.stat().st_size / 1e6:.1f} MB, over the 50 MB Telegram limit")
    try:
        write_story(ep, final, out_dir / f"{ep_id}-story.mp4")
    except subprocess.CalledProcessError as error:  # extra reach only: the episode still ships
        print(f"warning: no Story teaser: {error.stderr or error}")
    print(f"thumbnail: {thumb}")
    print(f"final: {final}\npreview: {preview} ({preview.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        fail(f"{Path(str(error.cmd[0])).name} exited with {error.returncode}\n{error.stderr or ''}")
