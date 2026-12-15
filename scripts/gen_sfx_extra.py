"""Synthesizes the extra sound effects (rattle, boing, sparkle, stamp, tock, zip, blip) into template/assets/sfx/.
Deterministic (fixed seed). Run: python3 scripts/gen_sfx_extra.py"""
import wave
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000
OUT = Path(__file__).resolve().parent.parent / "template" / "assets" / "sfx"
rng = np.random.default_rng(207)


def t_(d):
    return np.arange(int(SR * d)) / SR


def bandpass(x, lo, hi):
    return sosfilt(butter(4, [lo, hi], btype="band", fs=SR, output="sos"), x)


def env(n, attack, decay):
    t = np.arange(n) / SR
    return np.minimum(t / attack, 1.0) * np.exp(-t / decay)


def place(buf, clip, at):
    i = int(at * SR)
    buf[i:i + len(clip)] += clip[:len(buf) - i]


def save(name, mono, peak=0.8):
    mono = mono / max(np.abs(mono).max(), 1e-9) * peak
    fade = int(0.01 * SR)
    mono[-fade:] *= np.linspace(1, 0, fade)
    pcm = (np.repeat(mono[:, None], 2, axis=1) * 32767).astype("<i2")
    with wave.open(str(OUT / f"{name}.wav"), "wb") as w:
        w.setnchannels(2), w.setsampwidth(2), w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def rattle():  # a baby rattle shaken back and forth: beads hitting, alternating direction
    buf = np.zeros(int(SR * 0.7))
    for k, at in enumerate([0.0, 0.07, 0.15, 0.24, 0.33, 0.43, 0.54]):
        for _ in range(rng.integers(4, 8)):  # a little handful of beads per shake
            n = int(SR * 0.05)
            bead = bandpass(rng.standard_normal(n), rng.uniform(2500, 4500), rng.uniform(6500, 9500)) * env(n, 0.001, 0.008)
            place(buf, bead * rng.uniform(0.4, 1.0) * (1 - k * 0.1), at + rng.uniform(0, 0.05))
    return buf


def boing():
    t = t_(0.55)
    f = 180 + 520 * np.exp(-t * 7) * (1 + 0.25 * np.sin(2 * np.pi * 14 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + 0.35 * np.sin(2 * ph)) * env(len(t), 0.004, 0.16)


def sparkle():
    buf = np.zeros(int(SR * 0.7))
    for at, hz in [(0.0, 2093), (0.06, 2637), (0.12, 3136), (0.2, 4186), (0.28, 3136)]:
        t = t_(0.35)
        ping = (np.sin(2 * np.pi * hz * t) + 0.3 * np.sin(2 * np.pi * hz * 2.01 * t)) * env(len(t), 0.002, 0.07)
        place(buf, ping, at)
    return buf


def stamp():  # a rubber stamp hitting paper: low thud plus a short slap
    t = t_(0.4)
    thud = np.sin(2 * np.pi * np.cumsum(55 + 90 * np.exp(-t * 40)) / SR) * env(len(t), 0.001, 0.07)
    slap = bandpass(rng.standard_normal(len(t)), 900, 4000) * env(len(t), 0.0005, 0.012)
    return thud + 0.5 * slap


def tock():  # lower, woody partner to `tick`, so a clock reads tick-tock
    t = t_(0.15)
    return (np.sin(2 * np.pi * 620 * t) + 0.4 * np.sin(2 * np.pi * 1180 * t)) * env(len(t), 0.0008, 0.018)


def zip_():  # a data packet leaving: a fast rising digital chirp with a soft airy tail
    t = t_(0.35)
    f = 500 + 2600 * (t / 0.35) ** 1.6
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = (np.sin(ph) + 0.3 * np.sign(np.sin(ph * 0.5))) * env(len(t), 0.003, 0.11)
    air = bandpass(np.random.default_rng(31).standard_normal(len(t)), 3000, 9000) * env(len(t), 0.02, 0.08) * 0.25
    return tone + air


def blip():  # a data packet landing: two quick bright tones, like a soft notification
    buf = np.zeros(int(SR * 0.4))
    for at, hz in [(0.0, 1046.5), (0.08, 1568)]:
        t = t_(0.28)
        place(buf, (np.sin(2 * np.pi * hz * t) + 0.25 * np.sin(2 * np.pi * hz * 2 * t)) * env(len(t), 0.002, 0.06), at)
    return buf


EXTRA = [("zip", zip_), ("blip", blip)]  # separate generator, so adding them never changes the older files

if __name__ == "__main__":
    for name, fn in [("rattle", rattle), ("boing", boing), ("sparkle", sparkle), ("stamp", stamp), ("tock", tock)]:
        save(name, fn())
        print("wrote", name)
    for name, fn in EXTRA:
        save(name, fn())
        print("wrote", name)
