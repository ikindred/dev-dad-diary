"""Self-check for posts.py. Run: python3 tests/test_posts.py"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import posts  # noqa: E402

EP01 = json.loads((ROOT / "episodes/ep01/episode.json").read_text(encoding="utf-8"))


def episode(**extra):
    return {"title": " The title ", **extra}


def test_without_posts_every_platform_gets_the_title():
    ep = episode()
    assert [posts.platform_text(ep, p) for p in posts.PLATFORMS] == ["The title"] * 3


def test_caption_beats_title_in_the_fallback():
    ep = episode(caption=" Caption text ")
    assert [posts.platform_text(ep, p) for p in posts.PLATFORMS] == ["Caption text"] * 3


def test_ep01_still_posts_its_title_so_the_queued_text_is_unchanged():
    assert "posts" not in EP01
    assert [posts.platform_text(EP01, p) for p in posts.PLATFORMS] == [EP01["title"]] * 3


def test_each_platform_uses_its_own_block():
    ep = episode(posts={"facebook": {"text": "FB text"}, "tiktok": {"text": "TT text", "hashtags": ["#devdad", "dad"]}})
    assert posts.platform_text(ep, "facebook") == "FB text"
    assert posts.platform_text(ep, "tiktok") == "TT text\n\n#devdad #dad"


def test_platform_without_a_block_falls_back_while_others_use_theirs():
    ep = episode(caption="Shared", posts={"instagram": {"text": "IG only"}})
    assert posts.platform_text(ep, "instagram") == "IG only"
    assert posts.platform_text(ep, "facebook") == "Shared"
    assert posts.platform_text(ep, "tiktok") == "Shared"


def test_hashtags_are_appended_on_their_own_line_and_get_one_hash():
    ep = episode(posts={"instagram": {"text": "  Hello  ", "hashtags": ["#a", "b", " #c "]}})
    assert posts.platform_text(ep, "instagram") == "Hello\n\n#a #b #c"


def test_empty_hashtag_list_adds_nothing():
    ep = episode(posts={"instagram": {"text": "Hello", "hashtags": []}})
    assert posts.platform_text(ep, "instagram") == "Hello"


def test_youtube_uses_its_block_or_falls_back_to_title_and_caption():
    ep = episode(caption="Cap", posts={"youtube": {"title": "YT title", "description": "YT body"}})
    assert posts.youtube(ep) == ("YT title", "YT body")
    assert posts.youtube(episode(caption="Cap")) == ("The title", "Cap")
    assert posts.youtube(episode()) == ("The title", "")


def test_a_valid_or_missing_posts_block_has_no_errors():
    assert posts.validate(episode()) == ([], [])
    ep = episode(posts={"facebook": {"text": "a"}, "instagram": {"text": "b", "hashtags": ["#x"]}, "youtube": {"title": "t"}})
    assert posts.validate(ep) == ([], [])


def test_present_platform_block_with_empty_text_is_a_clear_error():
    for name in posts.PLATFORMS:
        for bad in ({"text": ""}, {"text": "   "}, {}, {"hashtags": ["#a"]}):
            errors, _ = posts.validate(episode(posts={name: bad}))
            assert len(errors) == 1 and f"posts.{name}.text is empty" in errors[0], (name, bad, errors)


def test_other_shape_mistakes_are_errors():
    cases = [
        {"twitter": {"text": "x"}},
        {"facebook": "just text"},
        {"instagram": {"text": "x", "hashtags": "#a"}},
        {"instagram": {"text": "x", "hashtags": ["two words"]}},
        {"youtube": {"title": " "}},
        {"youtube": {"title": "t", "description": 5}},
    ]
    for case in cases:
        errors, _ = posts.validate(episode(posts=case))
        assert errors, case
    assert posts.validate(episode(posts=["facebook"]))[0]


def test_long_tiktok_text_only_warns():
    ep = episode(posts={"tiktok": {"text": "x" * 2201}})
    errors, warnings = posts.validate(ep)
    assert errors == [] and len(warnings) == 1 and "tiktok" in warnings[0] and "2201" in warnings[0]
    assert posts.validate(episode(posts={"tiktok": {"text": "x" * 2200}})) == ([], [])


def test_tiktok_limit_counts_the_appended_hashtags():
    ep = episode(posts={"tiktok": {"text": "x" * 2195, "hashtags": ["#abcdef"]}})
    assert posts.validate(ep)[1]


def test_too_many_instagram_hashtags_only_warns():
    tags = [f"#t{i}" for i in range(31)]
    errors, warnings = posts.validate(episode(posts={"instagram": {"text": "x", "hashtags": tags}}))
    assert errors == [] and len(warnings) == 1 and "31 hashtags" in warnings[0]
    assert posts.validate(episode(posts={"instagram": {"text": "x", "hashtags": tags[:30]}})) == ([], [])


def test_instagram_hashtags_written_inside_the_text_are_counted_too():
    text = "hello " + " ".join(f"#t{i}" for i in range(31))
    assert posts.validate(episode(posts={"instagram": {"text": text}}))[1]


def test_youtube_title_over_100_characters_warns_for_the_block_or_the_fallback_title():
    long = "AI Dad Hack #7: " + "word " * 20
    errors, warnings = posts.validate(episode(posts={"youtube": {"title": long}}))
    assert errors == [] and len(warnings) == 1 and "posts.youtube.title" in warnings[0] and "100" in warnings[0]
    errors, warnings = posts.validate(episode(title=long))
    assert errors == [] and len(warnings) == 1 and "fallback" in warnings[0]
    assert posts.validate(episode(title="x" * 100)) == ([], [])
    assert posts.validate(episode(title=long, posts={"youtube": {"title": "Short one"}})) == ([], [])


if __name__ == "__main__":
    for name, check in list(globals().items()):
        if name.startswith("test_"):
            check()
            print("ok", name)
