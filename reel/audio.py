"""Synthesises an original, royalty-free upbeat background track and the SFX bed
(pop / whoosh / click / ding) placed on the plan's cues."""
import json, numpy as np
from scipy.signal import fftconvolve, butter, sosfilt
from scipy.io import wavfile

SR = 44100
P = json.load(open("work/plan.json"))
DUR = P["dur"] + 0.5
N = int(DUR * SR)
rng = np.random.default_rng(7)
t_all = np.arange(N) / SR

def midi(m): return 440 * 2 ** ((m - 69) / 12)
def env_ad(n, a, d):
    e = np.ones(n); na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na)
    return e * np.exp(-np.arange(n) / SR / d)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)
def add(buf, x, at):
    i = int(at * SR)
    if i >= len(buf): return
    x = x[: len(buf) - i]; buf[i:i + len(x)] += x

# ---------------- music: 100 bpm, D – A – Bm – G
BPM = 100; BEAT = 60 / BPM; BAR = 4 * BEAT
chords = [[62, 66, 69, 74], [61, 64, 69, 73], [59, 62, 66, 71], [59, 62, 67, 71]]
roots = [38, 45, 47, 43]
pad = np.zeros(N); pluck = np.zeros(N); bass = np.zeros(N); drums = np.zeros(N)
nbars = int(DUR / BAR) + 1
for b in range(nbars):
    c = chords[b % 4]; t0 = b * BAR
    n = int(BAR * SR) + int(0.6 * SR); tt = np.arange(n) / SR
    e = np.minimum(1, tt / 0.5) * np.minimum(1, np.maximum(0, (BAR + 0.6 - tt) / 0.6))
    s = np.zeros(n)
    for m in c:
        for det in (-0.08, 0.08):
            f = midi(m) * 2 ** (det / 12)
            for h in range(1, 6):
                s += np.sin(2 * np.pi * f * h * tt + h) / (h * 1.6)
    add(pad, lp(s * e, 1400) * 0.035, t0)
    # pluck arpeggio, 8ths
    pat = [0, 2, 1, 3, 2, 1, 3, 2]
    for k, idx in enumerate(pat):
        m = c[idx] + 12; n2 = int(0.5 * SR); tt2 = np.arange(n2) / SR
        x = (np.sin(2 * np.pi * midi(m) * tt2) + 0.35 * np.sin(4 * np.pi * midi(m) * tt2)) * env_ad(n2, 0.004, 0.16)
        add(pluck, x * (0.11 if k % 2 == 0 else 0.08), t0 + k * BEAT / 2)
    # bass
    for k in range(4):
        n3 = int(BEAT * 0.95 * SR); tt3 = np.arange(n3) / SR
        x = np.tanh(1.6 * np.sin(2 * np.pi * midi(roots[b % 4]) * tt3)) * env_ad(n3, 0.01, 0.35)
        add(bass, x * 0.10, t0 + k * BEAT)
    if b >= 2:  # drums enter after the intro
        for k in range(4):
            n4 = int(0.3 * SR); tt4 = np.arange(n4) / SR
            f = 45 + 80 * np.exp(-tt4 * 30)
            kick = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt4 * 9)
            add(drums, kick * (0.30 if k in (0, 2) else 0.16), t0 + k * BEAT)
            if k in (1, 3):
                n5 = int(0.25 * SR)
                clap = bp(rng.standard_normal(n5), 900, 3500) * env_ad(n5, 0.002, 0.07)
                add(drums, clap * 0.10, t0 + k * BEAT)
            for hh in range(2):
                n6 = int(0.06 * SR)
                hat = hp(rng.standard_normal(n6), 7000) * env_ad(n6, 0.001, 0.018)
                add(drums, hat * (0.05 if hh else 0.03), t0 + k * BEAT + hh * BEAT / 2)

ir_n = int(1.8 * SR)
ir = rng.standard_normal(ir_n) * np.exp(-np.arange(ir_n) / SR / 0.45); ir = lp(ir, 5000); ir /= np.abs(ir).sum() / 6
wet = fftconvolve(pad + pluck, ir)[:N]
mono = pad + pluck + bass + drums + 0.25 * wet
d = int(0.012 * SR)
L = mono + 0.15 * np.roll(pluck, d); R = mono + 0.15 * np.roll(pluck, -d)
fade = np.minimum(1, t_all / 1.2) * np.minimum(1, np.maximum(0, (DUR - t_all) / 2.0))
mus = np.stack([L * fade, R * fade], 1)
mus /= np.abs(mus).max() / 0.8
wavfile.write("work/music.wav", SR, (mus * 32767).astype(np.int16))

# ---------------- SFX
def pop():
    n = int(0.12 * SR); tt = np.arange(n) / SR
    f = 500 + 1100 * (1 - np.exp(-tt * 60))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(n, 0.002, 0.035) * 0.9
def whoosh():
    n = int(0.45 * SR); tt = np.arange(n) / SR
    x = rng.standard_normal(n); out = np.zeros(n); seg = 512
    for i in range(0, n, seg):
        c = 500 + 3500 * (i / n) ** 1.5
        out[i:i + seg] = bp(x[i:i + seg + 0], c * 0.6, min(c * 1.6, 20000))[:len(out[i:i + seg])]
    e = np.sin(np.pi * np.minimum(1, tt / 0.45)) ** 2
    return lp(out * e, 8000) * 0.55
def click():
    n = int(0.03 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * 2200 * tt) * 0.6 + rng.standard_normal(n) * 0.3) * np.exp(-tt * 260) * 0.8
def ding():
    n = int(0.9 * SR); tt = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * tt) * np.exp(-tt * dcy) for f, a, dcy in ((1568, .5, 5), (2352, .25, 7), (3136, .12, 9)))
    return x * env_ad(n, 0.002, 10) * 0.35
gen = {"pop": pop, "whoosh": whoosh, "click": click, "ding": ding}
fx = np.zeros(N)
for s in P["sfx"]:
    add(fx, gen[s["type"]](), s["t"])
fx = np.stack([fx, fx], 1)
wavfile.write("work/sfx.wav", SR, (np.clip(fx, -1, 1) * 32767).astype(np.int16))
print("ok", DUR)
