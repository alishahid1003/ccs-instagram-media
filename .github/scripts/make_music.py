"""Original background beats for CCS Reels (made from scratch, no samples, no copyrighted songs).

Every Reel gets a short, upbeat, trend-style beat so it is never silent.
Style + key + tempo change with the date, so Reels don't all sound the same.
The Marketing Bot can pin a style per day via trends: reels/trends.json
  {"styles": ["pop", "house", "lofi", "trap", "afro"], "bpm": {"house": 124}}

Usage:
  python3 .github/scripts/make_music.py reels/queue/2026-12-13      # add music to one Reel
  python3 .github/scripts/make_music.py --all                       # every queued Reel without music
"""
import json, os, subprocess, sys, glob, hashlib
import numpy as np
from scipy.signal import butter, sosfilt

SR = 44100
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
STYLES = {  # bpm, chord progression (scale degrees), feel
    "pop":   dict(bpm=112, prog=[0, 4, 5, 3], swing=0.0, four=False, trap=False),
    "house": dict(bpm=124, prog=[5, 3, 0, 4], swing=0.0, four=True,  trap=False),
    "lofi":  dict(bpm=86,  prog=[1, 4, 0, 5], swing=0.12, four=False, trap=False),
    "trap":  dict(bpm=140, prog=[5, 3, 4, 4], swing=0.0, four=False, trap=True),
    "afro":  dict(bpm=106, prog=[0, 5, 3, 4], swing=0.06, four=False, trap=False),
}
MAJOR = [0, 2, 4, 5, 7, 9, 11]


def lp(x, hz, order=2):
    return sosfilt(butter(order, hz, "low", fs=SR, output="sos"), x)


def hp(x, hz, order=2):
    return sosfilt(butter(order, hz, "high", fs=SR, output="sos"), x)


def env(n, a=0.005, d=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)


def saw(f, n, rng):
    t = np.arange(n) / SR
    out = np.zeros(n)
    for det in (-0.08, 0.0, 0.08):  # 3 detuned voices
        ph = rng.random()
        out += 2 * ((t * f * 2 ** (det / 12) + ph) % 1) - 1
    return out / 3


def hz(midi):
    return 440 * 2 ** ((midi - 69) / 12)


def add(buf, sig, at):
    at = int(at)
    if at >= len(buf): return
    end = min(len(buf), at + len(sig))
    buf[at:end] += sig[: end - at]


