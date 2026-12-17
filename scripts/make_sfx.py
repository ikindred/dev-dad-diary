"""Synthesizes the motion sounds (count x4, fill, fill-long, drain, hum, ring, swish, plop, bubble) into
template/assets/sfx/. Standard library only, fixed seed, no samples: the same files every run, license-clean.
Run: python3 scripts/make_sfx.py   (writes only these files; the older sounds come from gen_sfx_extra.py)

Each sound's length must match build.SFX_DURATION; tests/test_sfx.py checks it."""
import math
import random
import struct
import wave
from pathlib import Path

SR = 48000
OUT = Path(__file__).resolve().parent.parent / "template" / "assets" / "sfx"
TAU = 2 * math.pi


def save(name, mono, peak=0.8):
    """Peak-normalize, fade the last 10 ms and write 48 kHz stereo 16-bit, like gen_sfx_extra.save."""
    top = max(1e-9, max(abs(x) for x in mono))
    fade = int(0.01 * SR)
    n = len(mono)
    frames = bytearray()
    for i, x in enumerate(mono):
        v = x / top * peak * (min(1.0, (n - 1 - i) / fade) if i >= n - fade else 1.0)
        s = int(max(-1.0, min(1.0, v)) * 32767)
        frames += struct.pack("<hh", s, s)
    with wave.open(str(OUT / f"{name}.wav"), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(bytes(frames))


def tone(dur, freq, attack, decay, harmonics=((1, 1.0),)):
    """A plucked tone: freq(t) may be a number or a function of t; exponential decay after a linear attack."""
    out, phase = [], 0.0
    for i in range(int(SR * dur)):
        t = i / SR
        f = freq(t) if callable(freq) else freq
        phase += TAU * f / SR
        e = min(1.0, t / attack) * math.exp(-t / decay)
        out.append(e * sum(a * math.sin(h * phase) for h, a in harmonics))
    return out


def count(semis):
    """A short marimba-ish blip; the four files climb a major arpeggio so a countup rises in pitch."""
    f = 880 * 2 ** (semis / 12)
    return tone(0.09, f, 0.002, 0.025, ((1, 1.0), (4, 0.25)))


def riser(dur, f0, f1, rate):
    """Soft rising (or falling) sweep with an airy shimmer: a bar filling up or a meter draining."""
    out, phase = [], 0.0
    for i in range(int(SR * dur)):
        t = i / SR
        u = t / dur
        phase += TAU * (f0 * (f1 / f0) ** u) / SR
        trem = 0.75 + 0.25 * math.sin(TAU * rate * t)
        e = min(1.0, t / 0.03) * min(1.0, (dur - t) / 0.12)
        out.append(e * trem * (math.sin(phase) + 0.3 * math.sin(2 * phase)))
    return out


def hum():
    """1 s of gentle hum for mic pulses and waveforms: whole-cycle sines, so back-to-back cues join cleanly."""
    n = SR
    return [0.6 * math.sin(TAU * 220 * i / SR) + 0.3 * math.sin(TAU * 330 * i / SR)
            + 0.15 * math.sin(TAU * 440 * i / SR) * (0.6 + 0.4 * math.sin(TAU * 4 * i / SR)) for i in range(n)]


def ring():
    """A phone buzz: two quick bursts of a buzzy 180 Hz tone, the way a phone vibrates on a table."""
    out = []
    for i in range(int(SR * 0.6)):
        t = i / SR
        on = (t < 0.22 or 0.3 <= t < 0.52)
        gate = math.sin(math.pi * ((t if t < 0.22 else t - 0.3) / 0.22)) if on else 0.0
        x = math.sin(TAU * 180 * t)
        out.append(gate * (x + 0.5 * math.copysign(1, x) * abs(x) ** 0.3) * (0.8 + 0.2 * math.sin(TAU * 30 * t)))
    return out


def swish(rng):
    """A quick paper-soft swish for a feed flick: noise through a rising one-pole bandpass, short and bright."""
    out, fast, slow = [], 0.0, 0.0
    dur = 0.25
    for i in range(int(SR * dur)):
        u = i / SR / dur
        x = rng.uniform(-1, 1)
        fast += (0.05 + 0.35 * u) * (x - fast)  # the band's top edge sweeps up
        slow += 0.02 * (x - slow)               # fixed bottom edge
        out.append(math.sin(math.pi * u) ** 1.5 * (fast - slow))
    return out


def plop():
    """A drop landing: a pitch that falls fast, like a water plop or a block settling."""
    return tone(0.2, lambda t: 300 + 700 * math.exp(-t / 0.02), 0.002, 0.05, ((1, 1.0), (2, 0.15)))


def bubble():
    """A tiny rising bubble pop for hearts, z's and bubbles floating up: quiet and high."""
    return tone(0.12, lambda t: 600 + 900 * (t / 0.12), 0.004, 0.035, ((1, 1.0),))


def sounds():
    """name -> mono samples; deterministic (fixed seed)."""
    rng = random.Random(4242)
    return {
        "count": count(0), "count-2": count(4), "count-3": count(7), "count-4": count(12),
        "fill": riser(0.6, 330, 660, 18), "fill-long": riser(1.4, 300, 720, 14),
        "drain": riser(0.9, 600, 220, 10),
        "hum": hum(), "ring": ring(), "swish": swish(rng), "plop": plop(), "bubble": bubble(),
    }


def main():
    for name, mono in sounds().items():
        save(name, mono)
        print(f"wrote {name}.wav ({len(mono) / SR:.2f} s)")


if __name__ == "__main__":
    main()
