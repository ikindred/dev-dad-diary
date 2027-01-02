"""SOUND_MOTIONS: the continuous motions every scene type animates in template/index.html, and when they run.

scripts/sfx_from_beats.py turns each motion into a train of sound cues and build.py warns when a motion has no sound,
so a new component can't ship silent. Every name in scenes.SCENE_TYPES needs an entry (tests/test_scenes.py checks);
an empty list means "checked: nothing moves on its own here beyond entrances and beats".

Not called MOTIONS because scenes.MOTIONS already names the entrance motions (rise, pop, slide...).

An entry is {"kind", "el", "when"}. when(s, L) reads the resolved scene s (every beat already in seconds from the scene
start, as the template sees it) and L, the scene's length, and returns the motion's windows in seconds from the scene
start: one (start, end) or (start, end, x) tuple, a list of them, or [] when the scene doesn't draw that part.
x is the step count for "countup", the character count for "typing" and the period for the repeating kinds.
The formulas copy the template's (cited by component), so the sound lands on the motion.

Kinds (sound in scripts/sfx_from_beats.py):
  countup  a number climbs          count blips rising in pitch, at most 12/s, a ding on the final value
  fill     a bar, bottle or track fills   one fill riser (fill-long when the fill runs 1 s or more)
  drain    a meter or battery empties     one falling drain tone
  clock    a wall clock or dial turns     tick/tock every 0.8 s
  timer    a REC or digital timer runs    a soft tick every 1 s
  typing   text types itself              a key per ~2 characters, timing jittered +-15%
  wave     a mic pulse, waveform, voice orb or sound rings   a low hum every 1 s
  draw     a doodle or line draws itself  scribble (0.8 s or more) or scribble-short
  ring     a phone rings, an alarm or siren goes   a ring buzz every 1 s
  scroll   a feed or list scrolls         a swish per flick
  drop     items fall or tumble into place     a plop per item
  float    hearts, z's or bubbles float up     a quiet bubble every 1.2 s
Idle loops (blinks, bobbing, breathing, twinkles, gentle sways, glows) get no sound on purpose: they never stop.
"""

KINDS = ("countup", "fill", "drain", "clock", "timer", "typing", "wave", "draw", "ring", "scroll", "drop", "float")


def M(kind, el, when):
    assert kind in KINDS, kind
    return {"kind": kind, "el": el, "when": when}


def num(s, key, default):
    """A beat or number from the scene, else the template's default (the template's `sc.key ?? default`)."""
    v = s.get(key)
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else default


def spread(L, i, n, lead=0.6, share=0.7):
    """The template's spread(): item i of n spread over the scene, seconds from its start."""
    return lead + (i * max(0.5, L * share - lead)) / max(1, n)


def item_at(x, L, i, n, lead=0.6, share=0.7):
    """The template's itemAt(): an item's own "at" if it has one, else spread()."""
    return x["at"] if isinstance(x, dict) and isinstance(x.get("at"), (int, float)) else spread(L, i, n, lead, share)


def text_of(x):
    """The template's itemText()."""
    return x if isinstance(x, str) else str((x or {}).get("text", ""))


def items(s, key):
    v = s.get(key)
    return v if isinstance(v, list) else []


def typed(lines, start, want_per_char, cap, room, base=0.0, after=0.0, empty=0.1):
    """Sequential typing like the chat/code components: each line wants min(cap, want_per_char*len + base) + after
    seconds (an empty line `empty`), squeezed to fit room (at least 0.6 s). -> (start, end, total characters)."""
    want = [min(cap, want_per_char * len(text_of(l)) + base) + after if text_of(l) else empty for l in lines]
    squeeze = min(1, max(0.6, room) / max(1e-9, sum(want))) if want else 1
    return (start, start + sum(want) * squeeze, sum(len(text_of(l)) for l in lines))


def windows(motion, s, L):
    """Normalized windows of one motion for one resolved scene: a list of (start, end, x-or-None)."""
    got = motion["when"](s, L)
    got = [got] if isinstance(got, tuple) else list(got or [])
    out = []
    for w in got:
        a, b = float(w[0]), float(w[1])
        out.append((a, max(a, b), w[2] if len(w) > 2 else None))
    return out


def episode_motions(resolved):
    """Every motion window of a resolved episode (build.resolve_episode), in seconds from the start of the film:
    a list of (scene, kind, el, start, end, x), clipped to the scene. A scene ends where the next one starts."""
    scenes = resolved["scenes"]
    out = []
    for i, sc in enumerate(scenes):
        end = scenes[i + 1]["start"] if i + 1 < len(scenes) else resolved["duration"]
        L = end - sc["start"]
        for motion in SOUND_MOTIONS.get(sc["type"], []):
            for a, b, x in windows(motion, sc, L):
                a, b = max(0.0, a), min(L, b)
                if a <= L:
                    out.append((sc, motion["kind"], motion["el"], sc["start"] + a, sc["start"] + max(a, b), x))
    return out


# ---- shared helpers for the entries below ----

def _loop(a, b, period):
    """A repeating motion from a to b, or nothing when the template's loop never runs (a >= b)."""
    return (a, b, period) if a < b else []


def _every(a, stop, step):
    """The template's `for (let a = a0; a < stop; a += step)` loop: one (a, a) window per start."""
    out = []
    while a < stop:
        out.append((a, a))
        a += step
    return out


def _drops(xs, L, lead, share, plus=0.0):
    """One (t, t) window per item landing at its itemAt beat (+ plus)."""
    return [(item_at(x, L, i, len(xs), lead, share) + plus,) * 2 for i, x in enumerate(xs)]


def _item_ats(s, L, key, lead, share):
    """Each item's beat via the template's itemAt() with that builder's lead and share."""
    xs = items(s, key)
    return [item_at(x, L, i, len(xs), lead, share) for i, x in enumerate(xs)]


def _lsk_seq(start, texts, room_end):
    """lskq/lskdoc: lines typing one after another from start, 0.2 s apart (min(1.6, 0.045 * length) s each)."""
    out, a = [], min(room_end, start)
    for x in texts:
        n = len(text_of(x)); d = min(1.6, 0.045 * n); out.append((a, a + d, n)); a += d + 0.2
    return out


def _lskq_lines(s, L):
    """lskq: lines start at the last tab (itemAt 0.5, 0.3) + 0.4, at most L - 1.2."""
    last = max([0.5] + _item_ats(s, L, "tabs", 0.5, 0.3))
    return _lsk_seq(last + 0.4, items(s, "lines"), L - 1.2)


def _lskset_k(s, L):
    """lskset: the tick moment kAt = wave tile + 0.5 (wave at, L * 0.7, after mic at + 0.3), at most L - 0.4."""
    tile = lambda k, d: (s.get(k) or {}).get("at") if isinstance((s.get(k) or {}).get("at"), (int, float)) else d
    m = min(L - 1.4, tile("mic", L * 0.55))
    w = min(L - 0.9, max(m + 0.3, tile("wave", L * 0.7)))
    return min(L - 0.4, w + 0.5)


def _lsktalk_times(s, L):
    """lsktalk: (typing windows, voiceAt, stopAt) as the template computes them."""
    ats = _item_ats(s, L, "lines", 0.5, 0.45)
    typ = [(a, a + min(1.6, 0.045 * len(text_of(x))), len(text_of(x))) for a, x in zip(ats, items(s, "lines"))]
    last = max([0.5] + [w[1] for w in typ])
    sd = min(L - 4, max(last + 0.1, s["sendAt"]) if isinstance(s.get("sendAt"), (int, float)) else last + 0.3)
    v = min(L - 3.2, max(sd + 0.6, s["voiceAt"]) if isinstance(s.get("voiceAt"), (int, float)) else sd + 0.8)
    st = min(L - 0.9, num(s, "stopAt", L * 0.85))
    return typ, v, st


def _lskdoc_typing(s, L):
    """lskdoc: ask at askAt + 0.3, ask2 0.1 s after; the lines after the last tab + 0.3 (tabs: docAt + 0.4, 0.4 s apart)."""
    a = num(s, "askAt", 0.4) + 0.3
    out = [(a, a + min(1.6, 0.045 * len(s.get("ask") or "")), len(s.get("ask") or ""))]
    e = out[0][1]
    if s.get("ask2"):
        n = len(s["ask2"]); out.append((e + 0.1, e + 0.1 + min(1.6, 0.045 * n), n)); e = out[-1][1]
    q = min(L - 2.6, num(s, "qAt", e + 0.5))
    d = min(L - 1.8, max(q + 0.3, s["docAt"]) if isinstance(s.get("docAt"), (int, float)) else q + 1.2)
    tabs = [min(L - 0.5, x["at"]) if isinstance(x, dict) and isinstance(x.get("at"), (int, float)) else d + 0.4 + 0.4 * i
            for i, x in enumerate(items(s, "tabs"))]
    last = max([d + 0.4] + tabs)
    return out + _lsk_seq(last + 0.3, items(s, "lines"), L - 1)


def _ulmask_typing(s, L):
    """ulmask: each prompt line types at its beat (itemAt 0.5, 0.45; min(1.6, 0.045 * length) s)."""
    return [(a, a + min(1.6, 0.045 * len(text_of(x))), len(text_of(x))) for a, x in zip(_item_ats(s, L, "lines", 0.5, 0.45), items(s, "lines"))]


def _acdq_fill(s, L):
    """acdq: the progress bar fills from markAt (L * 0.45, at most L - 0.4 - 0.4 * rows) for 0.4 s per row."""
    n = len(items(s, "rows"))
    m = min(L - 0.4 - 0.4 * n, num(s, "markAt", L * 0.45))
    return (m, m + 0.4 * n) if n else []


def _acdadd_typing(s, L):
    """acdadd: the query types at queryAt (0.5) for min(1.6, 0.06 * length) s."""
    q = str(s.get("query") or ""); a = num(s, "queryAt", 0.5)
    return (a, a + min(1.6, 0.06 * len(q)), len(q))


def _acdask_typing(s, L):
    """acdask: each prompt line types at its beat (itemAt 0.5, 0.45; min(1.6, 0.045 * length) s)."""
    return [(a, a + min(1.6, 0.045 * len(text_of(x))), len(text_of(x))) for a, x in zip(_item_ats(s, L, "lines", 0.5, 0.45), items(s, "lines"))]


def _acdstep_typing(s, L):
    """acdstep: each "me" turn pops at its beat (itemAt 0.4, 0.75) and types 0.25 s later for min(1.2, 0.05 * length) s."""
    out = []
    for a, x in zip(_item_ats(s, L, "turns", 0.4, 0.75), items(s, "turns")):
        if isinstance(x, dict) and x.get("who") == "me":
            n = len(text_of(x)); out.append((a + 0.25, a + 0.25 + min(1.2, 0.05 * n), n))
    return out


def _inbask_typing(s, L):
    """inbask: each prompt line types at its beat (itemAt 0.5, 0.45; min(1.6, 0.045 * length) s)."""
    return [(a, a + min(1.6, 0.045 * len(text_of(x))), len(text_of(x))) for a, x in zip(_item_ats(s, L, "lines", 0.5, 0.45), items(s, "lines"))]


def _inbsend_typing(s, L):
    """inbsend: ask at askAt + 0.3, ask2 0.1 s after; the draft lines from draftAt + 0.4 (ask end + 0.6, at least ask end
    + 0.2, at most L - 4.6, never before 0.2), 0.15 s apart; the send line at sendAt + 0.3 (L * 0.5, after the draft, at most L - 3.4)."""
    seg = lambda a, txt: (a, a + min(1.6, 0.045 * len(txt)), len(txt))
    a = num(s, "askAt", 0.4) + 0.3
    out = [seg(a, s.get("ask") or "")]
    e = out[-1][1]
    if s.get("ask2"):
        out.append(seg(e + 0.1, s["ask2"])); e = out[-1][1]
    d = max(0.2, min(L - 4.6, max(e + 0.2, s["draftAt"]) if isinstance(s.get("draftAt"), (int, float)) else e + 0.6))
    a = d + 0.4
    for x in items(s, "draft"):
        w = seg(a, text_of(x)); out.append(w); a = w[1] + 0.15
    sa = max(0.2, min(L - 3.4, max(a, num(s, "sendAt", L * 0.5))))
    out.append(seg(sa + 0.3, s.get("send") or ""))
    return out


def _gcd_ask_end(s, L):
    """gcdadd: the end of the typed ask (askAt 0.4 + 0.3 + min(1.6, 0.045 * length)), then ask2 0.1 s later the same way."""
    a = num(s, "askAt", 0.4) + 0.3
    e = a + min(1.6, 0.045 * len(s.get("ask") or ""))
    n2 = len(s.get("ask2") or "")
    return e + 0.1 + min(1.6, 0.045 * n2) if n2 else e


def _gcd_add(s, L):
    """gcdadd's addAt: allowAt + 0.5 (allowAt: toolAt + 1.2; toolAt: ask end + 0.4), at most L - 0.4 - 0.35 * events."""
    tool = num(s, "toolAt", _gcd_ask_end(s, L) + 0.4)
    allow = num(s, "allowAt", tool + 1.2)
    return min(L - 0.4 - 0.35 * len(items(s, "events")), num(s, "addAt", allow + 0.5))


def _wbd_done(s, L):
    """wbdask end of dictation: doneAt (at least the last line's end + 0.1) or the last line's end + 0.3, at most L - 1.8."""
    last = max([0.5] + [a + min(1.6, 0.045 * len(text_of(x))) for a, x in zip(_item_ats(s, L, "lines", 0.5, 0.45), items(s, "lines"))])
    d = s.get("doneAt")
    return min(L - 1.8, max(last + 0.1, d) if isinstance(d, (int, float)) and not isinstance(d, bool) else last + 0.3)


def _wbd_sort(s, L):
    """wbdsort's sortAt: L * 0.35 by default, at most L - 2.0."""
    return min(L - 2.0, num(s, "sortAt", L * 0.35))


def _wbd_days(s, L):
    """wbdtime's daysAt: the ask's end + 0.3 by default, at most L - 2.0."""
    a = num(s, "askAt", 0.4) + 0.3
    return min(L - 2.0, num(s, "daysAt", a + min(1.6, 0.045 * len(s.get("ask") or "")) + 0.3))


def _beats(s, L, key, lead, share):
    """(beat, item) for every item in s[key]; item is {} when not a dict."""
    xs = items(s, key)
    return [(item_at(x, L, i, len(xs), lead, share), x if isinstance(x, dict) else {}) for i, x in enumerate(xs)]


def _typed_at(lines, start, per, cap, base, room, floor):
    """Like typed(), but with the room floor as a parameter and a line's own "at" restarting the clock (snapask, cribside)."""
    if not lines:
        return []
    want = [min(cap, per * len(text_of(l)) + base) for l in lines]
    squeeze = min(1, max(floor, room) / max(1e-9, sum(want)))
    first, a = None, start
    for l, w in zip(lines, want):
        a = l["at"] if isinstance(l, dict) and isinstance(l.get("at"), (int, float)) else a
        first = a if first is None else first
        a += w * squeeze
    return (first, a, sum(len(text_of(l)) for l in lines))


def _lines_typed(lines, L, lead, share, dur):
    """Lines that wipe in (clip-path, ease none) at their itemAt beats; dur(text) -> seconds. -> (start, end, chars)."""
    if not lines:
        return []
    ats = [item_at(x, L, i, len(lines), lead, share) for i, x in enumerate(lines)]
    return (min(ats), max(a + dur(text_of(x)) for a, x in zip(ats, lines)), sum(len(text_of(x)) for x in lines))


def _dictation(s, L):
    """The mic-dictation components (nightmic, armmic, doormic, couchmic, walkmic): (mic tap, send)."""
    return num(s, "micAt", min(1.2, L * 0.15)), num(s, "sendAt", L * 0.86)


def _clamped_lines(lines, L, floor, lead, share, per=0.02, cap=0.55):
    """Prompt lines that wipe in no earlier than `floor` (recapflip, famprompt): max(floor, itemAt) for min(cap, per*len) s.
    -> ((start, end, chars), last) or ([], floor) when there are no lines."""
    if not lines:
        return [], floor
    ats = [max(floor, item_at(x, L, i, len(lines), lead, share)) for i, x in enumerate(lines)]
    last = max(floor, max(a + min(cap, per * len(text_of(x))) for a, x in zip(ats, lines)))
    return (min(ats), last, sum(len(text_of(x)) for x in lines)), last


def _famprompt(s, L):
    """famprompt (template 7904): the prompt's typing window and the work spinner's start (wAt)."""
    g = num(s, "toggleAt", 1.2)
    window, last = _clamped_lines(items(s, "prompt"), L, g + 1.3, g + 1.3, 0.45)
    send = max(last + 0.1, num(s, "sendAt", last + 0.4))
    return window, max(send + 0.3, num(s, "workAt", send + 0.6))


def _tutorsay_said(s, L):
    """tutorsay (template 7732): the spoken lines wipe in at itemAt(0.5, 0.4) for min(0.6, 0.025*len) s."""
    return _lines_typed(items(s, "say"), L, 0.5, 0.4, lambda x: min(0.6, 0.025 * len(x)))


def _dayclock(s, L):
    """dayclock (template BUILD.dayclock): each stop's beat (itemAt 0.3, 0.75); the task typing window from taskAt + 0.4."""
    st = items(s, "stops")
    ats = [item_at(x, L, i, len(st), 0.3, 0.75) for i, x in enumerate(st)]
    task = items(s, "task")
    if not task or not ats:
        return ats, []
    k = num(s, "taskAt", min(L - 2.5, ats[-1] + 1.2)) + 0.4
    durs = [min(0.6, 0.025 * len(text_of(x))) for x in task]
    return ats, (k, k + sum(durs) + 0.05 * (len(durs) - 1), sum(len(text_of(x)) for x in task))


def _adh28_typed(lines, start=0.4):
    """ep128 ADH28_type: lines wipe in one after another from start, each min(0.6, 0.025*len) + 0.05 apart. -> (start, end, chars), end."""
    durs = [min(0.6, 0.025 * len(text_of(x))) for x in lines]
    end = start + sum(durs) + 0.05 * len(durs)
    return (start, end - 0.05, sum(len(text_of(x)) for x in lines)), end


def _remembernote_rules(s, L):
    """remembernote: each rule row writes in for 0.45 s at max(sent + 0.4 + i*0.15, itemAt 0.4, 0.6); sent = typed end + 0.5."""
    _, end = _adh28_typed(items(s, "prompt"))
    sent = end + 0.5
    R = items(s, "rules")
    return [(a, a + 0.45) for a in (max(sent + 0.4 + i * 0.15, item_at(x, L, i, len(R), 0.4, 0.6)) for i, x in enumerate(R))]



def _krm_lines(s):
    """ep129 KRM_LINES: the dictated lines write in from 0.8 s, each min(1.4, 0.05*len) then 0.1 s apart. -> (start, end, chars)."""
    X = items(s, "lines")
    durs = [min(1.4, 0.05 * len(text_of(x))) for x in X]
    return (0.8, 0.8 + sum(durs) + 0.1 * max(0, len(durs) - 1), sum(len(text_of(x)) for x in X)) if X else []


def _tlclaim_rings(s, L):
    """tlclaim: the mic rings pulse every 1.0 s from the first word's beat - 0.3 to the last word's + 0.6 (itemAt 1.9, 0.55)."""
    ats = _item_ats(s, L, "words", 1.9, 0.55)
    return _loop(ats[0] - 0.3, ats[-1] + 0.6, 1.0) if ats else []


# ---- per-component timing helpers (template formulas) ----

def _voicenote_rec(s, L):
    rec = num(s, "recAt", 0.6)
    return rec, rec + max(1.5, num(s, "stopAt", L * 0.72) - rec)


def _budgetbar_ats(s, L):
    return _item_ats(s, L, "parts", 0.7, 0.55)


def _splitflow_draws(s, L):
    out = []
    for i, key in enumerate(("left", "right")):
        side = s.get(key) if isinstance(s.get(key), dict) else {}
        if (side.get("art") or "calm") == "force":
            continue
        a = num(side, "at", L * 0.5 if i else 0.1) + 0.4
        while a < L - 0.4:
            out.append((a, a + 1.6))
            a += 2.2
    return out


def _bagspread_drops(s, L):
    its, snap = items(s, "items"), num(s, "snapAt", L * 0.6)
    return [(a, a) for a in (num(it, "at", 0.6 + i * max(0.3, snap - 1.4) / len(its)) for i, it in enumerate(its))]


def _taskpile_drops(s, L):
    ts = items(s, "tasks")
    return [(a, a) for a in (num(it, "at", 0.6 + i * max(0.5, L * 0.8 - 0.6) / len(ts)) for i, it in enumerate(ts))]


def _seesaw_drops(s, L):
    def blocks(side):
        return (s.get(side) or {}).get("blocks") or []
    return [(0.7 + i * 0.18, 0.7 + i * 0.18) for i in range(len(blocks("left")) + len(blocks("right")))]


def _letterfold_pen(s, L):
    lines, end, out = items(s, "lines"), 1.4, []
    for i, ln in enumerate(lines):
        at = max(item_at(ln, L, i, len(lines), 1.4, 0.6), end)
        dur = min(1.1, 0.35 + 0.025 * len(text_of(ln)))
        out = out[:-1] + [(out[-1][0], at + dur)] if out and at <= out[-1][1] + 0.05 + 1e-6 else out + [(at, at + dur)]
        end = at + dur + 0.05
    return out


def _onehand_bursts(s, L):
    at, span, n = num(s, "typeAt", min(2, L * 0.3)), max(1.6, min(4, L * 0.45)), len(str(s.get("typed", "")))
    return [(at + k * span / 4, at + k * span / 4 + span / 4 * 0.6, max(1, int(n / 4 + 0.5))) for k in range(4)] if n else []


def _callread_read(s, L):
    lines = items(s, "lines")
    if not lines:
        return []
    read = num(s, "readAt", 0.9)
    share = max(0.8, (L * 0.62 - read) / len(lines))
    last = lines[-1]
    end = (last["at"] if isinstance(last, dict) and isinstance(last.get("at"), (int, float)) else read + (len(lines) - 1) * share) + share
    return _loop(read, end - 0.2, 1.0)


def _cribside_typing(s, L):
    att = num(s, "photoAt", num(s, "plusAt", 0.9) + 1.6)
    pa, send = num(s, "promptAt", att + 0.8), num(s, "sendAt", L - 0.9)
    return _typed_at(items(s, "prompt"), pa, 0.05, 1.6, 0.2, send - pa - 0.4, 0.6)


def _quizcard_typing(s, L):
    rs = items(s, "rounds")
    if not all(isinstance(r, dict) and isinstance(r.get("at"), (int, float)) for r in rs):
        return []
    out = []
    for i, r in enumerate(rs):
        a0, a1, ans = r["at"], rs[i + 1]["at"] if i + 1 < len(rs) else L, str(r.get("a", ""))
        ta = a0 + min(0.9, max(1.2, a1 - a0) * 0.25)
        out.append((ta, ta + min(1.4, max(0.4, 0.05 * len(ans))), len(ans)))
    return out


def _aislesort_drops(s, L):
    gs, out = items(s, "groups"), []
    for i, g in enumerate(gs):
        a = item_at(g, L, i, len(gs), 0.6, 0.55)
        out += [(a + 0.2 + k * 0.14, a + 0.2 + k * 0.14) for k in range(len((g if isinstance(g, dict) else {}).get("items") or []))]
    return out


def _ruleof3_tiles(s, L):
    tiles = items(s, "tiles")
    return [(x if isinstance(x, dict) else {}, item_at(x, L, i, len(tiles), 0.9, 0.7)) for i, x in enumerate(tiles)]


def _soothekit_fans(s, L):
    tools = items(s, "tools")
    return [w for i, x in enumerate(tools) if isinstance(x, dict) and x.get("icon") == "noise"
            for w in [_loop(item_at(x, L, i, len(tools), 0.7, 0.7) + 0.3, L - 0.3, 0.9)] if w]


def _alertladder_sirens(s, L):
    out = []
    for i, tier in enumerate(items(s, "tiers")):
        flags = tier.get("flags") or []
        if tier.get("tone") != "er" or not flags:
            continue
        f0 = num(flags[0] if isinstance(flags[0], dict) else {}, "at", 0.6 + i * L * 0.45)
        out += [w for w in [_loop(num(tier, "at", max(0.1, f0 - 0.3)) + 0.3, L - 0.3, 0.6)] if w]
    return out


