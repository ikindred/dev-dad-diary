"""Per-platform post text, from the optional "posts" block of episode.json.

  "posts": {
    "facebook":  {"text": "..."},
    "instagram": {"text": "...", "hashtags": ["#dev", "dadlife"]},
    "tiktok":    {"text": "...", "hashtags": ["..."]},
    "youtube":   {"title": "...", "description": "..."}        (the Short's title and description)
  }

A platform without a block, or an episode without "posts", falls back to the old behaviour: "caption", else "title",
the same text everywhere. Hashtags are appended to the text on their own line.
"""
import re

PLATFORMS = ("facebook", "instagram", "tiktok")
KNOWN = PLATFORMS + ("youtube",)
TIKTOK_LIMIT = 2200
YOUTUBE_TITLE_LIMIT = 100  # Upload-Post answers HTTP 400 past this; publish.py cuts at a natural break
INSTAGRAM_HASHTAG_LIMIT = 30
HASHTAG = re.compile(r"#\w+")


def fallback_text(ep):
    return (ep.get("caption") or ep["title"]).strip()


def block(ep, platform):
    found = (ep.get("posts") or {}).get(platform)
    return found if isinstance(found, dict) else None


def hashtags(entry):
    return ["#" + tag.strip().lstrip("#") for tag in entry.get("hashtags") or []]


def platform_text(ep, platform):
    """The exact text queued on the platform."""
    entry = block(ep, platform)
    if not entry:
        return fallback_text(ep)
    text = entry["text"].strip()
    tags = hashtags(entry)
    return f"{text}\n\n{' '.join(tags)}" if tags else text


def youtube(ep):
    """-> (title, description) for the YouTube Short; falls back to the episode title and caption."""
    entry = block(ep, "youtube")
    if not entry:
        return ep["title"].strip(), (ep.get("caption") or "").strip()
    return entry["title"].strip(), (entry.get("description") or "").strip()


def validate(ep):
    """-> (errors, warnings). Errors stop the build; warnings are shown and never block."""
    posts = ep.get("posts")
    if posts is None:
        return [], youtube_title_warnings(ep)
    if not isinstance(posts, dict):
        return ["posts must be an object keyed by platform"], []
    errors, warnings = [], []
    for name in posts:
        if name not in KNOWN:
            errors.append(f"posts.{name}: unknown platform (use {', '.join(KNOWN)})")
    for name in PLATFORMS:
        if name in posts:
            errors += check_platform(name, posts[name])
    if "youtube" in posts:
        errors += check_youtube(posts["youtube"])
    if errors:
        return errors, []
    if "tiktok" in posts and len(platform_text(ep, "tiktok")) > TIKTOK_LIMIT:
        warnings.append(f"tiktok text is {len(platform_text(ep, 'tiktok'))} characters, over the {TIKTOK_LIMIT} limit")
    if "instagram" in posts:
        count = len(HASHTAG.findall(platform_text(ep, "instagram")))
        if count > INSTAGRAM_HASHTAG_LIMIT:
            warnings.append(f"instagram has {count} hashtags, over the {INSTAGRAM_HASHTAG_LIMIT} limit")
    return errors, warnings + youtube_title_warnings(ep)


def youtube_title_warnings(ep):
    if not block(ep, "youtube") and not isinstance(ep.get("title"), str):
        return []
    title = youtube(ep)[0]
    if len(title) <= YOUTUBE_TITLE_LIMIT:
        return []
    where = "posts.youtube.title" if block(ep, "youtube") else "the title (YouTube's fallback)"
    return [f"{where} is {len(title)} characters, over YouTube's {YOUTUBE_TITLE_LIMIT}: "
            "publish.py ends it at the last natural break and puts the full title atop the description; "
            "shorten it to choose the words yourself"]


def check_platform(name, entry):
    if not isinstance(entry, dict):
        return [f"posts.{name} must be an object with a text"]
    if not isinstance(entry.get("text"), str) or not entry["text"].strip():
        return [f"posts.{name}.text is empty: write the caption, or remove the {name} block to use the default text"]
    tags = entry.get("hashtags", [])
    if not isinstance(tags, list) or not all(isinstance(t, str) and re.fullmatch(r"#?\w+", t.strip()) for t in tags):
        return [f"posts.{name}.hashtags must be a list of single words like \"#devdad\""]
    return []


def check_youtube(entry):
    if not isinstance(entry, dict) or not isinstance(entry.get("title"), str) or not entry["title"].strip():
        return ["posts.youtube.title is empty: write the title, or remove the youtube block"]
    if not isinstance(entry.get("description", ""), str):
        return ["posts.youtube.description must be text"]
    return []