def make_beat(seconds, seed, style=None, bpm=None):
    rng = np.random.default_rng(seed)
    style = style or list(STYLES)[seed % len(STYLES)]
    s = STYLES[style]
    bpm = bpm or s["bpm"] + int(rng.integers(-3, 4))
    root = 48 + int(rng.integers(0, 7))          # key C..F#
    beat = 60 / bpm; step = beat / 4
    n = int((seconds + 1) * SR)
    drums, bass, pad, lead = (np.zeros(n) for _ in range(4))
    steps = int(seconds / step) + 2

    # drum sounds
    kn = int(0.35 * SR); t = np.arange(kn) / SR
    kick = np.sin(2 * np.pi * (45 * t + 110 * 0.04 * (1 - np.exp(-t / 0.04)))) * env(kn, 0.001, 0.18 if not s["trap"] else 0.45)
    sn_n = int(0.25 * SR)
    snare = hp(rng.standard_normal(sn_n), 1800) * env(sn_n, 0.001, 0.07) * 0.6 + np.sin(2 * np.pi * 190 * np.arange(sn_n) / SR) * env(sn_n, 0.001, 0.05) * 0.5
    hn = int(0.06 * SR)
    hat = hp(rng.standard_normal(hn), 7000, 4) * env(hn, 0.0005, 0.015) * 0.35
    clap = snare * 0.8

    melody_pool = [MAJOR[i] + 12 * o for o in (1, 2) for i in (0, 1, 2, 4, 5)]  # pentatonic
    motif = [int(rng.choice(melody_pool)) if rng.random() < 0.55 else None for _ in range(16)]

    for k in range(steps):
        at = k * step
        if s["swing"] and k % 2: at += s["swing"] * step
        pos = k % 16; bar = k // 16
        # drums
        if s["four"]:
            if pos % 4 == 0: add(drums, kick, at * SR)
            if pos % 4 == 2: add(drums, hat * 1.4, at * SR)
            if pos in (4, 12): add(drums, clap, at * SR)
        elif s["trap"]:
            if pos in (0, 7, 10): add(drums, kick, at * SR)
            if pos == 8: add(drums, snare, at * SR)
            add(drums, hat * (0.6 + 0.4 * (pos % 2 == 0)), at * SR)
            if pos in (13, 14, 15) and bar % 2: add(drums, hat * 0.7, (at + step / 2) * SR)
        else:
            if pos in (0, 6, 10) or (style == "afro" and pos == 3): add(drums, kick, at * SR)
            if pos in (4, 12): add(drums, snare, at * SR)
            if pos % 2 == 0: add(drums, hat, at * SR)
        # harmony: one chord per bar
        deg = s["prog"][bar % 4]
        chord_root = root + MAJOR[deg % 7]
        third = root + MAJOR[(deg + 2) % 7] + (12 if (deg + 2) >= 7 else 0)
        fifth = root + MAJOR[(deg + 4) % 7] + (12 if (deg + 4) >= 7 else 0)
        if pos == 0:
            ln = int(4 * beat * SR)
            p = sum(saw(hz(m + 12), ln, rng) for m in (chord_root, third, fifth))
            add(pad, lp(p, 1400 if style != "lofi" else 900) * env(ln, 0.08, 3.0) * 0.22, at * SR)
        if (s["four"] and pos % 4 == 2) or (not s["four"] and pos in (0, 3, 8, 11)):
            ln = int((1.5 if s["trap"] else 0.9) * step * SR * 2)
            b = np.sin(2 * np.pi * hz(chord_root - 12) * np.arange(ln) / SR)
            b += 0.3 * lp(saw(hz(chord_root - 12), ln, rng), 400)
            add(bass, b * env(ln, 0.005, 0.25) * 0.55, at * SR)
        # lead pluck hook (from bar 2 on)
        m = motif[pos]
        if bar >= 1 and m is not None:
            ln = int(0.3 * SR)
            note = root + 12 + m
            pl = lp(saw(hz(note), ln, rng), 2600) * env(ln, 0.002, 0.12) * 0.18
            add(lead, pl, at * SR)

    L = drums * 0.9 + bass + pad * 0.9 + lead
    R = drums * 0.9 + bass + pad * 1.0 + np.roll(lead, int(0.012 * SR))  # small width
    mix = np.stack([L, R], 1)[: int(seconds * SR)]
    # loudness ~ -14 LUFS-ish (RMS 0.12), soft limit, fades
    mix *= 0.12 / (np.sqrt(np.mean(mix ** 2)) + 1e-9)
    mix = np.tanh(mix * 1.4) / np.tanh(1.4)
    fi, fo = int(0.05 * SR), int(0.9 * SR)
    mix[:fi] *= np.linspace(0, 1, fi)[:, None]
    mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
    return (np.clip(mix, -0.97, 0.97) * 32767).astype("<i2"), style, bpm


def duration(mp4):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def trends():
    p = os.path.join(REPO, "reels", "trends.json")
    try:
        return json.load(open(p))
    except Exception:
        return {}


def add_music(folder, style=None):
    mp4 = os.path.join(folder, "reel.mp4")
    marker = os.path.join(folder, "music.txt")
    if os.path.exists(marker): return None
    secs = duration(mp4)
    name = os.path.basename(os.path.normpath(folder))
    seed = int(hashlib.md5(name.encode()).hexdigest()[:8], 16)
    tr = trends()
    if not style and tr.get("styles"):
        style = tr["styles"][seed % len(tr["styles"])]
    bpm = (tr.get("bpm") or {}).get(style) if style else None
    pcm, style, bpm = make_beat(secs, seed, style, bpm)
    wav = mp4 + ".wav"
    import wave
    with wave.open(wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    tmp = mp4 + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp4, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, mp4); os.remove(wav)
    open(marker, "w").write(f"Original CCS beat (made from scratch, no copyrighted music): style={style} bpm={bpm}\n")
    return style, bpm


if __name__ == "__main__":
    if sys.argv[1:] == ["--all"]:
        for f in sorted(glob.glob(os.path.join(REPO, "reels", "queue", "*", "reel.mp4"))):
            r = add_music(os.path.dirname(f))
            print(os.path.dirname(f)[-10:], r or "already has music")
    else:
        for f in sys.argv[1:]:
            print(f, add_music(f))