def _feedscroll_flicks(s, L):
    n, out, a = len(items(s, "thumbs")), [], 0.9
    while a < L - 0.6 and len(out) < 2 * n:
        out.append((a, a))
        a += max(0.9, (L - 1.4) / (n + 1))
    return out


def _flagsplit_siren(s, L):
    groups = items(s, "groups")
    total, idx, out = sum(len(items(g, "items")) for g in groups), 0, []
    for g in groups:
        its = items(g, "items")
        first = item_at(its[0], L, idx, total, 0.6, 0.7) if its else -0.4  # JS: null - 0.4
        idx += len(its)
        if g.get("tone") == "er":
            out.append((max(0.05, first - 0.4) + 0.4, L - 0.3, 0.7))
    return out


def _shiftbar_shifts(s, L):
    """(start, grow duration, handoff pin time or None) per shift, in the template's from-order."""
    H = num(s, "hours", 10) or 10
    order = sorted(items(s, "shifts"), key=lambda x: num(x, "from", 0))
    out = []
    for k, sh in enumerate(order):
        a = item_at(sh, L, k, len(order), 0.9, 0.5)
        dur = max(0.5, min(1.2, (num(sh, "to", 0) - num(sh, "from", 0)) / H * 2.4))
        pin = num(s, "handoffAt", a + dur + 0.1) if k and order[k - 1].get("to") == sh.get("from") else None
        out.append((a, dur, pin))
    return out


def _normalnote_timer(s, L):
    ta = min(num(s, "timerAt", L * 0.75), L - 0.8)
    return (ta + 0.2, ta + 0.2 + max(0.6, L - ta - 0.2), 1.0) if s.get("timer") else []


def _lolabuzz_buzz(s, L):
    msgs = items(s, "msgs")
    return [(a + 0.05, a + 0.4, 1.0) for a in (item_at(m, L, i, len(msgs), 0.8, 0.6) for i, m in enumerate(msgs))]


def _connplug_query(s):
    pick = next((r for r in items(s, "rows") if isinstance(r, dict) and r.get("pick")), {})
    return str(s.get("search") or pick.get("name", "")).lower()


def _rcptfan_drops(s, L):
    R, fat = items(s, "receipts"), num(s, "fileAt", L * 0.5)
    share = max(0.1, (fat - 0.8) / max(L, 0.1))
    return [(min(item_at(r, L, i, len(R), 0.5, share), fat - 0.4),) * 2 for i, r in enumerate(R)]


def _rcptfan_rows(s, L):
    n, fat = len(items(s, "receipts")), num(s, "fileAt", L * 0.5)
    return (fat + 0.65, fat + 0.65 + 0.14 * (n - 1), n) if n else []


def _snapstack_count(s, L):
    P, mat = items(s, "photos"), num(s, "menuAt", 1.6)
    ats = [item_at(p, L, i, len(P), mat + 0.7, 0.3) + 0.3 for i, p in enumerate(P)]
    return (min(ats), max(ats), len(P)) if P else []


def _billq_count(s, L):
    B = items(s, "bills")
    ats = [item_at(b, L, i, len(B), 0.6, 0.55) + 0.25 for i, b in enumerate(B)]
    return (min(ats), max(ats), len(B)) if B else []


def _billprompt_lead(s, L):
    return min(L * 0.25, max(0.9, num(s, "explainAt", 0.6) + 0.8))


def _bookprompt_ring(s, L):
    P = items(s, "prompt")
    last = max([item_at(x, L, i, len(P), 1.2, 0.5) for i, x in enumerate(P)], default=1.2)
    return (num(s, "micAt", 0.6), num(s, "sendAt", min(last + 0.8, L - 0.6)) - 0.4, 1.0)


def _qaloop_mic(s, L):
    PR, out = items(s, "pairs"), []
    for i, p in enumerate(PR):
        p = p if isinstance(p, dict) else {}
        q = num(p, "at", 0.5 + i * (L * 0.8 - 0.5) / len(PR))
        a = num(p, "answerAt", q + min(2.2, (L * 0.8 - 0.5) / len(PR) * 0.55))
        if a - 0.2 > q + 0.8:
            out.append((q + 0.8, a - 0.2, 0.5))
    return out


def _cellgrid_formula(s):
    T = items(s, "totals")
    return str(T[0].get("formula", "")) if T and isinstance(T[0], dict) else ""


def _shnscroll_flicks(L):
    out, a, dur = [], 0.9, 1.6
    while a < L - 0.4:
        out.append((a, a))
        a += min(dur, L - 0.4 - a)
        dur = max(0.6, dur * 0.8)
    return out


def _sinkstack_drops(s, L):
    N = int(num(s, "bottles", 0))
    each = max(1.2, L * 0.5) / max(1, N)
    return [(0.6 + i * each,) * 2 for i in range(N)]


def _tummyclock_sweep(s, L):
    out = []
    for i, a in enumerate(_item_ats(s, L, "steps", 0.6, 0.7)):
        at, per = a + 0.3, 1.6 - i * 0.4
        if per > 0:
            out.append((at, at + max(1, int((L - at - 0.2) // per)) * per))
    return [(min(a for a, _ in out), max(b for _, b in out))] if out else []


def _sweatpore_pool(s, L):
    ats = [a for a, _ in _beats(s, L, "steps", 0.6, 0.6)]
    if not ats:
        return []
    pa = ats[1] if len(ats) > 1 else ats[0] + 0.6
    return (pa, pa + 0.6)


def _toothtime_drool(s, L):
    ats = [a for a, _ in _beats(s, L, "marks", 0.4, 0.7)]
    if not ats:
        return []
    end = ats[1] + 0.2 if len(ats) > 1 else L
    return _every(ats[0] + 0.2, end - 0.5, 0.9)


def _scoopcheck_bad(s, L):
    """badAt: the first rule with ok === false, else a second before the scene ends."""
    bad = [a for a, r in _beats(s, L, "rules", 0.4, 0.6) if r.get("ok") is False]
    return bad[0] if bad else L - 1


def _qw_segs(X, start, cap):
    """ep131 QW_SEGS: lines write in one after another from start, each min(cap, 0.045*len) then 0.1 s apart. -> (start, end, chars)."""
    if not X:
        return []
    durs = [min(cap, 0.045 * len(text_of(x))) for x in X]
    return (start, start + sum(durs) + 0.1 * (len(durs) - 1), sum(len(text_of(x)) for x in X))


def _qwcold_times(s):
    h = num(s, "holdAt", 1.2)
    return h, num(s, "relAt", h + 2.0)


def _qwkey_times(s, L):
    return num(s, "holdAt", 1.4), num(s, "relAt", L * 0.55)


def _qwspeak_times(s, L):
    """-> (holdAt, askAt, ask duration, keys-up time) as BUILD.qwspeak computes them."""
    h = num(s, "holdAt", L * 0.3)
    d = min(1.6, 0.045 * len(str(s.get("ask") or "")))
    return h, h + 0.3, d, h + 0.3 + d + 0.3


def _qwrules_first(s, L):
    a = (_item_ats(s, L, "rules", 0.6, 0.6) or [None])[0]
    return _loop(a + 0.3, min(L - 0.3, a + 3.0), 0.9) if a is not None else []


def _tabdoc_msgs(s, L):
    """ep130 tabdoc: each tab's message writes in for 0.7 s at its beat (itemAt 0.9, 0.6). -> (start, end, chars) each."""
    xs = items(s, "tabs")
    return [(a, a + 0.7, len(text_of(x))) for a, x in zip(_item_ats(s, L, "tabs", 0.9, 0.6), xs)]


def _tabfill_lines(s, L):
    """ep130 tabfill: from each tab's beat + 0.3 its lines write in one after another, min(1.2, 0.045*len) each, 0.1 apart
    (itemAt 0.6, 0.55). -> (start, end, chars) per line."""
    out = []
    for a, x in zip(_item_ats(s, L, "tabs", 0.6, 0.55), items(s, "tabs")):
        b = a + 0.3
        for ln in (x.get("lines") if isinstance(x, dict) and isinstance(x.get("lines"), list) else []):
            d = min(1.2, 0.045 * len(text_of(ln)))
            out.append((b, b + d, len(text_of(ln))))
            b += d + 0.1
    return out


def _docprompt_typed(s, L):
    """ep130 docprompt: the prompt lines write in one after another from promptAt (default 2.6), min(1.3, 0.045*len)
    each, 0.1 apart. -> (start, end, chars)."""
    X = items(s, "prompt")
    if not X:
        return []
    a = num(s, "promptAt", 2.6)
    durs = [min(1.3, 0.045 * len(text_of(x))) for x in X]
    return (a, a + sum(durs) + 0.1 * (len(durs) - 1), sum(len(text_of(x)) for x in X))


def _asc_dial(s, L):
    """antiscam: dialAt, else the second path card's beat (itemAt 0.3, 0.5) + 1.0."""
    ats = _item_ats(s, L, "paths", 0.3, 0.5)
    return num(s, "dialAt", (ats[1] if len(ats) > 1 else 0.3) + 1.0)


def _phx_alarm_at(s, L):
    """phxalarm (template): send = last line's typing end + 0.3 (or sendAt, never before the last line + 0.1), capped at
    L - 1.4; the alarm card at alarmAt or send + 0.5, capped at L - 0.9."""
    xs = items(s, "lines")
    last = max([0.5] + [a + min(1.4, 0.045 * len(text_of(x))) for a, x in zip(_item_ats(s, L, "lines", 0.5, 0.5), xs)])
    send = min(L - 1.4, max(last + 0.1, s["sendAt"]) if isinstance(s.get("sendAt"), (int, float)) else last + 0.3)
    return min(L - 0.9, s["alarmAt"] if isinstance(s.get("alarmAt"), (int, float)) else send + 0.5)


def _phx_msg_typing(s, L):
    """phxcards (template): msg.at (L * 0.45, capped at L - 1.6), then each draft line types for min(1.4, 0.045 * len) s."""
    g = s.get("msg") if isinstance(s.get("msg"), dict) else {}
    g_at = min(L - 1.6, g["at"] if isinstance(g.get("at"), (int, float)) else L * 0.45)
    at, out = g_at + 0.7, []
    for x in items(g, "lines"):
        n = len(text_of(x))
        out.append((at, at + min(1.4, 0.045 * n), n))
        at += min(1.4, 0.045 * n) + 0.05
    return out


SOUND_MOTIONS = {
    # hook: the command types in 1.2 s at typeAt; an output time counts down second by second to the scene end
    "hook": [M("typing", "command", lambda s, L: (num(s, "typeAt", 0), num(s, "typeAt", 0) + 1.2, len(s.get("command", "")))),
             M("timer", "output", lambda s, L: (num(s, "outputAt", 0), min(L, num(s, "outputAt", 0) + 90), 1.0)
               if any(c.isdigit() for c in s.get("output", "")) and ":" in s.get("output", "") else [])],
    # day: each lane's blocks grow (scaleX 0.5 s) one after another
    "day": [M("fill", "blocks", lambda s, L: [(ln["at"] + 0.15, ln["at"] + 0.15 + 0.15 * len(ln.get("blocks", [])) + 0.35)
                                              for ln in items(s, "lanes") if isinstance(ln.get("at"), (int, float))])],
    "app": [],
    # cta: the brand lockup sketches itself in (doodle look only; the kinetic look draws nothing)
    "cta": [M("draw", "logo", lambda s, L: (num(s, "smallAt", 0) + 0.3, num(s, "smallAt", 0) + 1.25))],
    "list": [],
    "quote": [],
    "compare": [],
    # stat: a number value counts up over 1.4 s in 24 steps; the underline bar fills after the label
    "stat": [M("countup", "value", lambda s, L: (num(s, "valueAt", 0), num(s, "valueAt", 0) + 1.4 * 24 / 25, 24)
               if isinstance(s.get("value"), (int, float)) else []),
             M("fill", "bar", lambda s, L: (num(s, "labelAt", 0) + 0.1, num(s, "labelAt", 0) + 0.6))],
    # code: lines type one after another, squeezed to end a second before the scene does
    "code": [M("typing", "lines", lambda s, L: typed(items(s, "lines"), num(s, "linesAt", 0), 0.035, 0.9, L - num(s, "linesAt", 0) - 1, 0.15, 0.1, 0.12))],
    "steps": [],
    # chart: every bar grows for 0.7 s at its beat
    "chart": [M("fill", "bars", lambda s, L: [(b["at"], b["at"] + 0.7) for b in items(s, "bars") if isinstance(b.get("at"), (int, float))])],
    # chat: the prompt types, squeezed to end before the reply (or 2 s before the scene ends)
    "chat": [M("typing", "prompt", lambda s, L: typed(items(s, "prompt"), num(s, "promptAt", 0), 0.04, 1.1,
                                                     (num(s, "replyAt", 0) - 0.7 if s.get("reply") else L - 2) - num(s, "promptAt", 0), 0.12))],
    "title": [],
    # counter: the number counts up, an optional clock runs, an optional meter drains
    "counter": [M("countup", "value", lambda s, L: (0.2, 0.2 + min(2.4, L * 0.5), 24)),
                M("clock", "clock", lambda s, L: (0.2, 0.2 + min(2.8, L * 0.58)) if s.get("clock") else []),
                M("drain", "meter", lambda s, L: (L * 0.17, L * 0.83) if s.get("meter") else [])],
    # storybook: the dino or the note doodle draws itself
    "storybook": [M("draw", "doodle", lambda s, L: (0.4, 2.0) if s.get("art") == "dino" else (0.4, 1.9) if s.get("art") == "note" else [])],
    # payoff: the number counts up; the moon's z's or the coffee's steam float up on a loop
    "payoff": [M("countup", "value", lambda s, L: (min(0.8, L * 0.2), min(0.8, L * 0.2) + min(1.2, L * 0.3), 24)),
               M("float", "z", lambda s, L: (0.5, L - 0.3, 1.1) if s.get("art") == "moon" else (0.6, L - 0.3, 1.2) if s.get("art") == "coffee" else [])],
    # outro: the logo sketches itself in
    "outro": [M("draw", "logo", lambda s, L: (min(1.4, L * 0.3), min(1.4, L * 0.3) + 1.1))],
    # lockscreen: notifications slide down 70 px (entrances) and buzz() shakes; nothing continuous (3141-3155)
    "lockscreen": [],
    # nightlog: a bottle falls from y -300 with bounce.out at each mark (3185-3187)
    "nightlog": [M("drop", "bottles", lambda s, L: _drops(items(s, "marks"), L, 0.8, 0.6))],
    # toolrun: the ask lines type one after another, min(1, 0.035n + 0.1) each, no squeeze, from askAt (3206-3211)
    "toolrun": [M("typing", "ask", lambda s, L: typed(items(s, "ask"), num(s, "askAt", 0.5), 0.035, 1.0, float("inf"), 0.1))],
    "stickies": [],
    # call: the REC timer counts up from 0.4 over max(1, L*0.55) (3259); the YOU tile's speaking ring pulses every 0.7 s until the note (3267)
    "call": [M("timer", "rec", lambda s, L: (0.4, 0.4 + max(1, L * 0.55), 1.0)),
             M("wave", "ring", lambda s, L: _loop(0.9, num(s, "noteAt", L * 0.62), 0.7))],
    # voicenote: the mic pulses every 0.8 s and the waveform dances from rec to stop; the timer counts over the same span (3284-3290)
    "voicenote": [M("wave", "mic", lambda s, L: (*_voicenote_rec(s, L), 0.8)),
                  M("timer", "timer", lambda s, L: (*_voicenote_rec(s, L), 1.0))],
    "fridge": [],
    # battery: each battery drains over 1.6 s at its own at (or 0.8 + 0.4i) (3328-3329)
    "battery": [M("drain", "bars", lambda s, L: [(a, a + 1.6) for a in (num(p, "at", 0.8 + i * 0.4) for i, p in enumerate(items(s, "people")))])],
    # photochat: the photo falls from y -200 at photoAt (3345); the prompt lines type from promptAt (3349-3356)
    "photochat": [M("drop", "photo", lambda s, L: (num(s, "photoAt", 0.5), num(s, "photoAt", 0.5))),
                  M("typing", "prompt", lambda s, L: typed(items(s, "prompt"), num(s, "promptAt", L * 0.55), 0.03, 0.9, float("inf"), 0.1))],
    "mealboard": [],
    # receipt: the paper prints down over max(1.2, L*0.55) from 0.2 (3386); the total counts up for 0.8 s in 20 steps (3389)
    "receipt": [M("fill", "paper", lambda s, L: (0.2, 0.2 + max(1.2, L * 0.55))),
                M("countup", "total", lambda s, L: (0.3 + max(1.1, L * 0.55) * 0.8, 0.3 + max(1.1, L * 0.55) * 0.8 + 0.8, 20))],
    # budgetbar: each segment fills (scaleX 0.5 s) at its at (3408-3409); the spend counts up from 0.6 over max(0.6, lastAt) (3404, 3412)
    "budgetbar": [M("fill", "segments", lambda s, L: [(a, a + 0.5) for a in _budgetbar_ats(s, L)]),
                  M("countup", "spend", lambda s, L: (0.6, 0.6 + max(0.6, max([0.6] + _budgetbar_ats(s, L))), 24))],
    "askcard": [],
    # shirtspot: the wet spot spreads (scale 0 -> 1, 0.9 s) at spotAt (3461-3462)
    "shirtspot": [M("fill", "spot", lambda s, L: (num(s, "spotAt", L * 0.4), num(s, "spotAt", L * 0.4) + 0.9))],
    # splitflow: on each calm side the wavy arrow redraws itself (drawIn 1.6 s every 2.2 s) (3502)
    "splitflow": [M("draw", "wave", _splitflow_draws)],
    # facegrid: the track fills over max(1.2, (L - trackAt)*0.7) from trackAt + 0.3 (3532-3534)
    "facegrid": [M("fill", "track", lambda s, L: (num(s, "trackAt", L * 0.55) + 0.3, num(s, "trackAt", L * 0.55) + 0.3 + max(1.2, (L - num(s, "trackAt", L * 0.55)) * 0.7))
                   if s.get("track") else [])],
    "flagstack": [],
    "refcard": [],
    # pediacard: the stethoscope draws itself (s1 0.9 s, s2 0.7 s 0.6 s later) (3584-3586)
    "pediacard": [M("draw", "stethoscope", lambda s, L: (min(1, L * 0.2), min(1, L * 0.2) + 1.3))],
    # povcard: the minute hand turns (ease none) from timeAt to the end (3607, 3611); the zz floats up every 1.6 s (3612)
    "povcard": [M("clock", "clock", lambda s, L: (num(s, "timeAt", min(1.4, L * 0.25)), num(s, "timeAt", min(1.4, L * 0.25)) + max(1, L - num(s, "timeAt", min(1.4, L * 0.25))))),
                M("float", "zz", lambda s, L: _loop(num(s, "timeAt", min(1.4, L * 0.25)) + 0.8, L - 0.5, 1.6))],
    # bagspread: item cards fall from y -260 with bounce.out, spread before the snap (3629-3636)
    "bagspread": [M("drop", "items", _bagspread_drops)],
    # snapask: the prompt lines type, squeezed (floor 0.5) to end before Send (3668-3677)
    "snapask": [M("typing", "prompt", lambda s, L: _typed_at(items(s, "prompt"), num(s, "promptAt", 0), 0.04, 1.1, 0.15,
                                                             num(s, "sendAt", L - 0.9) - num(s, "promptAt", 0) - 0.3, 0.5))],
    "packcheck": [],
    "nightmorning": [],
    # seesaw: every block falls from y -300 with bounce.out, 0.18 s apart from 0.7 (3756, 3761)
    "seesaw": [M("drop", "blocks", _seesaw_drops)],
    # taskpile: task tags fall from y -340 with bounce.out (3783-3784)
    "taskpile": [M("drop", "tasks", _taskpile_drops)],
    # voicecup: mug steam floats up every 1.6 s (3802); after the tap the orb pulses every 1.2 s and the bars dance (3806-3810)
    "voicecup": [M("float", "steam", lambda s, L: _loop(0.6, L - 0.6, 1.6)),
                 M("wave", "orb", lambda s, L: _loop(num(s, "waveAt", 0.8) + 0.3, L - 0.4, 1.2))],
    "dutyboard": [],
    "sendshot": [],
    # memjar: memory slips fall from y -520 with bounce.out (3889-3890)
    "memjar": [M("drop", "slips", lambda s, L: _drops(items(s, "slips"), L, 0.9, 0.45))],
    "monthcal": [],
    # nightmic: z's float up every 2.2 s (3939); the mic ring pulses every 1.1 s and the bars dance from tap to send (3943-3946)
    "nightmic": [M("float", "z", lambda s, L: _loop(0.5, L - 0.6, 2.2)),
                 M("wave", "mic", lambda s, L: _loop(_dictation(s, L)[0] + 0.3, _dictation(s, L)[1] - 0.3, 1.1))],
    # letterfold: the pen writes each line (clip-path, ease none); lines that run together merge (3976-3983)
    "letterfold": [M("draw", "pen", _letterfold_pen)],
    # onehand: the gibberish types in 4 bursts (steps, span/4*0.6 each) (4023-4031)
    "onehand": [M("typing", "gibberish", _onehand_bursts)],
    # armmic: the mic ring pulses every 1.1 s and the bars dance from tap to send (4074-4081)
    "armmic": [M("wave", "mic", lambda s, L: _loop(_dictation(s, L)[0] + 0.3, _dictation(s, L)[1] - 0.3, 1.1))],
    "standup3": [],
    # callread: the voice bars dance and the mouth talks from readAt to readEnd (4145-4155)
    "callread": [M("wave", "voice", _callread_read)],
    # pagestuck: the flip calendar counts days from 1.1 over min(2.6, L*0.4) in min(24, days) steps (4186); z's float every 1.8 s (4191)
    "pagestuck": [M("countup", "days", lambda s, L: (1.1, 1.1 + min(2.6, L * 0.4), min(24, num(s, "days", 0))) if num(s, "days", 0) >= 1 else []),
                  M("float", "z", lambda s, L: _loop(1.5, L - 0.6, 1.8))],
    # cribside: z's float every 2 s (4238); the prompt lines type, squeezed (floor 0.6) to end before Send (4243-4257)
    "cribside": [M("float", "z", lambda s, L: _loop(0.8, L - 0.6, 2.0)),
                 M("typing", "prompt", _cribside_typing)],
    # explain3: three highlighter swipes cross the page back to back, 0.25 s each from 0.5 (4281)
    "explain3": [M("draw", "highlights", lambda s, L: (0.5, 1.25))],
    # quizcard: each round's answer types into its bubble (steps(len), min(1.4, max(0.4, 0.05*len))) (4308-4317)
    "quizcard": [M("typing", "answers", _quizcard_typing)],
    # aislewin: the trail draws behind the cart (ease none) from 1.3 to the last leg (4359-4362)
    "aislewin": [M("draw", "trail", lambda s, L: (1.3, max(3.3, num(s, "chipAt", L * 0.78) - 0.2)))],
    # listscraps: scraps fall from y -240 with bounce.out (4392-4393); the coral scribble draws for 1.3 s at backAt (4397)
    "listscraps": [M("drop", "scraps", lambda s, L: [(a, a) for a in (num(p, "at", 0.2 + i * max(0.6, L * 0.5) / len(items(s, "scraps")))
                                                                     for i, p in enumerate(items(s, "scraps")))]),
                   M("draw", "scribble", lambda s, L: (num(s, "backAt", L * 0.6), num(s, "backAt", L * 0.6) + 1.3))],
    # doormic: the wall clock's hands turn (ease none) over max(1, L - 0.3) (4427-4428); the rec timer counts from tap + 0.2 (4439-4440)
    "doormic": [M("clock", "clock", lambda s, L: (0.1, 0.1 + max(1, L - 0.3))),
                M("timer", "timer", lambda s, L: (_dictation(s, L)[0] + 0.2, _dictation(s, L)[0] + 0.2 + max(0.5, _dictation(s, L)[1] - _dictation(s, L)[0] - 0.5), 1.0))],
    # aislesort: item tags fly down from the heap into their rows, 0.14 s apart per group (4466-4471)
    "aislesort": [M("drop", "items", _aislesort_drops)],
    # checkcry: the crying sound waves pulse every 0.9 s from cryAt (4501, 4504)
    "checkcry": [M("wave", "cry", lambda s, L: _loop(num(s, "cryAt", L * 0.5), L - 0.3, 0.9))],
    # duskroom: the minute hand turns over the whole scene (4537); the crib's crying waves pulse every 0.9 s from 1.0 (4548)
    "duskroom": [M("clock", "clock", lambda s, L: (0, L)),
                 M("wave", "cry", lambda s, L: _loop(1.0, L - 0.3, 0.9))],
    # ruleof3: tiles fall from y -160 with bounce.out (4567); a numeric big value counts up for 0.6 s in 6 steps (4569)
    "ruleof3": [M("drop", "tiles", lambda s, L: [(a, a) for _, a in _ruleof3_tiles(s, L)]),
                M("countup", "big", lambda s, L: [(a + 0.1, a + 0.7, 6) for x, a in _ruleof3_tiles(s, L) if str(x.get("big", ""))[:1].isdigit()])],
    "cuebaby": [],
    # monthpath: the road draws itself from fromAt + 0.3 to toAt (min 0.8 s) (4619-4620)
    "monthpath": [M("draw", "road", lambda s, L: (num(s, "fromAt", 0.3) + 0.3, num(s, "fromAt", 0.3) + 0.3 + max(0.8, num(s, "toAt", L * 0.5) - num(s, "fromAt", 0.3) - 0.3)))],
    # soothekit: a "noise" card's fan sends sound waves every 0.9 s (4651-4652)
    "soothekit": [M("wave", "fan", _soothekit_fans)],
    "breakcard": [],
    # alertladder: an "er" tier's siren flashes every 0.6 s from its entrance + 0.3 (4697-4704)
    "alertladder": [M("ring", "siren", _alertladder_sirens)],
    # shelfrefs: each source book drops onto the shelf (y -420, bounce.out) at its beat (4724-4725)
    "shelfrefs": [M("drop", "books", lambda s, L: [(a, a) for a in _item_ats(s, L, "books", 0.8, 0.6)])],
    # heartnote: the heart outline draws itself in 0.8 s (4740)
    "heartnote": [M("draw", "heart", lambda s, L: (0.4, 1.2))],
    "swirlhook": [],
    # feedscroll: the feed flicks up one card per step (4800-4801)
    "feedscroll": [M("scroll", "feed", _feedscroll_flicks)],
    # agegate: each gate's phone gets crossed out, two strokes drawn in a row (4834-4836)
    "agegate": [M("draw", "cross", lambda s, L: [(a + 0.45, a + 0.95) for a in _item_ats(s, L, "gates", 0.6, 0.6)])],
    "swapcards": [],
    # lolacall: the phone rings (pulse + buzz every 0.5 s) until the call opens; hearts float up after okAt (4904-4911)
    "lolacall": [M("ring", "phone", lambda s, L: (0.4, min(1.2, num(s, "okAt", L * 0.55) - 0.6), 0.5)),
                 M("float", "hearts", lambda s, L: (num(s, "okAt", L * 0.55) + 0.2, L - 0.6, 1.3))],
    # pinboard: each index card drops from y -200 onto the board at its beat (4928-4929)
    "pinboard": [M("drop", "cards", lambda s, L: [(a, a) for a in _item_ats(s, L, "pins", 0.8, 0.6)])],
    # stethnote: the stethoscope tubes draw themselves (4947)
    "stethnote": [M("draw", "tubes", lambda s, L: (0.1, 0.95))],
    "hichook": [],
    # threadhead: the red thread draws itself across the forehead in 0.8 s (4997)
    "threadhead": [M("draw", "thread", lambda s, L: (0.5, 1.3))],
    # normalnote: the optional stopwatch chip's hand sweeps to the scene end (5026-5028)
    "normalnote": [M("timer", "stopwatch", _normalnote_timer)],
    # feedpause: a "burp" action card's bubbles rise on a 1.2 s loop (5057, 5062)
    "feedpause": [M("float", "bubbles", lambda s, L: [(a + 0.6, L - 0.4, 1.2) for a, ac in _beats(s, L, "actions", 0.6, 0.6) if ac.get("icon") == "burp"])],
    "sourcescan": [],
    # flagsplit: the ER lane's siren rays flash every 0.7 s (5108-5111)
    "flagsplit": [M("ring", "siren", _flagsplit_siren)],
    # refclip: each reference line writes in left to right (clip-path wipe, 0.4 s) at its beat (5127-5128)
    "refclip": [M("draw", "lines", lambda s, L: [(a, a + 0.4) for a in _item_ats(s, L, "refs", 0.6, 0.55)])],
    # armscard: the z's float up off the sleeping baby on a 1.4 s loop (5145)
    "armscard": [M("float", "z", lambda s, L: (0.6, L - 0.4, 1.4))],
    "pathook": [],
    # airbelly: air bubbles rise in the tummy on a 1.2 s loop (5237)
    "airbelly": [M("float", "bubbles", lambda s, L: (0.5, L - 0.3, 1.2))],
    "burphold": [],
    # burpclock: the bottle fills; the optional timer chip's hand sweeps to the scene end (5286, 5293-5294)
    "burpclock": [M("fill", "bottle", lambda s, L: (0.4, 0.4 + max(1, L * 0.5))),
                  M("timer", "timer", lambda s, L: (num(s, "timerAt", L * 0.7) + 0.3, num(s, "timerAt", L * 0.7) + 0.3 + max(0.8, L - num(s, "timerAt", L * 0.7) - 0.3), 1.0)
                    if s.get("timer") else [])],
    # bikelegs: the bike wheels sketch in; relief bubbles float up from reliefAt (5301, 5337-5338)
    "bikelegs": [M("draw", "wheels", lambda s, L: (num(s, "pedalAt", min(2.4, L * 0.3)) + 0.4, num(s, "pedalAt", min(2.4, L * 0.3)) + 1.1)),
                 M("float", "bubbles", lambda s, L: (num(s, "reliefAt", L * 0.68) - 0.2, L - 0.3, 1.2))],
    # pediaalarm: the bell swings (rings) every 0.5 s from 0.4 s to the end (5350)
    "pediaalarm": [M("ring", "bell", lambda s, L: (0.4, L - 0.3, 0.5))],
    "tickrefs": [],
    "wavebye": [],
    "startlepov": [],
    # nightsearch: the search query types char by char, min(0.07, 1.6/len) s each (5492-5493)
    "nightsearch": [M("typing", "query", lambda s, L: (num(s, "queryAt", 0.8), num(s, "queryAt", 0.8) + len(s["query"]) * min(0.07, 1.6 / len(s["query"])), len(s["query"]))
                      if s.get("query") else [])],
    "moroname": [],
    # triggertiles: a "sound" tile's sound waves pulse on a 1 s loop (5540, 5545)
    "triggertiles": [M("wave", "sound", lambda s, L: [(a + 0.3, L - 0.4, 1.0) for a, it in _beats(s, L, "tiles", 0.8, 0.7) if it.get("icon") == "sound"])],
    # fadecurve: the curve reveals left to right (ease none); month pins drop (bounce.out) at their beats (5566, 5569-5570)
    "fadecurve": [M("draw", "curve", lambda s, L: (0.3, 0.3 + max(1.5, L * 0.6))),
                  M("drop", "pins", lambda s, L: [(a, a) for a in _item_ats(s, L, "pins", 0.6, 0.6)])],
    # swaddlecheck: once she sleeps, z's float up on a 1.6 s loop (5581, 5598)
    "swaddlecheck": [M("float", "z", lambda s, L: (num(s, "wrapAt", 0.8) + 1.5, L - 0.4, 1.6))],
    "stoplight": [],
    "stamprefs": [],
    # nightlight: z's float up over the sleeping baby on a 1.6 s loop (5678)
    "nightlight": [M("float", "z", lambda s, L: (1.0, L - 0.4, 1.6))],
    "shiftq": [],
    "bothup": [],
    # couchmic: the wall clock's hands turn (ease none); the REC timer counts up from the mic tap to Send (5822-5833)
    "couchmic": [M("clock", "clock", lambda s, L: (0.1, 0.1 + max(1, L - 0.3))),
                 M("timer", "rec", lambda s, L: (_dictation(s, L)[0] + 0.2, _dictation(s, L)[0] + 0.2 + max(0.5, _dictation(s, L)[1] - _dictation(s, L)[0] - 0.5), 1.0))],
    # shiftbar: each shift's block grows along its lane; a handoff pin drops (bounce.out) at each change of hands (5866-5875)
    "shiftbar": [M("fill", "blocks", lambda s, L: [(a, a + 0.15 + d) for a, d, _ in _shiftbar_shifts(s, L)]),
                 M("drop", "pins", lambda s, L: [(p, p) for _, _, p in _shiftbar_shifts(s, L) if p is not None])],
    # phonepeek: the waiting-room wall clock's minute hand turns (ease none) (5916)
    "phonepeek": [M("clock", "clock", lambda s, L: (0.1, 0.1 + max(1, L - 0.2)))],
    # qrbeam: the command types into the terminal (width tween, steps(len)) (5962-5963)
    "qrbeam": [M("typing", "command", lambda s, L: (num(s, "typeAt", 0.5), num(s, "typeAt", 0.5) + min(2.2, max(1, len(s["command"]) * 0.07)), len(s["command"]))
                 if s.get("command") else [])],
    "approvetap": [],
    "laptopawake": [],
    # packmyth: the small pack drops (y -260) at 0.5 s, the big one (y -320) at 0.85 s, both bounce.out (6101-6102)
    "packmyth": [M("drop", "packs", lambda s, L: [(0.5, 0.5), (0.85, 0.85)])],
    # cartnight: the sale countdown ticks down one second at a time (6145-6146)
    "cartnight": [M("timer", "countdown", lambda s, L: (0.4, min(L, 0.4 + max(2, int(L))), 1.0))],
    "shotpick": [],
    # unitrank: each row's bar grows for 0.7 s; a row's tag flag drops in (bounce.out) (6248-6252)
    "unitrank": [M("fill", "bars", lambda s, L: [(a + 0.2, a + 0.9) for a in _item_ats(s, L, "rows", 0.6, 0.45)]),
                 M("drop", "flags", lambda s, L: [(a + 0.9, a + 0.9) for a, r in _beats(s, L, "rows", 0.6, 0.45) if r.get("tag")])],
    # nightfeed: the wall clock's second hand ticks every second; from chipAt the window cloud's ring pulses on a 1.1 s loop (6299, 6307)
    "nightfeed": [M("clock", "clock", lambda s, L: (0, L)),
                  M("wave", "ring", lambda s, L: (num(s, "chipAt", L * 0.6) + 0.3, L - 0.3, 1.1))],
    "watchloop": [],
    # firstping: the phone buzzes as the banner drops at pingAt (6369)
    "firstping": [M("ring", "phone", lambda s, L: (num(s, "pingAt", 0.9), num(s, "pingAt", 0.9) + 0.3))],
    # okfirst: the usage meter's first six notches fill one by one, 0.45 s apart (6427-6429)
    "okfirst": [M("fill", "meter", lambda s, L: (num(s, "meterAt", L * 0.8) + 0.4, num(s, "meterAt", L * 0.8) + 2.8) if s.get("meter") else [])],
    "lidshut": [],
    "repopick": [],
    "strollerwalk": [],
    "branchcard": [],
    "fridgenote": [],
    # lolabuzz: the phone buzzes with each "calling" message; the missed-call badge counts up 0.8 s after missedAt + 0.2 (6629-6663)
    "lolabuzz": [M("ring", "phone", _lolabuzz_buzz),
                 M("countup", "missed", lambda s, L: (num(s, "missedAt", L * 0.75) + 0.2, num(s, "missedAt", L * 0.75) + 1.0,
                                                      max(1, num(s, "missed", len(items(s, "msgs"))))))],
    # walkmic: spot pins drop in (bounce.out); the mic ring pulses every 1.1 s until send; the REC timer runs (6668-6704)
    "walkmic": [M("drop", "pins", lambda s, L: _drops(items(s, "spots"), L, L * 0.4, 0.5, 0.05)),
                M("wave", "mic", lambda s, L: (_dictation(s, L)[0] + 0.3, _dictation(s, L)[1] - 0.5, 1.1)),
                M("timer", "rec", lambda s, L: (_dictation(s, L)[0] + 0.2, _dictation(s, L)[0] + 0.2 + max(0.5, _dictation(s, L)[1] - _dictation(s, L)[0] - 0.5), 1.0))],
    "sitsheet": [],
    # whovoice: the waveform bars bounce under a sweeping playhead and the play timer runs (6733-6759)
    "whovoice": [M("wave", "wave", lambda s, L: (0.7, L - 0.3, 1.0)),
                 M("timer", "time", lambda s, L: (0.7, L - 0.3, 1.0))],
    # napdesk: the baby's z's float up every 1.8 s (6789)
    "napdesk": [M("float", "z", lambda s, L: (0.6, L - 0.6, 1.8))],
    # connplug: the search types one character every 0.07 s from 0.5 s (6814-6815)
    "connplug": [M("typing", "search", lambda s, L: (0.5, 0.5 + 0.07 * len(_connplug_query(s)), len(_connplug_query(s))) if _connplug_query(s) else [])],
    # scriptvoice: the tool card's waveform bars grow then dance every 1.2 s until the end (6868-6870)
    "scriptvoice": [M("wave", "bars", lambda s, L: (num(s, "toolAt", L * 0.65) + 0.2, L - 0.5, 1.2))],
    # hopcut: old-way step chips drop in (bounce.out); the red marker strike draws itself in 0.4 s at cutAt (6888-6893)
    "hopcut": [M("drop", "steps", lambda s, L: _drops(items(s, "old"), L, 0.4, 0.28)),
               M("draw", "cut", lambda s, L: (num(s, "cutAt", L * 0.3), num(s, "cutAt", L * 0.3) + 0.4))],
    # mcardq: the pencil scribbles over the blank card until just before cardAt (6917-6919)
    "mcardq": [M("draw", "pen", lambda s, L: (0.8, num(s, "cardAt", L * 0.6) - 0.5))],
    "linkonce": [],
    # brewsend: the mug's steam wisps redraw on a 1.6 s loop (6975)
    "brewsend": [M("float", "steam", lambda s, L: (0.6, L - 0.6, 1.6))],
    # optpick: the option cards drop in from above (bounce.out) (7008)
    "optpick": [M("drop", "cards", lambda s, L: _drops(items(s, "options"), L, 0.3, 0.25))],
    "exportduo": [],
    # printpage: the page prints out of the printer (clip reveal, 1.6 s from 0.5 s) (7053)
    "printpage": [M("fill", "page", lambda s, L: (0.5, 2.1))],
    "capswitch": [],
    # bookprompt: the crib's z's float every 1.8 s; the mic rings pulse from micAt until send (7109, 7121-7122)
    "bookprompt": [M("float", "z", lambda s, L: (0.8, L - 0.6, 1.8)),
                   M("wave", "mic", _bookprompt_ring)],
    # qaloop: the mic pulses every 0.5 s between each question and its answer (7142-7148)
    "qaloop": [M("wave", "mic", _qaloop_mic)],
    # pdfdrop: the PDF card drops in (bounce.out at 0.1 s); each section's bars fill in (7166, 7173-7176)
    "pdfdrop": [M("drop", "file", lambda s, L: (0.1, 0.1)),
                M("fill", "bars", lambda s, L: [(a + 0.1, a + 0.55) for a in _item_ats(s, L, "sections", num(s, "downloadAt", L * 0.2) + 0.8, 0.3)])],
    # rcptfan: receipts drop into a fan (bounce.out); the file's row counter ticks up as they fly in (7202-7210)
    "rcptfan": [M("drop", "receipts", _rcptfan_drops),
                M("countup", "rows", _rcptfan_rows)],
    # snapstack: the photo counter ticks up as each thumbnail lands (7238-7242)
    "snapstack": [M("countup", "count", _snapstack_count)],
    # sheetask: the prompt lines type in (clip wipe, 0.025 s/char capped at 0.9 s) (7256-7259)
    "sheetask": [M("typing", "prompt", lambda s, L: _lines_typed(items(s, "prompt"), L, 0.6, 0.4, lambda x: min(0.9, 0.025 * len(x))))],
    # cellgrid: the file card drops in (bounce.out at 0.1 s); the first total's formula types into the formula bar (7293, 7315)
    "cellgrid": [M("drop", "file", lambda s, L: (0.1, 0.1)),
                 M("typing", "formula", lambda s, L: (num(s, "tapAt", L * 0.7) + 0.3, num(s, "tapAt", L * 0.7) + 0.9, len(_cellgrid_formula(s)))
                   if _cellgrid_formula(s) else [])],
    # weekloop: the updated file card drops in at fileAt (bounce.out) (7350)
    "weekloop": [M("drop", "file", lambda s, L: (num(s, "fileAt", L * 0.8), num(s, "fileAt", L * 0.8)))],
    # billq: bill envelopes drop into the grid (bounce.out) while the counter ticks up with each (7366-7372)
    "billq": [M("drop", "bills", lambda s, L: _drops(items(s, "bills"), L, 0.6, 0.55)),
              M("countup", "count", _billq_count)],
    # billprompt: the prompt lines type in (clip wipe, 0.025 s/char capped at 0.9 s) after the widget explain (7393-7398)
    "billprompt": [M("typing", "prompt", lambda s, L: _lines_typed(items(s, "prompt"), L, _billprompt_lead(s, L), 0.45, lambda x: min(0.9, 0.025 * len(x))))],
    "boardbuild": [],
    "pinhome": [],
    # wgtcatch: the bell rings once at 0.5 s, then the slash draws across it at 1.1 s (7495-7496)
    "wgtcatch": [M("ring", "bell", lambda s, L: (0.5, 1.1, 1.0)),
                 M("draw", "slash", lambda s, L: (1.1, 1.5))],
    "twominds": [],
    # twosetup: the dashed link draws between the two cards just before badgeAt (7558)
    "twosetup": [M("draw", "link", lambda s, L: (num(s, "badgeAt", L * 0.7) - 0.6, num(s, "badgeAt", L * 0.7)))],
    "nightsend": [],
    # assignlist: task rows drop in (bounce.out) (7616-7617)
    "assignlist": [M("drop", "rows", lambda s, L: _drops(items(s, "rows"), L, 0.5, 0.45))],
    "nightcheck": [],
    # vibelist: track rows drop in (bounce.out); the top row's equalizer bars dance every 0.7 s (7665-7669)
    "vibelist": [M("drop", "rows", lambda s, L: _drops(items(s, "rows"), L, 0.5, 0.3)),
                 M("wave", "eq", lambda s, L: (0.9, L - 0.4, 0.7) if items(s, "rows") else [])],
    # shnscroll: the playlist feed flicks up again and again, each flick shorter (7692-7694)
    "shnscroll": [M("scroll", "feed", lambda s, L: _shnscroll_flicks(L))],
    # cablelink: the cable draws between the two nodes in 0.6 s at linkAt (7718)
    "cablelink": [M("draw", "cable", lambda s, L: (num(s, "linkAt", L * 0.55), num(s, "linkAt", L * 0.55) + 0.6))],
    "vibeprompt": [],
    "finetags": [],
    # hotdraft: the snappy draft lines type into the field (clip wipe, 0.7 s each) (7798-7800)
    "hotdraft": [M("typing", "draft", lambda s, L: _lines_typed(items(s, "draft"), L, 0.8, 0.45, lambda x: 0.7))],
    # sinkstack: bottles drop into the sink while the counter climbs; the wall clock ticks; the tired meters drain (7828-7842)
    "sinkstack": [M("drop", "bottles", _sinkstack_drops),
                  M("countup", "count", lambda s, L: (0.6, 0.6 + max(1.2, L * 0.5), int(num(s, "bottles", 0))) if num(s, "bottles", 0) else []),
                  M("clock", "clock", lambda s, L: (0.5, L - 0.3)),
                  M("drain", "meters", lambda s, L: (num(s, "meterAt", L * 0.55), num(s, "meterAt", L * 0.55) + 0.2 * (len(items(s, "meters")) - 1) + 1.2)
                    if items(s, "meters") else [])],
    # pastecalm: the ask lines type in (clip wipe, 0.6 s each) before the paste (7861-7863)
    "pastecalm": [M("typing", "ask", lambda s, L: _lines_typed(items(s, "ask"), L, 1, max(0.2, (num(s, "pasteAt", L * 0.55) - 0.4) / max(0.5, L)), lambda x: 0.6))],
    "tonedial": [],
    # deskpile: folders drop onto the stack (bounce.out); the calendar badge counts from days to daysTo (7917-7924)
    "deskpile": [M("drop", "folders", lambda s, L: _drops(items(s, "folders"), L, 0.7, 0.6)),
                 M("countup", "days", lambda s, L: (0.9, 0.9 + max(1, L * 0.55), max(1, abs(num(s, "days", 30) - num(s, "daysTo", num(s, "days", 30)))))
                   if num(s, "days", 30) != num(s, "daysTo", num(s, "days", 30)) else [])],
    # searchtabs: the query types into the search bar (clip wipe, 0.9 s from 0.4 s) (7941-7942)
    "searchtabs": [M("typing", "query", lambda s, L: (0.4, 1.3, len(s.get("query") or "official sites")))],
    # micplan: the mic rings pulse and the waveform dances until send; the dictated lines write in (clip wipe, 0.55 s each) (7971-7975)
    "micplan": [M("wave", "mic", lambda s, L: (0.8, num(s, "sendAt", L * 0.8) - 0.2, 1.0)),
                M("typing", "lines", lambda s, L: _lines_typed(items(s, "lines"), L, 0.9, max(0.3, (num(s, "sendAt", L * 0.8) - 0.6) / max(0.5, L)), lambda x: 0.55))],
    "datetrail": [],
    "qflip": [],
    # minutedial: the stopwatch hand sweeps once per 1.5 s; the progress arc fills over the scene (8068-8070)
    "minutedial": [M("timer", "hand", lambda s, L: (0.4, 0.4 + 1.5 * max(1, int((L - 0.6) // 1.5)), 1.0)),
                   M("fill", "arc", lambda s, L: (0.4, 0.4 + max(1, L - 0.8)))],
    "matcry": [],
    "musclemap": [],
    # tummyclock: each bar grows (0.6 s) at its beat; each column's clock hand sweeps until the end (8137-8146)
    "tummyclock": [M("fill", "bars", lambda s, L: [(a, a + 0.6) for a in _item_ats(s, L, "steps", 0.6, 0.7)]),
                   M("clock", "hands", _tummyclock_sweep)],
    # trickgrid: a rattle card's sound lines flash every 0.8 s while it shakes (8174)
    "trickgrid": [M("wave", "rattle", lambda s, L: [(a + 0.4, L - 0.3, 0.8) for a, cd in _beats(s, L, "cards", 0.8, 0.75) if cd.get("icon") == "toy"])],
    # awakerule: in the crib the z floats up every 1.2 s from moveAt + 1 (8202)
    "awakerule": [M("float", "z", lambda s, L: (num(s, "moveAt", L * 0.5) + 1, L - 0.4, 1.2))],
    "headcheck": [],
    "matrefs": [],
    "chesthug": [],
    # powdermyth: the coral X draws over the bottle in 0.35 s at stampAt (8326)
    "powdermyth": [M("draw", "x", lambda s, L: (num(s, "stampAt", L * 0.7), num(s, "stampAt", L * 0.7) + 0.35))],
    # balotbaby: heat waves rise every 1.3 s (8357); three sweat drops fall on 1.1 s loops staggered 0.35 s (8358)
    "balotbaby": [M("float", "heat", lambda s, L: (0.4, L - 0.5, 1.3)),
                  M("drop", "sweat", lambda s, L: sorted(w for k in range(3) for w in _every(0.7 + k * 0.35, L - 0.5, 1.1)))],
    # sweatpore: sweat drops climb the duct on a 1.05 s loop (8383); the pool grows for 0.6 s at the second step (8385)
    "sweatpore": [M("float", "duct", lambda s, L: (0.4, L - 0.6, 1.05)),
                  M("fill", "pool", _sweatpore_pool)],
    "rashmap": [],
    # coolkit: a fan row's breeze lines blow every 1 s (8452-8453); a cloth row drips every 0.9 s (8456)
    "coolkit": [M("wave", "fan", lambda s, L: [(a + 0.4, L - 0.4, 1.0) for a, r in _beats(s, L, "rows", 0.8, 0.7) if r.get("icon") == "fan"]),
                M("drop", "cloth", lambda s, L: [w for a, r in _beats(s, L, "rows", 0.8, 0.7) if r.get("icon") == "cloth" for w in _every(a + 0.3, L - 0.4, 0.9)])],
    # skipshelf: each item falls onto the shelf (bounce.out) at its beat (8483); a coral X draws over it at +0.6 (8484)
    "skipshelf": [M("drop", "items", lambda s, L: [(a, a) for a, _ in _beats(s, L, "items", 0.5, 0.6)]),
                  M("draw", "x", lambda s, L: [(a + 0.6, a + 0.95) for a, _ in _beats(s, L, "items", 0.5, 0.6)])],
    "rashtiers": [],
    # sampayrefs: each source card drops from y -200 onto the line 0.2 s before its beat (8536)
    "sampayrefs": [M("drop", "refs", lambda s, L: [(a - 0.2, a - 0.2) for a, _ in _beats(s, L, "refs", 0.6, 0.6)])],
    # breezecard: the fan's breeze lines blow every 1.2 s (8562); the z floats up every 1.2 s (8564)
    "breezecard": [M("wave", "fan", lambda s, L: (0.9, L - 0.4, 1.2)),
                   M("float", "z", lambda s, L: (1.0, L - 0.4, 1.2))],
    "diaperpeek": [],
    "changemat": [],
    "daystrip": [],
    # milkpair: the breastfed card's milk drop drips every 1 s (8708)
    "milkpair": [M("drop", "drip", lambda s, L: [w for a, sd in _beats(s, L, "sides", 0.4, 0.6) if sd.get("icon") == "breast" for w in _every(a + 0.5, L - 0.3, 1.0)])],
    "swatchfan": [],
    # alarmswatch: the bar's bell rings every 1.2 s (8746)
    "alarmswatch": [M("ring", "bell", lambda s, L: (0.8, L - 0.3, 1.2))],
    "wipesrefs": [],
    "cleancard": [],
    # stumphook: the two X strokes draw at xAt and xAt + 0.18, 0.3 s each (8866)
    "stumphook": [M("draw", "x", lambda s, L: (num(s, "xAt", min(2, L * 0.4)), num(s, "xAt", min(2, L * 0.4)) + 0.48))],
    # cordworry: the dad's sweat drop falls every 1.6 s (8897)
    "cordworry": [M("drop", "sweat", lambda s, L: _every(1.0, L - 0.4, 1.6))],
    "airfold": [],
    # spongebath: cards drop in from y -90 (8952); basin and swab drips (8955, 8957); the hand card's X draws at +0.9 (8960)
    "spongebath": [M("drop", "cards", lambda s, L: [(a, a) for a, _ in _beats(s, L, "tips", 0.4, 0.7)]),
                   M("drop", "drips", lambda s, L: sorted([w for a, tp in _beats(s, L, "tips", 0.4, 0.7) if tp.get("icon") == "basin" for k in range(2) for w in _every(a + 0.6 + k * 0.2, L - 0.3, 1.0)]
                                                          + [w for a, tp in _beats(s, L, "tips", 0.4, 0.7) if tp.get("icon") == "swab" for w in _every(a + 0.6, L - 0.3, 1.1)])),
                   M("draw", "x", lambda s, L: [(a + 0.9, a + 1.3) for a, tp in _beats(s, L, "tips", 0.4, 0.7) if tp.get("icon") == "hand"])],
    # stumpdays: the week ruler draws itself in 0.6 s (8980); the stump drops off 0.3 s after the last mark (8992)
    "stumpdays": [M("draw", "ruler", lambda s, L: (0.2, 0.8)),
                  M("drop", "stump", lambda s, L: [(a + 0.3, a + 0.3) for a, _ in _beats(s, L, "marks", 0.4, 0.6)[-1:]])],
    # navelalarm: the siren flashes every 0.8 s (9023); a cry row's tears fall every 0.8 s (9030)
    "navelalarm": [M("ring", "siren", lambda s, L: (0.8, L - 0.3, 0.8)),
                   M("drop", "tears", lambda s, L: [w for a, r in _beats(s, L, "rows", 0.8, 0.6) if r.get("icon") == "cry" for w in _every(a + 0.4, L - 0.3, 0.8)])],
    "kitrefs": [],
    "navelcard": [],
    # toothmyth: the X draws at xAt (9127), the thermometer drops away at xAt + 0.8 (9128), drool drips every 1.2 s (9130)
    "toothmyth": [M("draw", "x", lambda s, L: (num(s, "xAt", min(2, L * 0.4)), num(s, "xAt", min(2, L * 0.4)) + 0.48)),
                  M("drop", "thermometer", lambda s, L: (num(s, "xAt", min(2, L * 0.4)) + 0.8, num(s, "xAt", min(2, L * 0.4)) + 0.8)),
                  M("drop", "drool", lambda s, L: _every(0.8, L - 0.5, 1.2))],
    # droolbib: drool drips every 1 s (9154); the wet spot on the bib grows over max(0.6, L/2) (9155)
    "droolbib": [M("drop", "drool", lambda s, L: _every(0.7, L - 0.5, 1.0)),
                 M("fill", "wet", lambda s, L: (1.2, 1.2 + max(0.6, L * 0.5)))],
    # toothtime: drool drips every 0.9 s from the first mark until the second (9173)
    "toothtime": [M("drop", "drool", _toothtime_drool)],
    # nocause: each arrow draws in 0.35 s (9201), its card's X draws at +0.9 (9204); a fever card's level climbs 0.6 s (9206)
    "nocause": [M("draw", "arrow", lambda s, L: [(a, a + 0.35) for a, _ in _beats(s, L, "items", 0.5, 0.6)]),
                M("draw", "x", lambda s, L: [(a + 0.9, a + 1.3) for a, _ in _beats(s, L, "items", 0.5, 0.6)]),
                M("fill", "thermometer", lambda s, L: [(a + 0.3, a + 0.9) for a, it in _beats(s, L, "items", 0.5, 0.6) if it.get("icon") == "fever"])],
    # gumsigns: drool drips every 1 s (9222)
    "gumsigns": [M("drop", "drool", lambda s, L: _every(0.5, L - 0.5, 1.0))],
    # coolring: cards drop in from y -90 (9258); the cloth card's drool drips every 1.6 s (9266); the necklace X draws at +0.8 (9269)
    "coolring": [M("drop", "cards", lambda s, L: [(a, a) for a, _ in _beats(s, L, "tips", 0.4, 0.7)]),
                 M("drop", "drool", lambda s, L: [w for a, tp in _beats(s, L, "tips", 0.4, 0.7) if tp.get("icon") == "cloth" for w in _every(a + 0.4, L - 0.3, 1.6)]),
                 M("draw", "x", lambda s, L: [(a + 0.8, a + 1.2) for a, tp in _beats(s, L, "tips", 0.4, 0.7) if tp.get("icon") == "necklace"])],
    # toothalarm: the bar's phone rings every 1.2 s (9292); a fever row's level climbs 0.8 s (9299); a cry row's tears fall every 0.8 s (9300)
    "toothalarm": [M("ring", "phone", lambda s, L: (0.8, L - 0.3, 1.2)),
                   M("fill", "thermometer", lambda s, L: [(a + 0.3, a + 1.1) for a, r in _beats(s, L, "rows", 0.8, 0.6) if r.get("icon") == "fever"]),
                   M("drop", "tears", lambda s, L: [w for a, r in _beats(s, L, "rows", 0.8, 0.6) if r.get("icon") == "cry" for w in _every(a + 0.4, L - 0.3, 0.8)])],
    "toothrefs": [],
    # smilecard: four hearts float up on 1.4 s loops (9344)
    "smilecard": [M("float", "hearts", lambda s, L: (1.0, L - 0.5, 1.4))],
    # triblame: the family tiles drop from y -300 (bounce.out) 0.12 s apart (9372)
    "triblame": [M("drop", "tiles", lambda s, L: [(0.45 + i * 0.12, 0.45 + i * 0.12) for i in range(len(items(s, "who")))])],
    "tapgrid": [],
    # triphone: the receiving phones buzz (0.28 s) as each event lands, 1.1 s after its beat (9502-9515)
    "triphone": [M("ring", "phones", lambda s, L: [(a + 1.1, a + 1.38, 1.0) for a, _ in _beats(s, L, "events", 1.0, 0.8)])],
    # zerodrop: the water glass drains from 0.2 s for max(0.6, bigAt + 0.1) (9559-9560)
    "zerodrop": [M("drain", "glass", lambda s, L: (0.2, 0.2 + max(0.6, num(s, "bigAt", 0) + 0.1)))],
    "lolacup": [],
    # milkfill: the milk drop fills from 0.3 s until pctAt (9628); each drink card's X draws at +0.35 (9639)
    "milkfill": [M("fill", "drop", lambda s, L: (0.3, 0.3 + max(0.6, num(s, "pctAt", 0.8) - 0.3))),
                 M("draw", "x", lambda s, L: [(a + 0.35, a + 0.72) for a, _ in _beats(s, L, "nos", L * 0.5, 0.4)])],
    # eggtummy: water fills the tummy for 1.2 s at fillAt + 0.1 (9664); three milk drops fall on 1.2 s loops (9666)
    "eggtummy": [M("fill", "tummy", lambda s, L: (num(s, "fillAt", L * 0.4) + 0.1, num(s, "fillAt", L * 0.4) + 1.3)),
                 M("drop", "milk", lambda s, L: sorted(w for k in range(3) for w in _every(num(s, "fillAt", L * 0.4) + 1.4 + k * 0.3, L - 0.3, 1.2)))],
    # scoopcheck: the bottle's milk level rises for 0.8 s (9693); the X draws over the jug 0.45 s after badAt (9696)
    "scoopcheck": [M("fill", "bottle", lambda s, L: (0.8, 1.6)),
                   M("draw", "x", lambda s, L: (_scoopcheck_bad(s, L) + 0.45, _scoopcheck_bad(s, L) + 0.85))],
    # sunswitch: the sun's sweat drop falls every 1 s (9716); the milk-drop card's hearts float up every 1.2 s (9727)
    "sunswitch": [M("drop", "sweat", lambda s, L: _every(0.5, L - 0.3, 1.0)),
                  M("float", "hearts", lambda s, L: [(a + 0.4, L - 0.3, 1.2) for i, (a, _) in enumerate(_beats(s, L, "cards", 0.8, 0.6)) if i % 2 == 0])],
    # cupday: the calendar flips 1 to 6, one number every min(0.22, max(0.12, L*0.3/6)) s (9745-9746)
    "cupday": [M("countup", "months", lambda s, L: (0.3, 0.3 + 5 * min(0.22, max(0.12, L * 0.05)), 5))],
    # wetalarm: a tears row's tear falls every 1.2 s (9782)
    "wetalarm": [M("drop", "tears", lambda s, L: [w for a, r in _beats(s, L, "rows", 0.8, 0.6) if r.get("icon") == "tears" for w in _every(a + 0.5, L - 0.3, 1.2)])],
    # jugrefs: the jug's water rises one step (0.4 s) at each source's beat (9809)
    "jugrefs": [M("fill", "jug", lambda s, L: [(a, a + 0.4) for a, _ in _beats(s, L, "refs", 0.8, 0.6)])],
    # bottlecard: four hearts float up on 1.4 s loops (9835)
    "bottlecard": [M("float", "hearts", lambda s, L: (1.0, L - 0.5, 1.4))],
    # ---- ep124 (ChatGPT Skydive): soloclick, talkwave, sheetsnap, calslide, circlehint, holdup, usagejar ----
    # soloclick: the cursor zooms 0.28 s to each click (10937); z's float up every 1.1 s (10942)
    "soloclick": [M("scroll", "cursor", lambda s, L: [(c["at"] - 0.28, c["at"]) for c in items(s, "clicks")
                                                      if isinstance(c, dict) and isinstance(c.get("at"), (int, float))]),
                  M("float", "zs", lambda s, L: _loop(0.9, L - 0.6, 1.1))],
    # talkwave: the voice waveform pulses from waveAt to the end (10966)
    "talkwave": [M("wave", "bars", lambda s, L: _loop(num(s, "waveAt", L * 0.4), L - 0.3, 1.0))],
    "sheetsnap": [],
    "calslide": [],
    # circlehint: the circle draws 0.7 s at circleAt, the arrow 0.4 s from +0.6 (11039-11040)
    "circlehint": [M("draw", "circle", lambda s, L: (num(s, "circleAt", L * 0.45), num(s, "circleAt", L * 0.45) + 0.7)),
                   M("draw", "arrow", lambda s, L: (num(s, "circleAt", L * 0.45) + 0.6, num(s, "circleAt", L * 0.45) + 1.0))],
    # holdup: the countdown ring empties over `count` s from countAt (11058); the keycaps press 0.3 s apart (11070)
    "holdup": [M("timer", "ring", lambda s, L: (num(s, "countAt", 0.6), num(s, "countAt", 0.6) + num(s, "count", 3), 1.0)),
               M("typing", "keys", lambda s, L: (num(s, "keysAt", L * 0.8), num(s, "keysAt", L * 0.8) + 0.3 * len(items(s, "keys")),
                                                 2 * len(items(s, "keys"))) if items(s, "keys") else [])],
    # usagejar: the jar's level rises the whole scene (11087); the mic "listens in silence", so its rings stay quiet
    "usagejar": [M("fill", "jar", lambda s, L: (0.3, 0.3 + max(1, L - 0.6)))],
    # ---- ep125 (Notion family page): askloop, nlinkset, famprompt, pagebuild, shareedit ----
    # askloop: the bubbles fly off sideways as the page lands (7852)
    "askloop": [M("scroll", "bubbles", lambda s, L: (num(s, "pageAt", L * 0.6) - 0.2, num(s, "pageAt", L * 0.6) + 0.2) if items(s, "asks") else [])],
    # nlinkset: the cable draws across the gap for 0.5 s at linkAt (7890)
    "nlinkset": [M("draw", "cable", lambda s, L: (num(s, "linkAt", L * 0.62), num(s, "linkAt", L * 0.62) + 0.5))],
    # famprompt: the prompt wipes in after the toggle (7924); the work spinner turns until the scene ends (7932)
    "famprompt": [M("typing", "prompt", lambda s, L: _famprompt(s, L)[0]),
                  M("timer", "spinner", lambda s, L: (_famprompt(s, L)[1], L, 1.0) if s.get("work") else [])],
    "pagebuild": [],
    # shareedit: the email types in over min(1.2, 0.06*len) s at emailAt (7982)
    "shareedit": [M("typing", "email", lambda s, L: (num(s, "emailAt", 0.8), num(s, "emailAt", 0.8) + min(1.2, 0.06 * len(str(s.get("email", "")))),
                                                     len(str(s.get("email", "")))) if s.get("email") else [])],
    # ---- ep126 (voice mode tutor): learnq, waveicon, tutorsay, hushmode, recapflip ----
    # learnq: the books drop onto the shelf (bounce.out) at their beats (7690)
    "learnq": [M("drop", "books", lambda s, L: _drops(items(s, "books"), L, 0.7, 0.45))],
    # waveicon: the sound-wave bars pulse every 0.8 s from waveAt + 0.6 (7720)
    "waveicon": [M("wave", "bars", lambda s, L: _loop(num(s, "waveAt", L * 0.3) + 0.6, L - 0.4, 0.8))],
    # tutorsay: the spoken lines wipe into the bubble (7743); the voice wave pulses until the last line is in (7744)
    "tutorsay": [M("typing", "said", _tutorsay_said),
                 M("wave", "voice", lambda s, L: _loop(0.4, max(0.5, _tutorsay_said(s, L)[1]) if items(s, "say") else 0.5, 0.5))],
    # hushmode: z's float up every 2 s (7773); the voice bars run while the button is held (7786); the gear's speed
    # slider slides 0.6 s at gearAt + 0.8 (7793)
    "hushmode": [M("float", "zs", lambda s, L: _loop(0.6, L - 0.6, 2.0)),
                 M("wave", "bars", lambda s, L: (num(s, "holdAt", L * 0.4) + 0.1, num(s, "holdAt", L * 0.4) + 1.8, 0.4)),
                 M("scroll", "slider", lambda s, L: (num(s, "gearAt", L * 0.65) + 0.8, num(s, "gearAt", L * 0.65) + 1.4) if len(items(s, "gear")) > 1 else [])],
    # recapflip: the recap prompt wipes into the text box after the flip (7813)
    "recapflip": [M("typing", "prompt", lambda s, L: _clamped_lines(items(s, "prompt"), L, num(s, "flipAt", 1.0) + 0.4, num(s, "flipAt", 1.0) + 0.5, 0.35)[0])],
    # ---- ep127 (one WFH day, three Claude tools): grabhand, dayclock, lidrule, planbadge, reviewgate ----
    # grabhand: laughs float up every 1.6 s after the grab (BUILD.grabhand)
    "grabhand": [M("float", "laughs", lambda s, L: _loop(num(s, "grabAt", max(0.9, L * 0.3)) + 0.5, L - 0.8, 1.6))],
    # dayclock: the hands sweep 0.8 s at each stop; the Code-tab task types in line by line
    "dayclock": [M("clock", "hands", lambda s, L: [(a, a + 0.8) for a in _dayclock(s, L)[0]]),
                 M("typing", "task", lambda s, L: _dayclock(s, L)[1])],
    # lidrule: the cloud spinner turns from 0.5 s to the end
    "lidrule": [M("timer", "spinner", lambda s, L: _loop(0.5, L, 1.0))],
    # planbadge: the coral strike draws through the crossed tag for 0.4 s at crossAt
    "planbadge": [M("draw", "strike", lambda s, L: (num(s, "crossAt", L * 0.5), num(s, "crossAt", L * 0.5) + 0.4) if s.get("cross") else [])],
    # reviewgate: each gate's review bar fills from its beat + 0.3 for 0.7 s (itemAt 0.6, 0.6)
    "reviewgate": [M("fill", "bars", lambda s, L: [(a + 0.3, a + 1.0) for a in _item_ats(s, L, "gates", 0.6, 0.6)])],
    # ---- ep128 (Claude memory: kitchen rules once): retypestack, remembernote, nightask, memtopics, memoff ----
    # retypestack: rows and the stamp are beats (pops, stamp); nothing moves on its own
    "retypestack": [],
    # remembernote: the prompt types into the box from 0.4 s; each rule row is written in (0.45 s)
    "remembernote": [M("typing", "prompt", lambda s, L: _adh28_typed(items(s, "prompt"))[0]),
                     M("draw", "rules", _remembernote_rules)],
    # nightask: the prompt types into the new-chat box from 0.4 s (the moon wobble is an idle loop)
    "nightask": [M("typing", "prompt", lambda s, L: _adh28_typed(items(s, "prompt"))[0])],
    # memtopics: the coral strike draws through lines[strike] for 0.4 s at sayAt + 0.6
    "memtopics": [M("draw", "strike", lambda s, L: (num(s, "sayAt", L * 0.7) + 0.6, num(s, "sayAt", L * 0.7) + 1.0) if s.get("say") and isinstance(s.get("strike"), int) else [])],
    # memoff: rows, the sheet and the switch flip are beats; nothing moves on its own
    "memoff": [],
    # ---- ep129 (Claude dictation in Tagalog): tlclaim, langpick, kyramic, hatilist, micwave ----
    # tlclaim: the big number counts up from 0.4 s for 1.4 s (24 steps); the mic rings pulse while the words drop
    "tlclaim": [M("countup", "big", lambda s, L: (0.4, 1.8, 24)), M("wave", "mic", _tlclaim_rings)],
    # langpick: the highlight glides from the first row down to the picked one at pickAt for 0.6 s
    "langpick": [M("scroll", "highlight", lambda s, L: (num(s, "pickAt", L * 0.6), num(s, "pickAt", L * 0.6) + 0.6))],
    # kyramic: the dictated lines write in (KRM_LINES); the mic rings pulse every 1.1 s from 0.9 s while they do; the
    # magnifier glides over the text for 1.0 s at checkAt (the baby's sway is an idle loop)
    "kyramic": [M("typing", "lines", lambda s, L: _krm_lines(s)),
                M("wave", "mic", lambda s, L: _loop(0.9, _krm_lines(s)[1] - 0.2, 1.1) if _krm_lines(s) else []),
                M("scroll", "lens", lambda s, L: (num(s, "checkAt", L * 0.7), num(s, "checkAt", L * 0.7) + 1.0) if s.get("check") else [])],
    # hatilist: rows drop and tick, the share flash is a beat; nothing moves on its own
    "hatilist": [],
    # micwave: the sound-wave bars pulse from waveAt + 0.5 for up to 2.4 s
    "micwave": [M("wave", "bars", lambda s, L: _loop(num(s, "waveAt", L * 0.45) + 0.5, min(L - 0.3, num(s, "waveAt", L * 0.45) + 2.9), 0.6))],
    # ---- ep130 (Claude Docs: the family's Christmas messages, a tab each): tabdoc, gcflood, docprompt, tabfill, linkshare ----
    # tabdoc: each tab's message writes in (0.7 s) at its beat; the parol's swing is an idle loop
    "tabdoc": [M("typing", "msg", _tabdoc_msgs)],
    # gcflood: the spam pushes the chat up (0.35 s per spam bubble from spamAt) and it scrolls back down at backAt (0.5 s)
    "gcflood": [M("scroll", "push", lambda s, L: (num(s, "spamAt", L * 0.5), num(s, "spamAt", L * 0.5) + 0.35 * max(1, len(items(s, "spam"))))),
                M("scroll", "back", lambda s, L: (num(s, "backAt", L * 0.72), num(s, "backAt", L * 0.72) + 0.5))],
    # docprompt: the screenshots drop into the tray (from 1.9 s, 0.12 apart, at most 5 thumbs); the prompt writes in
    "docprompt": [M("drop", "thumbs", lambda s, L: [(1.9 + 0.12 * i, 1.9 + 0.12 * i + 0.3) for i in range(min(5, num(s, "shots", 1)))]),
                  M("typing", "prompt", _docprompt_typed)],
    # tabfill: each tab's lines write in; the magnifier glides over the text for 1.0 s at checkAt
    "tabfill": [M("typing", "lines", _tabfill_lines),
                M("scroll", "lens", lambda s, L: (num(s, "checkAt", L * 0.75), num(s, "checkAt", L * 0.75) + 1.0) if s.get("check") else [])],
    # linkshare: the highlight glides to the picked option for 0.5 s at pickAt
    "linkshare": [M("scroll", "highlight", lambda s, L: (num(s, "pickAt", L * 0.5), num(s, "pickAt", L * 0.5) + 0.5)
                   if isinstance(s.get("web"), dict) and s["web"].get("pick") else [])],
    # ---- ep131 (quick write in the Claude desktop app): qwcold, qwswitch, qwkeyhold, qwspeak, qwrules ----
    # qwcold: rings pulse around the held key every 0.9 s from holdAt + 0.1 to relAt - 0.2; then the reply lines write in
    # from relAt + 0.2 (QW_SEGS, cap 1.2); the baby's sway is an idle loop
    "qwcold": [M("wave", "key", lambda s, L: _loop(_qwcold_times(s)[0] + 0.1, _qwcold_times(s)[1] - 0.2, 0.9)),
               M("typing", "reply", lambda s, L: _qw_segs(items(s, "lines"), _qwcold_times(s)[1] + 0.2, 1.2))],
    # qwswitch: pills, the card, rows and the toggle flips are beats; nothing moves on its own
    "qwswitch": [],
    # qwkeyhold: the pointer glides to the field (0.3 s, 0.5 s); rings pulse while the key is held; the said words appear
    # from holdAt + 0.3 to relAt - 0.3; the strike draws for 0.4 s from relAt + 0.1; out writes in from relAt + 0.5
    "qwkeyhold": [M("scroll", "pointer", lambda s, L: (0.3, 0.8)),
                  M("wave", "key", lambda s, L: _loop(_qwkey_times(s, L)[0] + 0.1, _qwkey_times(s, L)[1] - 0.2, 0.9)),
                  M("typing", "said", lambda s, L: (_qwkey_times(s, L)[0] + 0.3, max(_qwkey_times(s, L)[0] + 0.35, _qwkey_times(s, L)[1] - 0.3), len(str(s.get("said") or "")))),
                  M("draw", "strike", lambda s, L: (_qwkey_times(s, L)[1] + 0.1, _qwkey_times(s, L)[1] + 0.5) if s.get("strike") else []),
                  M("typing", "out", lambda s, L: (_qwkey_times(s, L)[1] + 0.5, _qwkey_times(s, L)[1] + 0.5 + min(1.4, 0.045 * len(str(s.get("out") or ""))), len(str(s.get("out") or ""))))],
    # qwspeak: the selection sweeps (0.6 s at selAt); rings pulse while the keys are held; the ask writes in; the card
    # lines write in from cardAt + 0.3
    "qwspeak": [M("fill", "selection", lambda s, L: (num(s, "selAt", 0.9), num(s, "selAt", 0.9) + 0.6)),
                M("wave", "keys", lambda s, L: _loop(_qwspeak_times(s, L)[0] + 0.1, _qwspeak_times(s, L)[3] - 0.1, 0.9)),
                M("typing", "ask", lambda s, L: (_qwspeak_times(s, L)[1], _qwspeak_times(s, L)[1] + _qwspeak_times(s, L)[2], len(str(s.get("ask") or "")))),
                M("typing", "card", lambda s, L: _qw_segs(items(s, "card"), num(s, "cardAt", L * 0.62) + 0.3, 1.2))],
    # qwrules: the first rule's icon pulses rings from its beat + 0.3 for up to 2.7 s
    "qwrules": [M("wave", "icon", _qwrules_first)],
    # ---- ep132 (Claude on CarPlay): cpjam, cpdash, cpask, cpdoc, cppark ----
    # cpjam: the clock hand turns from 0.3 s to the end; the car screen's voice bars bounce once a second from screenAt + 0.4
    # (car sways, tail-light glows and beeps are idle loops or beats)
    "cpjam": [M("clock", "dial", lambda s, L: (0.3, L - 0.1, 0.8)),
              M("wave", "bars", lambda s, L: _loop(num(s, "screenAt", L * 0.55) + 0.4, L - 0.7, 1.0))],
    # cpdash: the finger glides to the tile (tapAt - 0.5, 0.5 s); chips, the dashboard and the gear light are beats
    "cpdash": [M("scroll", "finger", lambda s, L: (num(s, "tapAt", num(s, "dashAt", L * 0.6) + 1.2) - 0.5, num(s, "tapAt", num(s, "dashAt", L * 0.6) + 1.2)))],
    # cpask: the voice bars bounce from 0.5 s until the reply; Claude's question types in from replyAt + 0.2 (the road's lane
    # lines scroll the whole scene: an idle loop)
    "cpask": [M("wave", "bars", lambda s, L: _loop(0.5, max(0.8, num(s, "replyAt", L * 0.65) - 0.1) - 0.5, 1.0)),
              M("typing", "reply", lambda s, L: (num(s, "replyAt", L * 0.65) + 0.2, num(s, "replyAt", L * 0.65) + 0.2 + min(1.2, 0.045 * len(str(s.get("reply") or ""))), len(str(s.get("reply") or ""))))],
    # cpdoc: the "still talking" bars bounce from 0.6 s to the end; every plan row and reply line types in at its beat
    "cpdoc": [M("wave", "bars", lambda s, L: _loop(0.6, L - 0.7, 1.0)),
              M("typing", "plan", lambda s, L: [(a, a + min(1.2, 0.045 * len(text_of(x))), len(text_of(x))) for a, x in zip(_item_ats(s, L, "plan", 1.2, 0.4), items(s, "plan"))]
                + [(a, a + min(1.2, 0.045 * len(text_of(x))), len(text_of(x))) for a, x in zip(_item_ats(s, L, "reply", L * 0.45, 0.2), items(s, "reply"))])],
    # cppark: the gear light slides to P (parkAt + 0.3, 0.5 s); lamp glows and the heart pulse are idle loops
    "cppark": [M("scroll", "gear", lambda s, L: (num(s, "parkAt", L * 0.45) + 0.3, num(s, "parkAt", L * 0.45) + 0.8))],
    # ---- ep133 ("Scam ba 'to?"): scamq, shotguard, redask, flagpins, antiscam ----
    # scamq: the sleepy thumb drifts toward the link from 1.7 s to askAt - 0.3 (the "?" bob is an idle loop)
    "scamq": [M("scroll", "thumb", lambda s, L: (1.7, max(2.0, num(s, "askAt", L * 0.6) - 0.3)))],
    # shotguard: each cover bar fills (0.4 s) at max(shotAt + 0.8, its beat)
    "shotguard": [M("fill", "cover", lambda s, L: [(max(num(s, "shotAt", L * 0.3) + 0.8, a), max(num(s, "shotAt", L * 0.3) + 0.8, a) + 0.4)
                                                   for a in _item_ats(s, L, "cover", L * 0.5, 0.35)])],
    # redask: the finger glides to the picked row (pickAt - 0.5, 0.5 s); each prompt line types in at its beat
    "redask": [M("scroll", "finger", lambda s, L: (num(s, "pickAt", L * 0.25) - 0.5, num(s, "pickAt", L * 0.25))),
               M("typing", "prompt", lambda s, L: [(a, a + min(1.4, 0.045 * len(text_of(x))), len(text_of(x)))
                                                   for a, x in zip(_item_ats(s, L, "prompt", num(s, "pickAt", L * 0.25) + 0.9, 0.45), items(s, "prompt"))])],
    # flagpins: the magnifier glides from 0.5 s to the first flag's beat; the strike draws on the yes/no pill (warnAt + 0.4, 0.4 s)
    "flagpins": [M("scroll", "magnifier", lambda s, L: (0.5, max(1.0, (_item_ats(s, L, "flags", 1.0, 0.4) or [1.0])[0]))),
                 M("draw", "strike", lambda s, L: (min(L - 0.6, num(s, "warnAt", L * 0.78)) + 0.4, min(L - 0.6, num(s, "warnAt", L * 0.78)) + 0.8))],
    # antiscam: the digits type in 0.25 s apart from dialAt; the phone's rings pulse every 1 s for 3 s after the last digit
    "antiscam": [M("typing", "dial", lambda s, L: (_asc_dial(s, L), _asc_dial(s, L) + 0.25 * len(str(s.get("dial") or "")), len(str(s.get("dial") or "")))),
                 M("ring", "phone", lambda s, L: _loop(_asc_dial(s, L) + 0.25 * len(str(s.get("dial") or "")) + 0.3,
                                                       min(L - 0.4, _asc_dial(s, L) + 0.25 * len(str(s.get("dial") or "")) + 3.3), 1.0))],
    # ---- ep134 (the 9 PM client contract): ctrfirst, pdfpick, clauseask, pagecite, askclient ----
    # ctrfirst: the three PDF sheets riffle one after another from 0.5 s (0.4 s each, 0.25 s apart)
    "ctrfirst": [M("scroll", "sheets", lambda s, L: (0.5, 1.4))],
    # pdfpick: the finger glides to the picked row (pickAt - 0.5, 0.5 s); the PDF card flies into the composer (pickAt + 0.45, 0.4 s)
    "pdfpick": [M("scroll", "finger", lambda s, L: (num(s, "pickAt", L * 0.3) - 0.5, num(s, "pickAt", L * 0.3))),
                M("drop", "file", lambda s, L: (num(s, "pickAt", L * 0.3) + 0.45, num(s, "pickAt", L * 0.3) + 0.85))],
    # clauseask: each prompt line types in at its beat (itemAt 0.6, 0.6; min(1.4, 0.045 * length) s)
    "clauseask": [M("typing", "prompt", lambda s, L: [(a, a + min(1.4, 0.045 * len(text_of(x))), len(text_of(x)))
                                                      for a, x in zip(_item_ats(s, L, "prompt", 0.6, 0.6), items(s, "prompt"))])],
    # pagecite: the finger glides to the page chip (openAt - 0.5, 0.5 s); the highlighter sweeps the clause (openAt + 0.8, 0.6 s)
    "pagecite": [M("scroll", "finger", lambda s, L: (num(s, "openAt", L * 0.45) - 0.5, num(s, "openAt", L * 0.45))),
                 M("draw", "highlight", lambda s, L: (num(s, "openAt", L * 0.45) + 0.8, num(s, "openAt", L * 0.45) + 1.4))],
    # askclient: the paper plane flies off after send (min(L - 1.0, sendAt) + 0.3, 0.8 s)
    "askclient": [M("scroll", "plane", lambda s, L: (min(L - 1.0, num(s, "sendAt", L * 0.45)) + 0.3, min(L - 1.0, num(s, "sendAt", L * 0.45)) + 1.1))],
    # ---- ep135 (palengke run with voice mode): plkq, plkwave, plkplan, plkstall, plkleft ----
    # plkq: rows, ticks, the missing line and the stamp are entrances and beats (no continuous motion)
    "plkq": [],
    # plkwave: the voice orb pulses once a second from tapAt + 0.6 to the end (tapAt default L * 0.35)
    "plkwave": [M("wave", "orb", lambda s, L: (num(s, "tapAt", L * 0.35) + 0.6, L - 0.2, 1.0))],
    # plkplan: each prompt line types in at its beat (itemAt 0.5, 0.45; min(1.4, 0.045 * length) s)
    "plkplan": [M("typing", "prompt", lambda s, L: [(a, a + min(1.4, 0.045 * len(text_of(x))), len(text_of(x)))
                                                    for a, x in zip(_item_ats(s, L, "prompt", 0.5, 0.45), items(s, "prompt"))])],
    # plkstall: each pick drops into the basket 0.5 s after its bubble (itemAt 0.6, 0.6; 0.45 s fall)
    "plkstall": [M("drop", "basket", lambda s, L: [(a + 0.5, a + 0.95) for a in _item_ats(s, L, "picks", 0.6, 0.6)])],
    # plkleft: the question types into the box after the switch (switchAt + 0.5, default 0.8; min(1.6, 0.05 * length) s)
    "plkleft": [M("typing", "ask", lambda s, L: (num(s, "switchAt", 0.8) + 0.5, num(s, "switchAt", 0.8) + 0.5 + min(1.6, 0.05 * len(str(s.get("ask") or ""))),
                                                 len(str(s.get("ask") or ""))))],
    # ---- ep136 (client work with a connector, a plugin and skills): kpq, kpconn, kpplug, kpslash, kpdocx ----
    # kpq: the mail card, arrow, result tiles and stamp are entrances and beats (no continuous motion)
    "kpq": [],
    # kpconn: the wire draws from Claude to the app at toggleAt + 0.2 for 0.6 s (toggleAt default L * 0.3); each prompt
    # line types at its beat (itemAt L * 0.5, 0.35; min(1.4, 0.045 * length) s)
    "kpconn": [M("draw", "wire", lambda s, L: (num(s, "toggleAt", L * 0.3) + 0.2, num(s, "toggleAt", L * 0.3) + 0.8)),
               M("typing", "prompt", lambda s, L: [(a, a + min(1.4, 0.045 * len(text_of(x))), len(text_of(x)))
                                                   for a, x in zip(_item_ats(s, L, "prompt", L * 0.5, 0.35), items(s, "prompt"))])],
    # kpplug: each skill chip flies out of the box (its "at", else addAt + 0.5 + 0.3 * i; addAt default L * 0.4; 0.4 s)
    "kpplug": [M("drop", "chips", lambda s, L: [((x["at"] if isinstance(x, dict) and isinstance(x.get("at"), (int, float)) else num(s, "addAt", L * 0.4) + 0.5 + 0.3 * i),
                                                 (x["at"] if isinstance(x, dict) and isinstance(x.get("at"), (int, float)) else num(s, "addAt", L * 0.4) + 0.5 + 0.3 * i) + 0.4)
                                                for i, x in enumerate(items(s, "skills"))])],
    # kpslash: each prompt line types at its beat (itemAt L * 0.4, 0.3; min(1.4, 0.045 * length) s)
    "kpslash": [M("typing", "prompt", lambda s, L: [(a, a + min(1.4, 0.045 * len(text_of(x))), len(text_of(x)))
                                                    for a, x in zip(_item_ats(s, L, "prompt", L * 0.4, 0.3), items(s, "prompt"))])],
    # kpdocx: each prompt line types at its beat (itemAt 0.4, 0.3; min(1.4, 0.045 * length) s); each section's bar fills
    # for 0.5 s from its beat (itemAt L * 0.4, 0.35)
    "kpdocx": [M("typing", "prompt", lambda s, L: [(a, a + min(1.4, 0.045 * len(text_of(x))), len(text_of(x)))
                                                   for a, x in zip(_item_ats(s, L, "prompt", 0.4, 0.3), items(s, "prompt"))]),
               M("fill", "sections", lambda s, L: [(a, a + 0.5) for a in _item_ats(s, L, "sections", L * 0.4, 0.35)])],
    # ---- ep137 (a Claude Project as a nightly study shelf): pjq, pjshelf, pjrules, pjnight, pjcarry ----
    # pjq: the card, file rows, quiz bubble, answer chip, moon and stamp are entrances and beats (no continuous motion)
    "pjq": [],
    # pjshelf: each slot drops into the folder at its beat (itemAt 0.5, 0.4; 0.45 s bounce)
    "pjshelf": [M("drop", "slots", lambda s, L: [(a, a + 0.45) for a in _item_ats(s, L, "items", 0.5, 0.4)])],
    # pjrules: each instruction line types at its beat (itemAt 0.6, 0.6; min(1.4, 0.045 * length) s)
    "pjrules": [M("typing", "lines", lambda s, L: [(a, a + min(1.4, 0.045 * len(text_of(x))), len(text_of(x)))
                                                   for a, x in zip(_item_ats(s, L, "lines", 0.6, 0.6), items(s, "lines"))])],
    # pjnight: the message types at msgAt (newAt + 0.6, newAt default 0.9; min(1.4, 0.045 * length) s)
    "pjnight": [M("typing", "msg", lambda s, L: (num(s, "msgAt", num(s, "newAt", 0.9) + 0.6),
                                                 num(s, "msgAt", num(s, "newAt", 0.9) + 0.6) + min(1.4, 0.045 * len(str(s.get("msg") or ""))),
                                                 len(str(s.get("msg") or ""))))],
    # pjcarry: a page drops from the wrong-answers card into the project files tray at dropAt (L * 0.65, at least
    # listAt + 0.8, at most L - 0.9; 0.5 s)
    "pjcarry": [M("drop", "page", lambda s, L: (max(num(s, "listAt", L * 0.4) + 0.8, min(L - 0.9, num(s, "dropAt", L * 0.65))),
                                                max(num(s, "listAt", L * 0.4) + 0.8, min(L - 0.9, num(s, "dropAt", L * 0.65))) + 0.5))],
    # ---- ep146 ("Ano'ng ulam bukas?": a ref-check ulam tool as an artifact on the Free plan): ulmq, ulmset, ulmask, ulmtool, ulmtips ----
    # ulmq: the buttons slide in, fill and check at beats; the result banner and stamp are beats (no continuous motion)
    "ulmq": [],
    # ulmset: the switch flip and the chips are beats (no continuous motion)
    "ulmset": [],
    # ulmask: each prompt line types at its beat (itemAt 0.5, 0.45); the artifact panel, its buttons and the note are beats
    "ulmask": [M("typing", "lines", _ulmask_typing)],
    # ulmtool: the taps and the result rows are beats (no continuous motion)
    "ulmtool": [],
    # ulmtips: the notes, their magnets and the warning strip are beats (entrances)
    "ulmtips": [],
    # ---- ep145 (a free night class: the Claude Academy plugin teaches one lesson a part at a time in the Claude app): acdq, acdadd, acdask, acdstep, acdtips ----
    # acdq: the rows slide in and the checks fill at beats; the progress bar under them fills from markAt
    "acdq": [M("fill", "bar", _acdq_fill)],
    # acdadd: the search query types; the tile, the Add tap and the chips are beats
    "acdadd": [M("typing", "query", _acdadd_typing)],
    # acdask: each prompt line types at its beat (itemAt 0.5, 0.45); the course card, lessons and link tap are beats
    "acdask": [M("typing", "lines", _acdask_typing)],
    # acdstep: your answers type; Claude's turns, the progress flip and the link card are beats
    "acdstep": [M("typing", "turns", _acdstep_typing)],
    # acdtips: the binder cards, their ticks and the warning strip are beats (entrances)
    "acdtips": [],
    # ---- ep144 (year-end client inbox: the Gmail connector finds unreplied client emails, replies sent only after Allow once): inbq, inblink, inbask, inbsend, inbtips ----
    # inbq: the rows slide in and the reply marks pop at beats; the stamp is a beat (no continuous motion)
    "inbq": [],
    # inblink: the step tiles light, the switch slides and the permission value flips at beats (no continuous motion)
    "inblink": [],
    # inbask: each prompt line types at its beat (itemAt 0.5, 0.45); the rows, the link tap and the peek are beats
    "inbask": [M("typing", "lines", _inbask_typing)],
    # inbsend: ask, ask2, the draft lines and the send line type in turn; the approval sheet, the tap and the sent chip are beats
    "inbsend": [M("typing", "lines", _inbsend_typing)],
    # inbtips: the postcards, their stamps and the warning strip are beats (entrances)
    "inbtips": [],
    # ---- ep143 (Lola's stories for Kyra: voice mode in Tagalog interviews Lola, then a Claude Doc with a tab per story): lskq, lskset, lsktalk, lskdoc, lsktips ----
    # lskq: tabs and the stamp are beats; the quoted lines type one after another from the last tab + 0.4
    "lskq": [M("typing", "lines", _lskq_lines)],
    # lskset: the row tap, the tiles and the marks are beats; the sound-wave bars pulse from kAt (wave tile + 0.5) to the end
    "lskset": [M("wave", "bars", lambda s, L: _loop(_lskset_k(s, L), L - 0.2, 1.0))],
    # lsktalk: each prompt line types at its beat (itemAt 0.5, 0.45); the voice orb pulses from voiceAt + 0.4 to stopAt;
    # the bubbles, Stop and the saved chip are beats
    "lsktalk": [M("typing", "lines", lambda s, L: _lsktalk_times(s, L)[0]),
                M("wave", "orb", lambda s, L: (lambda tm: _loop(tm[1] + 0.4, tm[2], 1.0))(_lsktalk_times(s, L)))],
    # lskdoc: ask and ask2 type, then the doc lines type after the last tab; the question, the tabs and the chip are beats
    "lskdoc": [M("typing", "ask", _lskdoc_typing)],
    # lsktips: the polaroids and the warning strip are beats (entrances)
    "lsktips": [],
    # ---- ep142 (back-to-work Monday: Kyra duty split with the Google Calendar connector): gcdq, gcdlink, gcdask, gcdadd, gcdtips ----
    # gcdq: the meetings, the duty blocks and the stamp are beats (entrances)
    "gcdq": [],
    # gcdlink: the steps, the switch flip (toggleAt) and the chips are beats
    "gcdlink": [],
    # gcdask: each prompt line types at its beat (itemAt 0.5, 0.45; min(1.6, 0.045 * length) s); the plan rows are beats
    "gcdask": [M("typing", "lines", lambda s, L: [(a, a + min(1.6, 0.045 * len(text_of(x))), len(text_of(x)))
                                                  for a, x in zip(_item_ats(s, L, "lines", 0.5, 0.45), items(s, "lines"))])],
    # gcdadd: the ask types at askAt + 0.3 (askAt 0.4) and ask2 0.1 s after it; the events drop into the day 0.35 s apart from
    # addAt (allowAt + 0.5, at most L - 0.4 - 0.35 * events), a plop as each lands (0.3 s fall)
    "gcdadd": [M("typing", "ask", lambda s, L: (lambda a, n: (a, a + min(1.6, 0.045 * n), n))(num(s, "askAt", 0.4) + 0.3, len(s.get("ask") or ""))),
               M("typing", "ask2", lambda s, L: (lambda n: (lambda a: [(a, a + min(1.6, 0.045 * n), n)])(
                   num(s, "askAt", 0.4) + 0.3 + min(1.6, 0.045 * len(s.get("ask") or "")) + 0.1) if n else [])(len(s.get("ask2") or ""))),
               M("drop", "events", lambda s, L: [(_gcd_add(s, L) + 0.35 * i + 0.3,) * 2 for i in range(len(items(s, "events")))])],
    # gcdtips: the cards and the warning strip are beats
    "gcdtips": [],
    # ---- ep141 (post-Christmas house reset on a Claude whiteboard: dictate a brain dump, groups and arrows, a timeline, find the gap): wbdq, wbdask, wbdsort, wbdtime, wbdtips ----
    # wbdq: sections and notes are beats; the two arrows between sections draw at linksAt (last section + 0.4, at most L - 0.9; 0.3 s each)
    "wbdq": [M("draw", "arrows", lambda s, L: (lambda a: [(a + 0.3 * i, a + 0.3 * i + 0.3) for i in range(2)])(
        min(L - 0.9, num(s, "linksAt", max([0.4] + _item_ats(s, L, "groups", 0.4, 0.25)) + 0.4))))],
    # wbdask: each dump line types at its beat (itemAt 0.5, 0.45; min(1.6, 0.045 * length) s); the mic rings pulse every 1 s from 0.3 s
    # to the end of dictation (doneAt, last line end + 0.3, at most L - 1.8) - 0.2
    "wbdask": [M("typing", "lines", lambda s, L: [(a, a + min(1.6, 0.045 * len(text_of(x))), len(text_of(x)))
                                                  for a, x in zip(_item_ats(s, L, "lines", 0.5, 0.45), items(s, "lines"))]),
               M("wave", "mic", lambda s, L: _loop(0.3, _wbd_done(s, L) - 0.2, 1.0))],
    # wbdsort: the notes fly into their sections from sortAt + 0.3 (sortAt L * 0.35, at most L - 2.0), 0.12 s apart, landing 0.45 s later
    # (a plop each); the arrows draw at linkAt (L * 0.62, at most L - 1.2, at least sort + 0.6 + 0.12 * notes), 0.45 s apart, 0.4 s each
    "wbdsort": [M("drop", "notes", lambda s, L: [(_wbd_sort(s, L) + 0.75 + 0.12 * i,) * 2 for i in range(len(items(s, "notes")))]),
                M("draw", "links", lambda s, L: (lambda a: [(a + 0.45 * i, a + 0.45 * i + 0.4) for i in range(len(items(s, "links")))])(
                    min(L - 1.2, max(_wbd_sort(s, L) + 0.6 + 0.12 * len(items(s, "notes")), num(s, "linkAt", L * 0.62)))))],
    # wbdtime: the ask types at askAt + 0.3 (askAt 0.4); the timeline line draws at daysAt + 0.2 (ask end + 0.3, at most L - 2.0; 0.5 s);
    # the gap ask types at gapAt + 0.3 (L * 0.55, at most L - 1.6, at least the last column + 0.2)
    "wbdtime": [M("typing", "ask", lambda s, L: (lambda a, n: (a, a + min(1.6, 0.045 * n), n))(num(s, "askAt", 0.4) + 0.3, len(s.get("ask") or ""))),
                M("draw", "line", lambda s, L: (lambda d: (d + 0.2, d + 0.7))(_wbd_days(s, L))),
                M("typing", "gap", lambda s, L: (lambda n: (lambda g: [(g + 0.3, g + 0.3 + min(1.6, 0.045 * n), n)])(
                    min(L - 1.6, max(_wbd_days(s, L) + 0.4 + 0.35 * len(items(s, "days")) + 0.2, num(s, "gapAt", L * 0.55)))) if n else [])(len(s.get("gapAsk") or "")))],
    # wbdtips: the cards and the warning strip are beats
    "wbdtips": [],
    # ---- ep140 (January baby budget in Claude Sheets: one prompt, formulas, red if over, a nightly line): bshq, bshask, bshgrid, bshnight, bshtips ----
    # bshq: rows, the red flash, the pie and the stamp are beats (entrances)
    "bshq": [],
    # bshask: each prompt line types at its beat (itemAt 0.5, 0.45; min(1.6, 0.045 * length) s)
    "bshask": [M("typing", "lines", lambda s, L: [(a, a + min(1.6, 0.045 * len(text_of(x))), len(text_of(x)))
                                                  for a, x in zip(_item_ats(s, L, "lines", 0.5, 0.45), items(s, "lines"))])],
    # bshgrid: the formula types into the fx bar at formulaAt (L * 0.45, at most L - 1.2; min(1.6, 0.045 * length) s); the pie's
    # slices draw in turn from pieAt + 0.2 (pieAt L * 0.75, at most L - 1.0; 0.25 s each)
    "bshgrid": [M("typing", "formula", lambda s, L: (lambda a, n: [(a, a + min(1.6, 0.045 * n), n)] if n else [])(
                    min(L - 1.2, num(s, "formulaAt", L * 0.45)), len(s.get("formula") or ""))),
                M("draw", "pie", lambda s, L: (lambda p: [(p + 0.2 + 0.25 * i, p + 0.45 + 0.25 * i) for i in range(len(items(s, "rows")))])(
                    min(L - 1.0, num(s, "pieAt", L * 0.75))))],
    # bshnight: the ask types at askAt + 0.3 (askAt 0.5; min(1.6, 0.045 * length) s); stars twinkle (idle)
    "bshnight": [M("typing", "ask", lambda s, L: (lambda a, n: (a, a + min(1.6, 0.045 * n), n))(num(s, "askAt", 0.5) + 0.3, len(s.get("ask") or "")))],
    # bshtips: cards and the warning strip are beats
    "bshtips": [],
    # ---- ep139 (night shift set up from one chat: Claude app + the phone's own apps): phxq, phxapps, phxalarm, phxcards, phxtips ----
    # phxq: the notification cards, the bubble, the moon and the stamp are beats
    "phxq": [],
    # phxapps: each tile's link to the hub draws at its beat + 0.1 s for 0.3 s (itemAt 0.5, 0.45)
    "phxapps": [M("draw", "links", lambda s, L: [(a + 0.1, a + 0.4) for a in _item_ats(s, L, "apps", 0.5, 0.45)])],
    # phxalarm: each prompt line types at its beat (itemAt 0.5, 0.5; min(1.4, 0.045 * length) s); the bell rings for 1.2 s from
    # alarmAt + 0.4 (alarmAt = send + 0.5, send = last line's end + 0.3)
    "phxalarm": [M("typing", "lines", lambda s, L: [(a, a + min(1.4, 0.045 * len(text_of(x))), len(text_of(x)))
                                                    for a, x in zip(_item_ats(s, L, "lines", 0.5, 0.5), items(s, "lines"))]),
                 M("ring", "bell", lambda s, L: (lambda a: (a + 0.4, a + 1.6, 1.0))(_phx_alarm_at(s, L)))],
    # phxcards: the draft lines type in turn from msg.at + 0.7 (msg.at default L * 0.45), min(1.4, 0.045 * length) + 0.05 s each
    "phxcards": [M("typing", "msg", _phx_msg_typing)],
    # phxtips: the gear turns as an idle loop; tiles and path lines are beats
    "phxtips": [],
    # ---- ep138 (Christmas leftovers: photo + web search -> a 3-day menu with official sources): tiraq, tirasnap, tiraask, tiramenu, tirarules ----
    # tiraq: the food icons drop onto the table strip (0.2 s + 0.15 s each, 0.4 s bounce); rows and chips are beats
    "tiraq": [M("drop", "foods", lambda s, L: [(0.2 + 0.15 * i, 0.6 + 0.15 * i) for i in range(len(items(s, "foods")))])],
    # tirasnap: the toggle knob slides at toggleAt (L * 0.55); the flash and the path chips are beats
    "tirasnap": [],
    # tiraask: each prompt line types at its beat (itemAt 0.6, 0.6; min(1.4, 0.045 * length) s)
    "tiraask": [M("typing", "lines", lambda s, L: [(a, a + min(1.4, 0.045 * len(text_of(x))), len(text_of(x)))
                                                   for a, x in zip(_item_ats(s, L, "lines", 0.6, 0.6), items(s, "lines"))])],
    # tiramenu: each day row's highlight sweeps in at its beat (itemAt 0.5, 0.45; 0.45 s)
    "tiramenu": [M("fill", "rows", lambda s, L: [(a, a + 0.45) for a in _item_ats(s, L, "days", 0.5, 0.45)])],
    # tirarules: each tile animates at its beat (itemAt 0.5, 0.7) for 1.2 s: a clock hand sweeps, a calendar counts 1 to 4,
    # a thermometer fills
    "tirarules": [M("clock", "hand", lambda s, L: [(a, a + 1.2, 0.8) for a, x in zip(_item_ats(s, L, "rules", 0.5, 0.7), items(s, "rules"))
                                                   if isinstance(x, dict) and x.get("kind") == "clock"]),
                  M("countup", "cal", lambda s, L: [(a, a + 1.2, 4) for a, x in zip(_item_ats(s, L, "rules", 0.5, 0.7), items(s, "rules"))
                                                    if isinstance(x, dict) and x.get("kind") == "cal"]),
                  M("fill", "temp", lambda s, L: [(a, a + 1.2) for a, x in zip(_item_ats(s, L, "rules", 0.5, 0.7), items(s, "rules"))
                                                  if isinstance(x, dict) and x.get("kind") == "temp"])],
    # ---- ep213 (Dad Lesson #13, crossed eyes): eyeq, crossnap, eyelearn, foldpeek, whycheck, eyealarm, eyerefs, peekcard ----
    # eye crossings, blinks, bobbing "?"s, glows and swings are idle loops (no sound)
    "eyeq": [],
    "crossnap": [],
    # eyelearn: the month ruler fills until the last step's beat (10581)
    "eyelearn": [M("fill", "ruler", lambda s, L: (0.4, 0.4 + max(0.6, max(_item_ats(s, L, "steps", 0.8, 0.6) or [0]) - 0.4)))],
    "foldpeek": [],
    # whycheck: the hourglass sand drains until the last row's beat (10649)
    "whycheck": [M("drain", "sand", lambda s, L: (0.3, 0.3 + max(0.5, max(_item_ats(s, L, "rows", 0.8, 0.6) or [0]))))],
    "eyealarm": [],
    "eyerefs": [],
    "peekcard": [],
    # ---- ep214 (Dad Lesson #14, bunbunan / soft spot): spotq, chestnap, skullmap, pulsefeel, spotclose, domealarm, bonnetrefs, palmcard ----
    # heartbeats, the hesitant hand, bobbing "?"s, breathing, swings and blinks are idle loops (no sound)
    "spotq": [],
    # chestnap: three z's float up from 0.6 s, every 1.8 s (BUILD.chestnap)
    "chestnap": [M("float", "zzz", lambda s, L: _loop(0.6, L, 1.8))],
    "skullmap": [],
    # pulsefeel: the heartbeat line redraws with the heart all scene long: an idle loop like the beats (no sound)
    "pulsefeel": [],
    # spotclose: the month ruler fills from 0.4 s until 0.6 s after the last card's beat (BUILD.spotclose)
    "spotclose": [M("fill", "ruler", lambda s, L: (0.4, 0.4 + max(0.8, max(_item_ats(s, L, "cards", 0.8, 0.6) or [0]) + 0.6 - 0.4)))],
    "domealarm": [],
    "bonnetrefs": [],
    "palmcard": [],
    # ---- ep215 (Dad Lesson #15, hinga ni baby): breathq, cribwatch, pausewave, noisecheck, calmcheck, lungalarm, mobilerefs, breathcard ----
    # breathing bellies, bobbing "?"s, the phone light, bubbles, swings and blinks are idle loops (no sound)
    "breathq": [],
    "cribwatch": [],
    # pausewave: the stopwatch sweeps through the flat pause, from the first row's beat for 5 s (BUILD.pausewave)
    "pausewave": [M("timer", "watch", lambda s, L: (lambda a: (a, min(L, a + 5), 1.0))((_item_ats(s, L, "rows", 0.8, 0.6) or [0.8])[0]))],
    "noisecheck": [],
    "calmcheck": [],
    "lungalarm": [],
    "mobilerefs": [],
    # breathcard: soft breath puffs float up from 1.2 s, every 2 s (BUILD.breathcard)
    "breathcard": [M("float", "puff", lambda s, L: _loop(1.2, L, 2.0))],
    # ---- ep216 (Dad Lesson #16, flat head / unan na may butas): flatq, crownpat, platemap, pillowx, turnweek, tiltflag, quiltrefs, cuddlecard ----
    # wobbling pillows, bobbing "?"s, rocking, pats, glows, swaps, sways and pulses are idle loops (no sound)
    "flatq": [],
    "crownpat": [],
    # platemap: the skull seams draw in over 0.8 s from the first row's beat (BUILD.platemap)
    "platemap": [M("draw", "seam", lambda s, L: (lambda a: (a, min(L, a + 0.8)))((_item_ats(s, L, "rows", 0.8, 0.6) or [0.8])[0]))],
    # pillowx: the red X draws across the pillow 0.5 s before the stamp, for 0.4 s (BUILD.pillowx)
    "pillowx": [M("draw", "xmark", lambda s, L: (lambda a: (max(0, a - 0.5), max(0, a - 0.1)))(num(s, "stampAt", L * 0.3)))],
    "turnweek": [],
    "tiltflag": [],
    "quiltrefs": [],
    # cuddlecard: hearts float up from 1.2 s, every 1.6 s (BUILD.cuddlecard)
    "cuddlecard": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #17 (ep217, Myth or fact? masasanay sa karga): sabinila, downup, crymeter, bigverdict, cribbreak, crytalk, verdictrefs, lolahug ----
    # swaying, tears, bobbing hearts, breathing and pulses are idle loops (no sound)
    "sabinila": [],
    "downup": [],
    # crymeter: the crying meter drains over 1.2 s from dropAt (BUILD.crymeter)
    "crymeter": [M("drain", "meter", lambda s, L: (lambda a: (a, min(L, a + 1.2)))(num(s, "dropAt", L * 0.4)))],
    # bigverdict: MYTH and FACT take turns lighting up every 0.5 s until the stamp (BUILD.bigverdict)
    "bigverdict": [M("timer", "options", lambda s, L: _loop(0.5, num(s, "stampAt", L * 0.5) - 0.3, 0.5))],
    "cribbreak": [],
    "crytalk": [],
    "verdictrefs": [],
    # lolahug: hearts float up from 1.2 s, every 1.6 s (BUILD.lolahug)
    "lolahug": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #18 (ep218, Myth or fact? sipon 'pag tag-ulan): ulanq, rainpane, dropscope, splashstamp, sinksuds, umbreltier, puddlerefs, payongcard ----
    # falling rain, drips, swings, bubbles, bobbing icons and ripples are idle loops (no sound)
    "ulanq": [],
    "rainpane": [],
    "dropscope": [],
    # splashstamp: MYTH and FACT take turns swinging every 0.5 s until the stamp (BUILD.splashstamp)
    "splashstamp": [M("timer", "options", lambda s, L: _loop(0.5, num(s, "stampAt", L * 0.5) - 0.3, 0.5))],
    # sinksuds: soap bubbles float up from 0.8 s, every 1.4 s (BUILD.sinksuds)
    "sinksuds": [M("float", "bubble", lambda s, L: _loop(0.8, L, 1.4))],
    "umbreltier": [],
    "puddlerefs": [],
    "payongcard": [],
    # ---- Dad Lesson #19 (ep219, butlig sa mukha: milia vs baby acne): bumpcount, mirrorpeek, twinbumps, bumpclock, dodont, skinladder, soaprefs, kisscard ----
    # pulsing bumps, bobbing icons, rocking, zoom rings, steam, ripples and rising bubbles are idle loops (no sound)
    "bumpcount": [],
    "mirrorpeek": [],
    "twinbumps": [],
    # bumpclock: each bar grows over 0.9 s from its own beat (BUILD.bumpclock)
    "bumpclock": [M("fill", "bar", lambda s, L: [(a, min(L, a + 0.9)) for a in _item_ats(s, L, "bars", 0.8, 0.6)])],
    # dodont: a red X draws over each "don't" icon 0.3 s after its row, for 0.35 s (BUILD.dodont)
    "dodont": [M("draw", "xmark", lambda s, L: [(a + 0.3, min(L, a + 0.65)) for a in _item_ats(s, L, "donts", 0.8, 0.6)])],
    "skinladder": [],
    "soaprefs": [],
    # kisscard: hearts float up from 1.2 s, every 1.6 s (BUILD.kisscard)
    "kisscard": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #20 (ep220, cradle cap): flakepov, towelhair, capnamed, softbrush, nopickx, hairgrow, capflags, combrefs, brushcard ----
    # flakepov: the finger slides in toward the flakes from 0.6 s for 1.0 s (BUILD.flakepov); flakes shimmering is an idle loop
    "flakepov": [M("scroll", "finger", lambda s, L: [(0.6, min(L, 1.6))])],
    # towelhair: the towel rubbing, the zoom ring and the bobbing "?" are idle loops (no sound)
    "towelhair": [],
    # capnamed: a strike draws through each "not" chip 0.3 s after it lands, for 0.35 s (BUILD.capnamed)
    "capnamed": [M("draw", "strike", lambda s, L: [(a + 0.3, min(L, a + 0.65)) for a in _item_ats(s, L, "nots", 0.8, 0.6)])],
    # softbrush: icons bob, drip, stroke and bubble as idle loops (no sound)
    "softbrush": [],
    # nopickx: a red X draws over each icon 0.3 s after its row, for 0.35 s (BUILD.nopickx)
    "nopickx": [M("draw", "xmark", lambda s, L: [(a + 0.3, min(L, a + 0.65)) for a in _item_ats(s, L, "donts", 0.8, 0.6)])],
    # hairgrow: each head's hair grows over 0.8 s from its beat (BUILD.hairgrow)
    "hairgrow": [M("fill", "hair", lambda s, L: [(a, min(L, a + 0.8)) for a in _item_ats(s, L, "stages", 0.6, 0.6)])],
    "capflags": [],
    "combrefs": [],
    # brushcard: sparkles float up from 1.2 s, every 1.6 s (BUILD.brushcard); the brush stroke is an idle loop
    "brushcard": [M("float", "sparkle", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #21 (ep221, Myth or fact? andador para maglakad): andq, walkwhy, walkcheck, walkhazard, walkstamp, walkswap, walktier, wheelrefs, walkcard ----
    # andq: the walker rolling side to side, lola's cheering arm and the swinging tags are idle loops (no sound)
    "andq": [],
    # walkwhy: the ruler bob and the speed lines are idle loops (no sound)
    "walkwhy": [],
    # walkcheck: the stopwatch hand spins from 0.6 s to the end of the scene (BUILD.walkcheck)
    "walkcheck": [M("clock", "stopwatch", lambda s, L: [(0.6, L)])],
    # walkhazard: the tile icons wobble, flicker and ripple as idle loops (no sound)
    "walkhazard": [],
    # walkstamp: the MYTH / FACT cart rolls left or right every 0.5 s until the stamp (BUILD.walkstamp)
    "walkstamp": [M("timer", "options", lambda s, L: _loop(0.5, num(s, "stampAt", L * 0.5) - 0.3, 0.5))],
    # walkswap: the walker drops into the bin at warnAt over 0.5 s (BUILD.walkswap)
    "walkswap": [M("drop", "walker", lambda s, L: [(num(s, "warnAt", L * 0.2), min(L, num(s, "warnAt", L * 0.2) + 0.5))])],
    "walktier": [],
    "wheelrefs": [],
    # walkcard: hearts float up from 1.2 s, every 1.6 s (BUILD.walkcard); the baby's bounce is an idle loop
    "walkcard": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #22 (ep222, newborn jaundice / paninilaw): tintq, lolawindow, bilidown, lightlook, sunnope, feedclock, tintflags, lamprefs, glowcard ----
    # tintq: the baby's face tints yellow from 0.5 s over 1.6 s (BUILD.tintq); the sun-glow pulse is an idle loop
    "tintq": [M("fill", "tint", lambda s, L: [(0.5, min(L, 2.1))])],
    # lolawindow: the sun rays, lola's pointing arm and the dad's sway are idle loops (no sound)
    "lolawindow": [],
    # bilidown: the yellow tint slides down to each zone over 0.6 s from its beat (BUILD.bilidown)
    "bilidown": [M("fill", "tint", lambda s, L: [(a, min(L, a + 0.6)) for a in _item_ats(s, L, "zones", 0.8, 0.6)])],
    # lightlook: the icons glow, blink and press as idle loops (no sound)
    "lightlook": [],
    # sunnope: a red X draws over the window at xAt for 0.4 s (BUILD.sunnope)
    "sunnope": [M("draw", "xmark", lambda s, L: [(num(s, "xAt", L * 0.4), min(L, num(s, "xAt", L * 0.4) + 0.4))])],
    # feedclock: twelve milk drops fill the clock rim from 0.6 s, one every 0.15 s (BUILD.feedclock)
    "feedclock": [M("countup", "drops", lambda s, L: [(0.6, min(L, 2.4))])],
    "tintflags": [],
    "lamprefs": [],
    # glowcard: hearts float up from 1.2 s, every 1.6 s (BUILD.glowcard); the bottle tilt is an idle loop
    "glowcard": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #23 (ep223, blocked tear duct / luha at muta): tearq, mutamorn, ductmap, cottonsteps, swabmaybe, ductyear, eyetiers, tissuerefs, eyecard ----
    # tearq: the rolling tear and the glow are idle loops; the crust is a plain fade (no sound)
    "tearq": [],
    # mutamorn: the slow sunrise, the dad's sway and the rolling tear are idle loops (no sound)
    "mutamorn": [],
    # ductmap: the tear duct fills blue from 0.6 s over 1.2 s (BUILD.ductmap); the spilling tears are an idle loop
    "ductmap": [M("fill", "duct", lambda s, L: [(0.6, min(L, 1.8))])],
    # cottonsteps: bubbles, steam, the dipping and wiping cotton are idle loops (no sound)
    "cottonsteps": [],
    # swabmaybe: each rule's check mark draws for 0.3 s from 0.3 s after its beat (BUILD.swabmaybe); the swab press is an idle loop
    "swabmaybe": [M("draw", "check", lambda s, L: [(a + 0.3, min(L, a + 0.6)) for a in _item_ats(s, L, "rules", 1.2, 0.7)])],
    # ductyear: twelve month segments fill from 0.6 s, one every 0.15 s (BUILD.ductyear)
    "ductyear": [M("countup", "months", lambda s, L: [(0.6, min(L, 2.4), 12)])],
    "eyetiers": [],
    "tissuerefs": [],
    # eyecard: hearts float up from 1.2 s, every 1.6 s (BUILD.eyecard); the cotton dab is an idle loop
    "eyecard": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #30 (ep230, Myth or fact? bawal halikan si baby): halikq, halikwhy, halikcheck, halikheal, halikstamp, halikdo, haliktier, halikrefs, halikcard ----
    # halikq: the parol swings, the kiss marks bob, the gift tags swing: idle loops (no sound)
    "halikq": [],
    # halikwhy: the visitors lean in by turns and the newborn breathes: idle loops (no sound)
    "halikwhy": [],
    # halikcheck: the virus dots drift in the inset (idle loop, no sound)
    "halikcheck": [],
    # halikheal: the red 'nakakahawa' bar fills across the three stages from fillAt over 1.6 s (BUILD.halikheal)
    "halikheal": [M("fill", "bar", lambda s, L: (num(s, "fillAt", L * 0.3), num(s, "fillAt", L * 0.3) + 1.6))],
    # halikstamp: the MYTH / FACT gift boxes shake in turn every 0.5 s until the stamp (BUILD.halikstamp)
    "halikstamp": [M("timer", "boxes", lambda s, L: _loop(0.5, num(s, "stampAt", L * 0.5) - 0.3, 0.5))],
    # halikdo: the flying-kiss heart floats over from 1.0 s, every 1.6 s (BUILD.halikdo); the row icons are idle loops
    "halikdo": [M("float", "heart", lambda s, L: _loop(1.0, L, 1.6))],
    "haliktier": [],
    "halikrefs": [],
    # halikcard: hearts and stars float up from 1.2 s, every 1.6 s (BUILD.halikcard)
    "halikcard": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #27 (ep227, Myth or fact? dalawang language kay baby): wikaq, wikawhy, wikacheck, wikawords, wikastamp, wikatalk, wikatier, wikarefs, wikacard ----
    # wikaq: the two speech bubbles bob, the baby looks side to side, the tags wobble: idle loops (no sound)
    "wikaq": [],
    # wikawhy: the spinning question mark, the sweat drop and the hourglass flip are idle loops (no sound)
    "wikawhy": [],
    # wikacheck: the word chips bob in the jar (idle loop, no sound)
    "wikacheck": [],
    # wikawords: the three jars fill and the numbers count up from countAt over 1.2 s (BUILD.wikawords); steps = the total
    "wikawords": [M("fill", "jars", lambda s, L: (num(s, "countAt", L * 0.35), num(s, "countAt", L * 0.35) + 1.2)),
                  M("countup", "words", lambda s, L: (num(s, "countAt", L * 0.35), num(s, "countAt", L * 0.35) + 1.2, sum(p.get("n", 0) for p in items(s, "pair") if isinstance(p, dict)) or 1))],
    # wikastamp: the MYTH / FACT bubbles bob in turn every 0.5 s until the stamp (BUILD.wikastamp)
    "wikastamp": [M("timer", "options", lambda s, L: _loop(0.5, num(s, "stampAt", L * 0.5) - 0.3, 0.5))],
    # wikatalk: music notes float up from 1.0 s, every 1.6 s (BUILD.wikatalk); the page flip and row icons are idle loops
    "wikatalk": [M("float", "note", lambda s, L: _loop(1.0, L, 1.6))],
    "wikatier": [],
    "wikarefs": [],
    # wikacard: hearts and letter bubbles float up from 1.2 s, every 1.6 s (BUILD.wikacard)
    "wikacard": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #24 (ep224, Myth or fact? bigkis para sa pusod): bigkisq, pusodwhy, holecheck, closeyears, bandstamp, letbe, bulgetier, sashrefs, pusodcard ----
    # bigkisq: the band's flutter, lola's wrapping arm and the swinging tags are idle loops (no sound)
    "bigkisq": [],
    # pusodwhy: the bump swelling and the dad's heart thump are idle loops (no sound)
    "pusodwhy": [],
    # holecheck: the bump pushing through the gap is an idle loop (no sound)
    "holecheck": [],
    # closeyears: the percent counts up from countAt over 1.2 s in pct steps (BUILD.closeyears); the baby walks the track over the same 1.2 s
    "closeyears": [M("countup", "pct", lambda s, L: (num(s, "countAt", L * 0.4), num(s, "countAt", L * 0.4) + 1.2, s.get("pct", 90)))],
    # bandstamp: the MYTH / FACT tags swing in turn every 0.5 s until the stamp (BUILD.bandstamp)
    "bandstamp": [M("timer", "options", lambda s, L: _loop(0.5, num(s, "stampAt", L * 0.5) - 0.3, 0.5))],
    # letbe: the sleeping baby's breathing and the row icons are idle loops (no sound)
    "letbe": [],
    "bulgetier": [],
    "sashrefs": [],
    # pusodcard: hearts float up from 1.2 s, every 1.6 s (BUILD.pusodcard); the cuddle sway is an idle loop
    "pusodcard": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #31 (ep231, puti sa dila / milk tongue vs oral thrush): dilaq, dilapov, dilavs, dilawipe, dilawhy, dilamom, dilatiers, dilarefs, dilacard ----
    # dilaq: the two choice tags drop in at 0.6 and 0.9 s; the dashed leader draws from 0.4 s for 0.3 s (BUILD.dilaq)
    "dilaq": [M("drop", "opt", lambda s, L: [(0.6, 0.6), (0.9, 0.9)]),
              M("draw", "leader", lambda s, L: [(0.4, min(L, 0.7))])],
    # dilapov: the dashed leader draws for 0.35 s at chipAt (BUILD.dilapov); the dad's sway and the inset bob are idle loops
    "dilapov": [M("draw", "leader", lambda s, L: [(num(s, "chipAt", L * 0.45), min(L, num(s, "chipAt", L * 0.45) + 0.35))])],
    # dilavs: on the thrush card seven white spots drop in from 0.4 s after the card, 0.15 s apart (BUILD.dilavs, itemAt lead 0.5, share 0.5)
    "dilavs": [M("drop", "spot", lambda s, L: [(a + 0.4 + k * 0.15,) * 2 for a, c in _beats(s, L, "cards", 0.5, 0.5) if c.get("kind") == "thrush" for k in range(7)])],
    # dilawipe: the wipe streak draws for 0.9 s at left.at and at right.at (BUILD.dilawipe)
    "dilawipe": [M("draw", "wipe", lambda s, L: [(a, min(L, a + 0.9)) for a in (num(s.get("left") or {}, "at", L * 0.2), num(s.get("right") or {}, "at", L * 0.5))])],
    # dilawhy: seven baby faces drop in from 0.4 s, 0.12 s apart; the ring draws for 0.4 s at ringAt (BUILD.dilawhy)
    "dilawhy": [M("drop", "baby", lambda s, L: [(0.4 + k * 0.12,) * 2 for k in range(7)]),
                M("draw", "ring", lambda s, L: [(num(s, "ringAt", 1.4), min(L, num(s, "ringAt", 1.4) + 0.4))])],
    # dilamom: the swap arrows draw from 0.8 to 1.3 s (BUILD.dilamom); the turn, sway and sparkles are idle loops
    "dilamom": [M("draw", "swap", lambda s, L: [(0.8, min(L, 1.3))])],
    "dilatiers": [],
    "dilarefs": [],
    # dilacard: hearts float up from 1.2 s, every 1.6 s (BUILD.dilacard); the sway is an idle loop
    "dilacard": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #55 (ep255, bedtime routine and drowsy-not-asleep): heleq, helepov, helenorm, helesteps, helesame, heledrowsy, helesafe, heletier, helerefs, helecard ----
    # heleq: the stars twinkle and the "!" marks bob: idle loops (no sound)
    "heleq": [],
    # helepov: the dad sways (idle) and the second panel lands at twoAt (a beat carries the sound)
    "helepov": [],
    # helenorm: the sleep line draws itself from 0.5 s to 2.3 s (BUILD.helenorm); the z floats as an idle loop
    "helenorm": [M("draw", "line", lambda s, L: (0.5, min(L, 2.3)))],
    # helesteps: the step cards land on their beats (beats carry the sound)
    "helesteps": [],
    # helesame: the timer ring fills from 0.8 s to 2.6 s (BUILD.helesame); the night cards flip in at 0.3, 0.55, 0.8 s
    "helesame": [M("fill", "ring", lambda s, L: (0.8, min(L, 2.6))), M("drop", "cards", lambda s, L: [(0.3 + k * 0.25, 0.3 + k * 0.25) for k in range(3)])],
    # heledrowsy: the needle swings from gising to antok from 0.5 s to 1.7 s (BUILD.heledrowsy)
    "heledrowsy": [M("fill", "needle", lambda s, L: (0.5, min(L, 1.7)))],
    # helesafe: z's float up from 0.8 s, every 1.6 s (BUILD.helesafe); rows land on beats
    "helesafe": [M("float", "z", lambda s, L: _loop(0.8, L, 1.6))],
    # heletier: the rows land on beats; their icons bob and the heart pulses as idle loops
    "heletier": [],
    # helerefs: the cards land on beats; the badges bob as an idle loop
    "helerefs": [],
    # helecard: the stars twinkle and the lamp glows: idle loops
    "helecard": [],
    # ---- Dad Lesson #53 (ep253, mouthing and small objects): subq, subpov, subwhy, subbawal, subrules, subbatt, subtier, subrefs, subcard ----
    # subq: the coin glints and the "?" bubble twinkles, the block bobs: idle loops (no sound)
    "subq": [],
    # subpov: the thought bubble bobs and the remote glints: idle loops
    "subpov": [],
    # subwhy: the marble rolls to the straw from 0.5 s to 1.5 s and stops (BUILD.subwhy)
    "subwhy": [M("draw", "arrow", lambda s, L: (0.5, min(L, 1.5)))],
    # subbawal: the tiles and their X marks land on the item beats (beats carry the sound)
    "subbawal": [],
    # subrules: the rows and their marks land on the item beats (beats carry the sound)
    "subrules": [],
    # subbatt: the clock hand sweeps round from 0.5 s to 2.1 s (BUILD.subbatt); devices pop on beats
    "subbatt": [M("clock", "hand", lambda s, L: (0.5, min(L, 2.1)))],
    # subtier: the rows land on beats; their icons bob as an idle loop
    "subtier": [],
    # subrefs: the cards land on beats; the badges bob as an idle loop
    "subrefs": [],
    # subcard: the parents bob and hearts float up: idle loops
    "subcard": [],
    # ---- Dad Lesson #52 (ep252, gagging vs choking): blnq, blnpov, blnvs, blnwhy, blnseat, blncut, blnready, blntier, blnrefs, blncard ----
    # blnq: the sound arcs and the "?" bubble twinkle and the spoon bobs: idle loops (no sound)
    "blnq": [],
    # blnpov: the thought bubble bobs: an idle loop
    "blnpov": [],
    # blnvs: the cards and their lines land on beats; the gag card's sound arcs pulse as an idle loop (no sound)
    "blnvs": [],
    # blnwhy: the food blob bounces off the shield from 0.5 s to 1.7 s (BUILD.blnwhy)
    "blnwhy": [M("draw", "arrow", lambda s, L: (0.5, min(L, 1.7)))],
    # blnseat: the rows and their marks land on the item beats (beats carry the sound)
    "blnseat": [],
    # blncut: the knife slides across the grape from 0.5 s to 1.1 s, then the quarters spring apart (BUILD.blncut); X marks on beats
    "blncut": [M("draw", "arrow", lambda s, L: (0.5, min(L, 1.45)))],
    # blnready: the first-aid kit's lid pops up from 0.4 s to 1.2 s (BUILD.blnready); the sparkle is an idle loop
    "blnready": [M("draw", "arrow", lambda s, L: (0.4, min(L, 1.2)))],
    "blntier": [],
    "blnrefs": [],
    # blncard: hearts float up from 1.2 s, every 1.6 s (BUILD.blncard)
    "blncard": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #50 (ep250, brushing baby's first teeth): ngpq, ngppov, ngpgum, ngpstart, ngpsmear, ngpday, ngpbote, ngptier, ngprefs, ngpcard ----
    # ngpq: the tooth sparkles and the brush and tube bob: idle loops (no sound)
    "ngpq": [],
    # ngppov: the thought bubble bobs: an idle loop
    "ngppov": [],
    # ngpgum: the cloth wipes side to side from 0.5 s to 1.7 s (BUILD.ngpgum)
    "ngpgum": [M("draw", "arrow", lambda s, L: (0.5, min(L, 1.7)))],
    # ngpstart: the tooth rises out of the gum from 0.4 s to 1.2 s (BUILD.ngpstart); the sparkle is an idle loop
    "ngpstart": [M("draw", "arrow", lambda s, L: (0.4, min(L, 1.2)))],
    # ngpsmear: the magnifier slides in from 0.5 s to 1.1 s (BUILD.ngpsmear); pills carry their own beats
    "ngpsmear": [M("draw", "arrow", lambda s, L: (0.5, min(L, 1.1)))],
    # ngpday: the toothbrush wiggles beside her cheek from 0.8 s, every 1.2 s (BUILD.ngpday)
    "ngpday": [M("float", "brush", lambda s, L: _loop(0.8, L, 1.2))],
    # ngpbote: the rows and their marks land on the item beats (beats carry the sound)
    "ngpbote": [],
    "ngptier": [],
    "ngprefs": [],
    # ngpcard: hearts float up from 1.2 s, every 1.6 s (BUILD.ngpcard)
    "ngpcard": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #49 (ep249, asleep in a duyan, swing or car seat): duaq, duapov, duawhy, duaflat, duanot, duamove, duatier, duarefs, duacard ----
    # duaq: the duyan swings and z's float: idle loops (no sound)
    "duaq": [],
    # duapov: the thought bubble bobs: an idle loop
    "duapov": [],
    # duawhy: her head droops and the straw kinks from 0.4 s to 1.4 s (BUILD.duawhy)
    "duawhy": [M("draw", "arrow", lambda s, L: (0.4, min(L, 1.4)))],
    # duaflat: the cards and their marks land on the spot beats (beats carry the sound)
    "duaflat": [],
    # duanot: the cards and their badges land on the item beats (beats carry the sound)
    "duanot": [],
    # duamove: the dotted path draws itself from 0.4 s to 1.4 s (BUILD.duamove); the z is an idle loop
    "duamove": [M("draw", "arrow", lambda s, L: (0.4, min(L, 1.4)))],
    "duatier": [],
    "duarefs": [],
    # duacard: hearts float up from 1.2 s, every 1.6 s (BUILD.duacard)
    "duacard": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #47 (ep247, falls from the bed): hlgq, hlgpov, hlgwhy, hlgnever, hlgdo, hlgafter, hlgtier, hlgrefs, hlgcard ----
    # hlgq: her legs kick and the edge arrow wobbles: idle loops (no sound)
    "hlgq": [],
    # hlgpov: the thought bubble bobs: an idle loop
    "hlgpov": [],
    # hlgwhy: the dotted arrow draws itself from 0.4 s to 1.4 s (BUILD.hlgwhy); the kicks are an idle loop
    "hlgwhy": [M("draw", "arrow", lambda s, L: (0.4, min(L, 1.4)))],
    # hlgnever: the cards and their X stamps land on the spot beats (beats carry the sound)
    "hlgnever": [],
    # hlgdo: the rows and parts light on the row beats (beats carry the sound)
    "hlgdo": [],
    # hlgafter: the clock hand ticks forward once a second from 0.6 s to the end (BUILD.hlgafter)
    "hlgafter": [M("clock", "clock", lambda s, L: (0.6, max(0.6, L)))],
    "hlgtier": [],
    "hlgrefs": [],
    # hlgcard: hearts float up from 1.2 s, every 1.6 s (BUILD.hlgcard)
    "hlgcard": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #46 (ep246, car seat rules): kstq, kstpov, kstarms, kstrear, kstfit, kstride, ksttier, kstrefs, kstcard ----
    # kstq: the taxi's wheels spin and the road dashes slide: idle loops (no sound)
    "kstq": [],
    # kstpov: street lights slide past the window and the taxi rocks: idle loops (no sound)
    "kstpov": [],
    # kstarms: the stat counts up from statAt for 0.9 s in 8 steps (BUILD.kstarms); the X and check land on beats
    "kstarms": [M("countup", "stat", lambda s, L: (num(s, "statAt", L * 0.6), num(s, "statAt", L * 0.6) + 0.9, 8))],
    # kstrear: the rows and car spots light on the row beats (beats carry the sound)
    "kstrear": [],
    # kstfit: the cards tick on the row beats; the fingers' pinch is an idle loop
    "kstfit": [],
    # kstride: the dotted road draws itself from 0.3 s to 1.5 s (BUILD.kstride); the car bobs: an idle loop
    "kstride": [M("draw", "road", lambda s, L: (0.3, min(L, 1.5)))],
    "ksttier": [],
    "kstrefs": [],
    # kstcard: hearts float up from 1.2 s, every 1.6 s (BUILD.kstcard)
    "kstcard": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #44 (ep244, diaper rash): dprq, dprpov, dprwhy, dprsteps, dprskip, dprtier, dprrefs, dprcard ----
    # dprq: the patches glow and the baby kicks: idle loops (no sound)
    "dprq": [],
    # dprpov: the powder bottle shakes out puffs from 0.9 s, every 1.4 s (BUILD.dprpov)
    "dprpov": [M("float", "puff", lambda s, L: _loop(0.9, L, 1.4))],
    # dprwhy: the cause tiles pop with their rows (row beats carry the sound); the diaper bobs: an idle loop
    "dprwhy": [],
    # dprsteps: the rail draws itself down from 0.3 s to 1.5 s (BUILD.dprsteps)
    "dprsteps": [M("draw", "rail", lambda s, L: (0.3, min(L, 1.5)))],
    # dprskip: the cards and X stamps land on the row beats (beats carry the sound)
    "dprskip": [],
    "dprtier": [],
    "dprrefs": [],
    # dprcard: hearts float up from 1.2 s, every 1.6 s (BUILD.dprcard)
    "dprcard": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #43 (ep243, starting solids / signs of readiness): sldq, sldpov, sldage, sldsigns, sldvs, sldfirst, sldtier, sldrefs, sldcard ----
    # sldq: the spoon sways and the steam curls: idle loops (no sound)
    "sldq": [],
    # sldpov: lola's spoon wags: an idle loop (no sound)
    "sldpov": [],
    # sldage: the marker slides along the track from 0.6 s to 3.6 s (BUILD.sldage)
    "sldage": [M("fill", "track", lambda s, L: (0.6, min(L, 3.6)))],
    # sldsigns: the three panels pop with their rows (row beats carry the sound); the panels bob: idle loops
    "sldsigns": [],
    # sldvs: the fist chews and the spoon bobs: idle loops (no sound)
    "sldvs": [],
    # sldfirst: the spoon comes in from 0.6 s, every 2.4 s, and the puree bounces back out 0.9 s later (BUILD.sldfirst)
    "sldfirst": [M("drop", "spoon", lambda s, L: [(a + 0.9,) * 2 for a in [0.6 + k * 2.4 for k in range(40)] if a < L - 0.3])],
    "sldtier": [],
    "sldrefs": [],
    # sldcard: hearts float up from 1.2 s, every 1.6 s (BUILD.sldcard)
    "sldcard": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #41 (ep241, birthmarks / Mongolian spot o pasa): balq, balpov, balname, balvs, balyear, balother, baltier, balrefs, balcard ----
    # balq: the magnifier sways and the spot glows: idle loops (no sound)
    "balq": [],
    # balpov: lola's pointing hand wags and the baby's legs kick: idle loops (no sound)
    "balpov": [],
    # balname: six pigment dots pop into the deep skin layer from 1.0 s, every 0.15 s (BUILD.balname)
    "balname": [M("drop", "dots", lambda s, L: [(1.0 + k * 0.15,) * 2 for k in range(6)])],
    # balvs: the bruise's colour cycles and the calendar sways: idle loops (no sound)
    "balvs": [],
    # balyear: the marker slides along the track and the spots fade from 0.6 s to 3.6 s (BUILD.balyear)
    "balyear": [M("fill", "track", lambda s, L: (0.6, min(L, 3.6)))],
    # balother: the forehead patches glow as her face scrunches: an idle loop (no sound)
    "balother": [],
    "baltier": [],
    "balrefs": [],
    # balcard: hearts float up from 1.2 s, every 1.6 s (BUILD.balcard)
    "balcard": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #40 (ep240, cluster feeding / dede nang dede): cluq, clupov, cluwhat, clumilk, clusign, cluhelp, clutier, clurefs, clucard ----
    # cluq: the clock's minute hand turns from 0.6 s, a step every 0.8 s (BUILD.cluq); the baby's mouth and the stars are idle loops
    "cluq": [M("clock", "hand", lambda s, L: _loop(0.6, L, 0.8))],
    # clupov: the moon glows, the sweat drop slides, the mom rocks: idle loops (no sound)
    "clupov": [],
    # cluwhat: the cluster strip's six drops pop onto it one by one, 0.35 s after it lands, every 0.15 s (BUILD.cluwhat)
    "cluwhat": [M("drop", "drops", lambda s, L: [(num(s.get("cluster") or {}, "at", L * 0.4) + 0.35 + k * 0.15,) * 2 for k in range(6)])],
    # clumilk: the milk jar fills from 0.8 s to 3.8 s (BUILD.clumilk); the arrow dashes and the baby's suck are idle loops
    "clumilk": [M("fill", "jar", lambda s, L: (0.8, min(L, 3.8)))],
    # clusign: six diapers pop onto the clothesline from 0.6 s, every 0.25 s (BUILD.clusign)
    "clusign": [M("drop", "diapers", lambda s, L: [(0.6 + k * 0.25,) * 2 for k in range(6)])],
    # cluhelp: the dad walks in with the tray (an entrance), the water ripples and the icons bob: idle loops (no sound)
    "cluhelp": [],
    "clutier": [],
    "clurefs": [],
    # clucard: hearts float up from 1.2 s, every 1.6 s (BUILD.clucard)
    "clucard": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #38 (ep238, first smile / unang ngiti): ngitiq, ngitipov, ngititwo, ngitiplay, ngiticheck, ngitikorek, ngititier, ngitirefs, ngiticard ----
    # ngitiq: z's float up from 0.8 s, every 1.6 s (BUILD.ngitiq); stars, sparkle and cheeks are idle loops
    "ngitiq": [M("float", "z", lambda s, L: _loop(0.8, L, 1.6))],
    # ngitipov: stars twinkle, the lamp glows, the heart beats, the bubble bobs: idle loops (no sound)
    "ngitipov": [],
    # ngititwo: z's and stars twinkle, hearts pulse, the dad sways: idle loops (no sound)
    "ngititwo": [],
    # ngitiplay: music notes float from the dad from 1 s, every 1.4 s (BUILD.ngitiplay)
    "ngitiplay": [M("float", "note", lambda s, L: _loop(1.0, L, 1.4))],
    # ngiticheck: each item's check draws for 0.25 s, 0.3 s after its beat (BUILD.ngiticheck, itemAt lead 0.8, share 0.7)
    "ngiticheck": [M("draw", "check", lambda s, L: [(a + 0.3, a + 0.55) for a, r in _beats(s, L, "items", 0.8, 0.7)])],
    # ngitikorek: the back arrow nudges and the heart beats: idle loops (no sound)
    "ngitikorek": [],
    "ngititier": [],
    "ngitirefs": [],
    # ngiticard: hearts float up from 1.2 s, every 1.6 s (BUILD.ngiticard)
    "ngiticard": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #37 (ep237, straining vs constipation / umiiri si baby): iriq, iripov, iriwhy, iritest, iriweek, irihelp, iritier, irirefs, iricard ----
    # iriq: the teal check draws over the "?" bubble for 0.3 s at chipAt (BUILD.iriq); cheeks, effort marks and legs are idle loops
    "iriq": [M("draw", "check", lambda s, L: (num(s, "chipAt", L * 0.7), min(L, num(s, "chipAt", L * 0.7) + 0.3)))],
    # iripov: cheeks pulse, legs sway, the thought bubble bobs: idle loops (no sound)
    "iripov": [],
    # iriwhy: the inset door swings, cheeks pulse, row icons move: idle loops (no sound)
    "iriwhy": [],
    # iritest: the swirl wobbles and the pellets rattle in endless loops: idle (no sound)
    "iritest": [],
    # iriweek: each row's poop-day dots pop in 0.4 s after the row's beat, 0.08 s apart (BUILD.iriweek, itemAt lead 0.8, share 0.7)
    "iriweek": [M("drop", "dot", lambda s, L: [(a + 0.4, a + 0.4) for a, r in _beats(s, L, "rows", 0.8, 0.7)])],
    # irihelp: the legs fold toward the chest in a slow loop, row icons move: idle loops (no sound)
    "irihelp": [],
    "iritier": [],
    "irirefs": [],
    # iricard: hearts float up from 1.2 s, every 1.6 s (BUILD.iricard)
    "iricard": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #35 (ep235, day-night reversal / baliktad ang tulog): puyatq, puyatpov, puyatwomb, puyatsun, puyatmoon, puyatnap, puyatweeks, puyattier, puyatrefs, puyatcard ----
    # puyatq: the arrow from day to night draws for 0.5 s at flipAt (BUILD.puyatq); rays, z's, stars and motion marks are idle loops
    "puyatq": [M("draw", "arrow", lambda s, L: (num(s, "flipAt", L * 0.5), min(L, num(s, "flipAt", L * 0.5) + 0.5)))],
    # puyatpov: the nodding head, the kicking baby, z's and stars are idle loops
    "puyatpov": [],
    "puyatwomb": [],
    # puyatsun: the curtains slide open for 0.6 s at openAt (BUILD.puyatsun)
    "puyatsun": [M("scroll", "curtain", lambda s, L: (num(s, "openAt", 0.5), min(L, num(s, "openAt", 0.5) + 0.6)))],
    # puyatmoon: the lamp's glow dims for 0.8 s at dimAt (BUILD.puyatmoon)
    "puyatmoon": [M("drain", "glow", lambda s, L: (num(s, "dimAt", 0.6), min(L, num(s, "dimAt", 0.6) + 0.8)))],
    # puyatnap: the overtired meter fills 0.4 s after the no card's beat, for 1.2 s (BUILD.puyatnap)
    "puyatnap": [M("fill", "meter", lambda s, L: (num(s.get("no") or {}, "at", L * 0.25) + 0.4, min(L, num(s.get("no") or {}, "at", L * 0.25) + 1.6)))],
    # puyatweeks: the month track draws from 0.4 s for 1 s; each mark's moon pin drops at its beat (BUILD.puyatweeks, itemAt lead 0.8, share 0.7)
    "puyatweeks": [M("draw", "track", lambda s, L: (0.4, min(L, 1.4))),
                   M("drop", "pin", lambda s, L: [(a, a) for a, m in _beats(s, L, "marks", 0.8, 0.7)])],
    "puyattier": [],
    "puyatrefs": [],
    # puyatcard: hearts float up from 1.2 s, every 1.6 s (BUILD.puyatcard)
    "puyatcard": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #34 (ep234, separation anxiety / umiiyak 'pag umaalis ka): layoq, layopov, layoage, layowhy, layopeek, layobye, layotier, layorefs, layocard ----
    # layoq: the dashed line between mom and baby draws for 0.5 s at heartAt (BUILD.layoq); tears and the heart's pulse are idle loops
    "layoq": [M("draw", "line", lambda s, L: (num(s, "heartAt", L * 0.5), min(L, num(s, "heartAt", L * 0.5) + 0.5)))],
    # layopov: the thought dots drop in 0.45, 0.3 and 0.15 s before chipAt (BUILD.layopov); the wave is an idle loop
    "layopov": [M("drop", "dot", lambda s, L: [(max(0.3, num(s, "chipAt", L * 0.45) - 0.45 + k * 0.15),) * 2 for k in range(3)])],
    # layoage: the hump curve draws from 0.4 s for 1.4 s; each mark's pin drops at its beat (BUILD.layoage, itemAt lead 0.8, share 0.7)
    "layoage": [M("draw", "curve", lambda s, L: (0.4, min(L, 1.8))),
                M("drop", "pin", lambda s, L: [(a, a) for a, m in _beats(s, L, "marks", 0.8, 0.7)])],
    "layowhy": [],
    # layopeek: a clock row's bar fills once, 0.4 s after the row for 1 s (BUILD.layopeek, itemAt lead 0.8, share 0.6); peek-a-boo is an idle loop
    "layopeek": [M("fill", "bar", lambda s, L: [(a + 0.4, min(L, a + 1.4)) for a, r in _beats(s, L, "rows", 0.8, 0.6) if r.get("icon") == "clock"])],
    # layobye: the wall clock's hand turns from closeAt until backAt (BUILD.layobye)
    "layobye": [M("clock", "clock", lambda s, L: (num(s, "closeAt", L * 0.4), max(num(s, "closeAt", L * 0.4), num(s, "backAt", L * 0.7))))],
    "layotier": [],
    "layorefs": [],
    # layocard: hearts float up from 1.2 s, every 1.6 s (BUILD.layocard)
    "layocard": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #54 (ep254, Myth or fact? huwag munang bigyan ng itlog at mani, baka magka-allergy): algq, algwhy, algcheck, algday, algstamp, algdo, algtier, algrefs, algcard ----
    # algq: the egg and the peanut butter jar drop onto the tray at 0.6 s and 1.1 s (BUILD.algq); the ring pulses and the labels sway: idle loops
    "algq": [M("drop", "food", lambda s, L: [(0.6 + k * 0.5,) * 2 for k in range(2)])],
    # algwhy: panel 2: four calendar months get crossed off, 0.35 s apart, from the row's beat (BUILD.algwhy); the page flip, shield and "?": idle loops
    "algwhy": [M("drop", "cross", lambda s, L: [(a + k * 0.35,) * 2 for a in _item_ats(s, L, "rows", 0.8, 0.6)[1:2] for k in range(4)])],
    # algcheck: the spoon slides along the timeline from 0.6 s to 1.6 s and the check pops at 1.6 s (BUILD.algcheck); the warning sign pulses: idle loop
    "algcheck": [M("draw", "spoon", lambda s, L: (0.6, min(L, 1.6))), M("drop", "check", lambda s, L: [(1.6, 1.6)])],
    # algday: each strip's day boxes pop in 0.12 s apart from 0.2 s after the strip's beat (BUILD.algday)
    "algday": [M("drop", "slots", lambda s, L: [(a + 0.2 + k * 0.12,) * 2 for a, st in zip(_item_ats(s, L, "strips", 0.6, 0.6), s["strips"]) for k in range(len(st["slots"]))])],
    # algstamp: the MYTH / FACT bibs flap in turn every 0.5 s until the stamp (BUILD.algstamp)
    "algstamp": [M("timer", "tags", lambda s, L: _loop(0.5, num(s, "stampAt", L * 0.5) - 0.3, 0.5))],
    # algdo: the whole peanut drops at boomAt - 0.3 s and the "choking!" tag pops at boomAt (BUILD.algdo); the row icons bob, the red cross pulses: idle loops
    "algdo": [M("drop", "peanut", lambda s, L: [(num(s, "boomAt", L * 0.85) - 0.3,) * 2, (num(s, "boomAt", L * 0.85),) * 2])],
    "algtier": [],
    "algrefs": [],
    # algcard: hearts float up from 1.2 s, every 1.6 s (BUILD.algcard)
    "algcard": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #51 (ep251, Myth or fact? huwag ilabas si baby sa tanghaling tapat): tgtq, tgtwhy, tgtcheck, tgthours, tgtstamp, tgtdo, tgttier, tgtrefs, tgtcard ----
    # tgtq: the sun's four ray groups pop in at 0.5 s, 0.35 s apart (BUILD.tgtq); the clock ring pulses and the labels sway: idle loops
    "tgtq": [M("drop", "rays", lambda s, L: [(0.5 + k * 0.35,) * 2 for k in range(4)])],
    # tgtwhy: panel 2: four heat waves drop in over the stroller, 0.35 s apart, from the row's beat (BUILD.tgtwhy); the fan and sweat drop: idle loops
    "tgtwhy": [M("drop", "waves", lambda s, L: [(a + k * 0.35,) * 2 for a in _item_ats(s, L, "rows", 0.8, 0.6)[1:2] for k in range(4)])],
    # tgtcheck: ray dashes fall from the sun and the baby swatch glows: idle loops (no sound)
    "tgtcheck": [],
    # tgthours: each strip's time boxes pop in 0.12 s apart from 0.2 s after the strip's beat (BUILD.tgthours)
    "tgthours": [M("drop", "slots", lambda s, L: [(a + 0.2 + k * 0.12,) * 2 for a, st in zip(_item_ats(s, L, "strips", 0.6, 0.6), s["strips"]) for k in range(len(st["slots"]))])],
    # tgtstamp: the MYTH / FACT parasols flap in turn every 0.5 s until the stamp (BUILD.tgtstamp)
    "tgtstamp": [M("timer", "tags", lambda s, L: _loop(0.5, num(s, "stampAt", L * 0.5) - 0.3, 0.5))],
    # tgtdo: the "UV lusot!" tag and rays pop and the sun shakes at boomAt (BUILD.tgtdo); the row icons bob, the red cross pulses: idle loops
    "tgtdo": [M("drop", "uv", lambda s, L: [(num(s, "boomAt", L * 0.85),) * 2])],
    "tgttier": [],
    "tgtrefs": [],
    # tgtcard: hearts float up from 1.2 s, every 1.6 s (BUILD.tgtcard)
    "tgtcard": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #48 (ep248, Myth or fact? ilang araw nang hindi dumudumi si baby, tibi na 'yan): tbiq, tbiwhy, tbicheck, tbivs, tbistamp, tbido, tbitier, tbirefs, tbicard ----
    # tbiq: four clean diapers drop into the day boxes at 0.5 s, 0.35 s apart (BUILD.tbiq); the ring pulses and the labels sway: idle loops
    "tbiq": [M("drop", "diapers", lambda s, L: [(0.5 + k * 0.35,) * 2 for k in range(4)])],
    # tbiwhy: panel 2: four clean diapers drop into a row, 0.35 s apart, from the row's beat (BUILD.tbiwhy)
    "tbiwhy": [M("drop", "row", lambda s, L: [(a + k * 0.35,) * 2 for a in _item_ats(s, L, "rows", 0.8, 0.6)[1:2] for k in range(4)])],
    # tbicheck: milk drops fall into the funnel and a crumb drops out: idle loops (no sound)
    "tbicheck": [],
    # tbivs: each strip's seven day boxes pop in 0.12 s apart from 0.2 s after the strip's beat (BUILD.tbivs)
    "tbivs": [M("drop", "days", lambda s, L: [(a + 0.2 + k * 0.12,) * 2 for a in _item_ats(s, L, "strips", 0.6, 0.6) for k in range(7)])],
    # tbistamp: the MYTH / FACT diapers flap in turn every 0.5 s until the stamp (BUILD.tbistamp)
    "tbistamp": [M("timer", "tags", lambda s, L: _loop(0.5, num(s, "stampAt", L * 0.5) - 0.3, 0.5))],
    # tbido: the BOOM burst pops and the diaper shakes at boomAt (BUILD.tbido); the row icons bob, the scale needle swings: idle loops
    "tbido": [M("drop", "boom", lambda s, L: [(num(s, "boomAt", L * 0.85),) * 2])],
    "tbitier": [],
    "tbirefs": [],
    # tbicard: hearts float up from 1.2 s, every 1.6 s (BUILD.tbicard)
    "tbicard": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #45 (ep245, Myth or fact? malamig ang kamay ni baby, nilalamig siya): lmgq, lmgwhy, lmgcheck, lmgfeel, lmgstamp, lmgdo, lmgtier, lmgrefs, lmgcard ----
    # lmgq: the snowflake pulses, the bonnet bobs, the MYTH / FACT mittens sway: idle loops (no sound)
    "lmgq": [],
    # lmgwhy: panel 2: the bonnet, mittens, socks and blanket drop onto the baby one by one, 0.35 s apart, from the row's beat (BUILD.lmgwhy)
    "lmgwhy": [M("drop", "pile", lambda s, L: [(a + 0.3 + k * 0.35,) * 2 for a in _item_ats(s, L, "rows", 0.8, 0.6)[1:2] for k in range(4)])],
    # lmgcheck: the hands and feet warm from blue to pink while the limbs wiggle: idle loops (no sound)
    "lmgcheck": [],
    # lmgfeel: dad's hand slides from her hand to her chest from 0.9 s to 1.5 s (a swish, BUILD.lmgfeel)
    "lmgfeel": [M("scroll", "hand", lambda s, L: [(0.9, 0.9)])],
    # lmgstamp: the MYTH / FACT mittens flap in turn every 0.5 s until the stamp (BUILD.lmgstamp)
    "lmgstamp": [M("timer", "tags", lambda s, L: _loop(0.5, num(s, "stampAt", L * 0.5) - 0.3, 0.5))],
    # lmgdo: the bonnet hops off at 1.0 s and lands at 1.5 s; the row icons bob: idle loops (BUILD.lmgdo)
    "lmgdo": [M("drop", "hat", lambda s, L: [(1.5, 1.5)])],
    "lmgtier": [],
    "lmgrefs": [],
    # lmgcard: hearts float up from 1.2 s, every 1.6 s (BUILD.lmgcard)
    "lmgcard": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #42 (ep242, Myth or fact? huwag patayuin si baby, magiging sakang): skgq, skgwhy, skgcheck, skgage, skgstamp, skgdo, skgtier, skgrefs, skgcard ----
    # skgq: the baby's legs wobble, Lola's finger wags, the MYTH / FACT tags sway: idle loops (no sound)
    "skgq": [],
    # skgwhy: the curve guide pulses, the bubble pulses: idle loops (no sound)
    "skgwhy": [],
    # skgcheck: the curled baby rocks, the toddler steps in place: idle loops (no sound)
    "skgcheck": [],
    # skgage: at each stop's beat the toddler walks to it for 0.8 s, legs swinging (BUILD.skgage)
    "skgage": [M("timer", "steps", lambda s, L: [(a, a + 0.8, 0.27) for a in _item_ats(s, L, "stops", 0.6, 0.6)])],
    # skgstamp: the MYTH / FACT shoes swing in turn every 0.5 s until the stamp (BUILD.skgstamp)
    "skgstamp": [M("timer", "tags", lambda s, L: _loop(0.5, num(s, "stampAt", L * 0.5) - 0.3, 0.5))],
    # skgdo: the baby's feet kick and the row icons bob or sway: idle loops (no sound)
    "skgdo": [],
    "skgtier": [],
    "skgrefs": [],
    # skgcard: hearts float up from 1.2 s, every 1.6 s (BUILD.skgcard)
    "skgcard": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #39 (ep239, Myth or fact? bawal magpadede kapag may sakit si Mommy): sakq, sakwhy, sakcheck, sakshield, sakstamp, sakdo, saktier, sakrefs, sakcard ----
    # sakq: rain streaks, the germs bob, Lola's finger wags, the MYTH / FACT tags sway: idle loops (no sound)
    "sakq": [],
    # sakwhy: germs bob, a heart floats, the speech bubble pulses: idle loops (no sound)
    "sakwhy": [],
    # sakcheck: a germ bounces off the milk drop every 1.4 s for the whole scene: an idle loop (no sound)
    "sakcheck": [],
    # sakshield: the antibody ring turns, a germ bounces off, a heart pulses: idle loops (no sound)
    "sakshield": [],
    # sakstamp: the MYTH / FACT tags swing in turn every 0.5 s until the stamp (BUILD.sakstamp)
    "sakstamp": [M("timer", "tags", lambda s, L: _loop(0.5, num(s, "stampAt", L * 0.5) - 0.3, 0.5))],
    # sakdo: soap bubbles rise and the row icons drip, bob, sway or pulse: idle loops (no sound)
    "sakdo": [],
    "saktier": [],
    "sakrefs": [],
    # sakcard: hearts float up from 1.2 s, every 1.6 s (BUILD.sakcard)
    "sakcard": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #36 (ep236, Myth or fact? dede sa bote nang nakahiga): tngq, tngwhy, tngcheck, tngrisk, tngstamp, tnghold, tngtier, tngrefs, tngcard ----
    # tngq: the stars twinkle, Lola's finger wags, the MYTH / FACT tags sway: idle loops (no sound)
    "tngq": [],
    # tngwhy: the milk drop slides toward the ear and the speech bubble pulses in endless loops: idle (no sound)
    "tngwhy": [],
    # tngcheck: milk drops travel the little straw every 1.2 s for the whole scene: an idle loop (no sound)
    "tngcheck": [],
    # tngrisk: the red X draws over the propped bottle for 0.6 s from 0.4 s after the prop card (BUILD.tngrisk, itemAt lead 0.6, share 0.6)
    "tngrisk": [M("draw", "x", lambda s, L: [(a + 0.4, a + 1.0) for a, r in _beats(s, L, "items", 0.6, 0.6) if isinstance(r, dict) and r.get("icon") == "prop"])],
    # tngstamp: the MYTH / FACT tags swing in turn every 0.5 s until the stamp (BUILD.tngstamp)
    "tngstamp": [M("timer", "tags", lambda s, L: _loop(0.5, num(s, "stampAt", L * 0.5) - 0.3, 0.5))],
    # tnghold: bubbles rise in the bottle and the row icons sway: idle loops (no sound)
    "tnghold": [],
    "tngtier": [],
    "tngrefs": [],
    # tngcard: hearts float up from 1.2 s, every 1.6 s (BUILD.tngcard)
    "tngcard": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #33 (ep233, Myth or fact? cereal sa dede para mahimbing): cerq, cerwhy, cercheck, cerrisk, cerstamp, cerdo, certier, cerrefs, cercard ----
    # cerq: the stars twinkle, the cereal bits drop from the box in an endless loop: idle loops (no sound)
    "cerq": [],
    # cerwhy: the second panel's wall-clock minute hand turns from 0.3 s after its beat (BUILD.cerwhy, itemAt lead 0.8, share 0.6); the lumps bob and the z floats (idle)
    "cerwhy": [M("clock", "clock", lambda s, L: [(a + 0.3, max(a + 0.3, L)) for i, (a, r) in enumerate(_beats(s, L, "rows", 0.8, 0.6)) if i == 1])],
    # cercheck: the clock inset's minute hand turns from 0.8 s (BUILD.cercheck)
    "cercheck": [M("clock", "clock", lambda s, L: (0.8, max(0.8, L)))],
    # cerrisk: the scale's needle swings into the red for 1 s from 0.4 s after the weight card (BUILD.cerrisk, itemAt lead 0.6, share 0.6)
    "cerrisk": [M("fill", "needle", lambda s, L: [(a + 0.4, a + 1.4) for a, r in _beats(s, L, "items", 0.6, 0.6) if isinstance(r, dict) and r.get("icon") == "weight"])],
    # cerstamp: the MYTH / FACT bottles shake in turn every 0.5 s until the stamp (BUILD.cerstamp)
    "cerstamp": [M("timer", "bottles", lambda s, L: _loop(0.5, num(s, "stampAt", L * 0.5) - 0.3, 0.5))],
    # cerdo: the spoon comes and goes and the row icons nod: idle loops (no sound)
    "cerdo": [],
    "certier": [],
    "cerrefs": [],
    # cercard: hearts float up from 1.2 s, every 1.6 s (BUILD.cercard)
    "cercard": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #32 (ep232, sapat ba ang dede / is baby getting enough milk): sapatq, sapatpov, sapatcue, sapatfeed, sapatdiaper, sapatweigh, sapattiers, sapatrefs, sapatcard ----
    # sapatq: the milk gauge fills from 0.4 to 1.2 s; the three check tags drop in at 0.6, 0.9 and 1.2 s (BUILD.sapatq); the slosh is an idle loop
    "sapatq": [M("fill", "gauge", lambda s, L: (0.4, min(L, 1.2))),
               M("drop", "check", lambda s, L: [(0.6 + k * 0.3,) * 2 for k in range(len(items(s, "checks")))])],
    # sapatpov: the wall clock's minute hand turns from 0.6 s; the thought dots drop in 0.45, 0.3 and 0.15 s before chipAt (BUILD.sapatpov)
    "sapatpov": [M("clock", "clock", lambda s, L: (0.6, max(0.6, L))),
                 M("drop", "dot", lambda s, L: [(max(0.3, num(s, "chipAt", L * 0.45) - 0.45 + k * 0.15),) * 2 for k in range(3)])],
    "sapatcue": [],
    # sapatfeed: ten milk drops drop onto the dial from 0.5 s, 0.15 s apart; the hand sweeps round from 2.2 s (BUILD.sapatfeed)
    "sapatfeed": [M("drop", "drop", lambda s, L: [(0.5 + k * 0.15,) * 2 for k in range(10)]),
                  M("clock", "hand", lambda s, L: _loop(2.2, L, 4))],
    # sapatdiaper: each column's diapers and poops (dashed extras included) drop in 0.12 s apart from 0.3 s after the column (BUILD.sapatdiaper, itemAt lead 0.5, share 0.6)
    "sapatdiaper": [M("drop", "diaper", lambda s, L: [(a + 0.3 + m * 0.12,) * 2 for a, d in _beats(s, L, "days", 0.5, 0.6)
                                                       for m in range(int(d.get("wet", 0) or 0) + int(d.get("poop", 0) or 0) + 2 * int(d.get("extra", 0) or 0))])],
    # sapatweigh: the weight curve draws from 0.6 s for 1.2 s; the flag drops at flagAt (BUILD.sapatweigh)
    "sapatweigh": [M("draw", "curve", lambda s, L: (0.6, min(L, 1.8))),
                   M("drop", "flag", lambda s, L: (num(s, "flagAt", L * 0.45),) * 2)],
    "sapattiers": [],
    "sapatrefs": [],
    # sapatcard: hearts float up from 1.2 s, every 1.6 s (BUILD.sapatcard); the sways are idle loops
    "sapatcard": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #29 (ep229, paligo / how often and how to bathe a baby): paligoq, pawisdad, tubweek, toptail, elbowdip, handstay, tubtiers, bubblerefs, towelcard ----
    # paligoq: the three tub tiles drop in at 0.5, 0.8 and 1.1 s; the right tile's check draws for 0.35 s at okAt (BUILD.paligoq)
    "paligoq": [M("drop", "tile", lambda s, L: [(0.5 + k * 0.3,) * 2 for k in range(3)]),
                M("draw", "check", lambda s, L: [(num(s, "okAt", L * 0.5), min(L, num(s, "okAt", L * 0.5) + 0.35))])],
    # pawisdad: a sweat drop falls from 0.6 s every 1.2 s (BUILD.pawisdad); the fan, sun and sway are idle loops
    "pawisdad": [M("drop", "sweat", lambda s, L: _every(0.6, L - 0.3, 1.2))],
    # tubweek: count tubs pop onto the week from countAt, 0.35 s apart (BUILD.tubweek)
    "tubweek": [M("drop", "tub", lambda s, L: [(num(s, "countAt", L * 0.2) + k * 0.35,) * 2 for k in range(num(s, "count", 3))])],
    # toptail: each spot's ring draws for 0.3 s at its beat (BUILD.toptail, itemAt lead 0.8, share 0.6)
    "toptail": [M("draw", "ring", lambda s, L: [(a, min(L, a + 0.3)) for a in _item_ats(s, L, "spots", 0.8, 0.6)])],
    # elbowdip: a blue drop falls at 0.6 s and a red one at 1.1 s; the warm gauge's needle swings from 1.0 to 1.6 s (BUILD.elbowdip)
    "elbowdip": [M("drop", "drop", lambda s, L: [(0.6, 0.6), (1.1, 1.1)]),
                 M("fill", "gauge", lambda s, L: (1.0, min(L, 1.6)))],
    # handstay: the red X over the door draws for 0.4 s at xAt (BUILD.handstay); the splash, pat and towel sway are idle loops
    "handstay": [M("draw", "x", lambda s, L: [(num(s, "xAt", L * 0.5), min(L, num(s, "xAt", L * 0.5) + 0.4))])],
    "tubtiers": [],
    "bubblerefs": [],
    # towelcard: hearts and bubbles float up from 1.2 s, every 1.6 s (BUILD.towelcard); the sway is an idle loop
    "towelcard": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #28 (ep228, tsupon / pacifier rules): tsupq, tsupcry, tsupwhen, tsupnap, tsupfeed, honeyx, tsupsafe, tsuptiers, tsuprefs, tsupcard ----
    # tsupq: the three pacifier cards drop in at 0.5, 0.8 and 1.1 s (BUILD.tsupq); the wobble is an idle loop
    "tsupq": [M("drop", "paci", lambda s, L: [(0.5 + k * 0.3,) * 2 for k in range(3)])],
    # tsupcry: a tear drops from 0.6 s every 1.2 s (BUILD.tsupcry); the dad's sway is an idle loop
    "tsupcry": [M("drop", "tear", lambda s, L: _every(0.6, L - 0.3, 1.2))],
    # tsupwhen: the four weeks fill from fillAt, 0.3 s apart, 0.25 s each (BUILD.tsupwhen)
    "tsupwhen": [M("fill", "weeks", lambda s, L: (num(s, "fillAt", L * 0.4), num(s, "fillAt", L * 0.4) + 1.15))],
    # tsupnap: z's float up from 0.8 s every 1.6 s; the pacifier slips out at dropAt (BUILD.tsupnap)
    "tsupnap": [M("float", "z", lambda s, L: _loop(0.8, L, 1.6)),
                M("drop", "paci", lambda s, L: [(num(s, "dropAt", L * 0.35),) * 2])],
    # tsupfeed: the bottle's milk drains from 1.0 to 2.2 s; each row's mark draws for 0.3 s from 0.3 s after its beat (BUILD.tsupfeed)
    "tsupfeed": [M("drain", "milk", lambda s, L: (1.0, min(L, 2.2))),
                 M("draw", "check", lambda s, L: [(a + 0.3, min(L, a + 0.6)) for a in _item_ats(s, L, "rows", 0.8, 0.6)])],
    # honeyx: a honey drip falls from 0.6 s every 1.4 s until xAt; the red X draws for 0.4 s at xAt (BUILD.honeyx)
    "honeyx": [M("drop", "drip", lambda s, L: _every(0.6, num(s, "xAt", L * 0.3), 1.4)),
               M("draw", "x", lambda s, L: [(num(s, "xAt", L * 0.3), min(L, num(s, "xAt", L * 0.3) + 0.4))])],
    # tsupsafe: bubbles float up from 0.6 s every 1.2 s (BUILD.tsupsafe); the icon moves are idle loops
    "tsupsafe": [M("float", "bubble", lambda s, L: _loop(0.6, L, 1.2))],
    "tsuptiers": [],
    "tsuprefs": [],
    # tsupcard: hearts float up from 1.2 s, every 1.6 s (BUILD.tsupcard); the sway is an idle loop
    "tsupcard": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #26 (ep226, padapa o tihaya / safe sleep position): tihayaq, cribnight, posecards, pipeslide, barecrib, roomnear, rollboth, sleeptiers, moonrefs, tihayacard ----
    # tihayaq: the teal check on the back-sleeping baby draws for 0.35 s from okAt (BUILD.tihayaq); the glow and breathing are idle loops
    "tihayaq": [M("draw", "check", lambda s, L: [(num(s, "okAt", L * 0.3), min(L, num(s, "okAt", L * 0.3) + 0.35))])],
    # cribnight: the z's float up from 0.8 s, every 1.6 s (BUILD.cribnight); the breathing and the moon glow are idle loops
    "cribnight": [M("float", "z", lambda s, L: _loop(0.8, L, 1.6))],
    # posecards: each card's check or X draws for 0.3 s from 0.35 s after its beat (BUILD.posecards)
    "posecards": [M("draw", "mark", lambda s, L: [(a + 0.35, min(L, a + 0.65)) for a in _item_ats(s, L, "cards", 0.8, 0.6)])],
    # pipeslide: the milk drop slides down the lower straw from 1.0 s, every 1.6 s (BUILD.pipeslide)
    "pipeslide": [M("drop", "milk", lambda s, L: _every(1.0, L - 0.3, 1.6))],
    # barecrib: the five soft things fly out of the crib from outAt, 0.15 s apart (BUILD.barecrib); each rule's mark draws for 0.3 s from 0.3 s after its beat
    "barecrib": [M("drop", "soft", lambda s, L: [(num(s, "outAt", L * 0.4) + k * 0.15,) * 2 for k in range(5)]),
                 M("draw", "check", lambda s, L: [(a + 0.3, min(L, a + 0.6)) for a in _item_ats(s, L, "rules", 0.8, 0.6)])],
    # roomnear: the heart pulse, the rocking crib and the calendar flip are idle loops (no sound)
    "roomnear": [],
    # rollboth: the baby rolls to her tummy or back to her back every 1.2 s from 0.8 s (BUILD.rollboth), a swish per roll
    "rollboth": [M("scroll", "roll", lambda s, L: _every(0.8, L - 0.3, 1.2))],
    "sleeptiers": [],
    "moonrefs": [],
    # tihayacard: hearts float up from 1.2 s, every 1.6 s (BUILD.tihayacard); the breathing is an idle loop
    "tihayacard": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
    # ---- Dad Lesson #25 (ep225, kuko ni baby / trimming baby's nails): kukoq, kukonap, wavehand, trimtools, naptrim, tippress, nailcal, nailtiers, clipperrefs, kukocard ----
    # kukoq: the waving hand and the glow are idle loops; the scratch is a plain fade (no sound)
    "kukoq": [],
    # kukonap: the baby's waving hands and the shaking clipper are idle loops (no sound)
    "kukonap": [],
    # wavehand: the nail in the close-up grows from 0.8 s over 1.2 s (BUILD.wavehand); the waving arms are an idle loop
    "wavehand": [M("fill", "nail", lambda s, L: [(0.8, min(L, 2.0))])],
    # trimtools: the red X over the adult clipper draws for 0.35 s from 0.25 s after nopeAt (BUILD.trimtools); the tool icons are idle loops
    "trimtools": [M("draw", "cross", lambda s, L: [(num(s, "nopeAt", L * 0.8) + 0.25, min(L, num(s, "nopeAt", L * 0.8) + 0.6))])],
    # naptrim: the moon glow, the floating z's and the bubbles are idle loops (no sound)
    "naptrim": [],
    # tippress: each rule's check mark or X draws for 0.3 s from 0.3 s after its beat (BUILD.tippress); the press and file are idle loops
    "tippress": [M("draw", "check", lambda s, L: [(a + 0.3, min(L, a + 0.6)) for a in _item_ats(s, L, "rules", 1.0, 0.7)])],
    # nailcal: each row's trim days tick in from 0.4 s after its beat, one every 0.3 s (BUILD.nailcal)
    "nailcal": [M("countup", "days", lambda s, L: [(a + 0.4, min(L, a + 0.4 + 0.3 * r.get("count", 1)), r.get("count", 1)) for a, r in zip(_item_ats(s, L, "rows", 0.8, 0.6), items(s, "rows"))])],
    "nailtiers": [],
    "clipperrefs": [],
    # kukocard: hearts float up from 1.2 s, every 1.6 s (BUILD.kukocard); the file stroke is an idle loop
    "kukocard": [M("float", "heart", lambda s, L: _loop(1.2, L, 1.6))],
}
