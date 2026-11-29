#!/usr/bin/env python3
"""Reels монтаж: паузаларды кесу, субтитр, динамика (zoom), сапа жақсарту.

Қолданылуы:
  /opt/reels/bin/python tools/reels_edit.py input.mp4 output.mp4 [--lang kk] [--no-cut] [--no-subs]
                       [--no-zoom] [--accent FA7696] [--words 3] [--margin 0.12]
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

BIN = os.environ.get("REELS_BIN", "/opt/reels/bin")  # setup script осы жерге орнатады
W, H, FPS = 1080, 1920, 30


def run(cmd):
    print("+", " ".join(cmd[:6]), "..." if len(cmd) > 6 else "", flush=True)
    subprocess.run(cmd, check=True)


def probe_duration(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", path],
        check=True, capture_output=True, text=True).stdout
    return float(json.loads(out)["format"]["duration"])


def cut_pauses(src, dst, margin):
    run([os.path.join(BIN, "auto-editor"), src, "-o", dst, "--no-open",
         "--edit", "audio:threshold=0.04", "--margin", f"{margin}s",
         "-c:v", "libx264", "-b:v", "0", "--progress", "none"])


def transcribe(path, lang):
    os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
    from faster_whisper import WhisperModel
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "s16le", "-ac", "1",
                          "-ar", "16000", "-"], check=True, capture_output=True).stdout
    audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
    model = WhisperModel("large-v3", device="cpu", compute_type="int8")
    segs, _ = model.transcribe(audio, language=lang, word_timestamps=True,
                               vad_filter=True, beam_size=5)
    words = []
    for s in segs:
        for w in s.words or []:
            t = w.word.strip()
            if t:
                words.append((w.start, w.end, t))
    return words


def ass_time(t):
    t = max(t, 0)
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def ass_color(hex_rgb):
    r, g, b = hex_rgb[0:2], hex_rgb[2:4], hex_rgb[4:6]
    return f"&H00{b}{g}{r}".upper()


def build_ass(words, path, per_line, accent):
    acc = ass_color(accent)
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Inter Black,78,&H00FFFFFF,&H00FFFFFF,&H00221A1E,&H64000000,0,0,0,0,100,100,0,0,1,7,3,2,80,80,560,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    chunks = [words[i:i + per_line] for i in range(0, len(words), per_line)]
    for ci, ch in enumerate(chunks):
        c_start = ch[0][0]
        c_end = chunks[ci + 1][0][0] if ci + 1 < len(chunks) else ch[-1][1] + 0.3
        c_end = min(c_end, ch[-1][1] + 0.6)
        for wi, (ws, we, _) in enumerate(ch):
            s = c_start if wi == 0 else ws
            e = ch[wi + 1][0] if wi + 1 < len(ch) else c_end
            parts = []
            for k, (_, _, t) in enumerate(ch):
                t = t.upper().replace("{", "").replace("}", "")
                parts.append(f"{{\\c{acc}}}{t}{{\\c&H00FFFFFF&}}" if k == wi else t)
            pop = "{\\fscx88\\fscy88\\t(0,90,\\fscx100\\fscy100)}" if wi == 0 else ""
            lines.append(f"Dialogue: 0,{ass_time(s)},{ass_time(e)},Sub,,0,0,0,,{pop}{' '.join(parts)}")
    with open(path, "w", encoding="utf-8") as f:
        f.write(head + "\n".join(lines) + "\n")


def zoom_expr(words, per_line, dur):
    """Әр 2-ші фразада жұмсақ 'punch-in' (8%) — видео динамикалы көрінеді."""
    if not words:
        bounds = [i * 2.5 for i in range(int(dur / 2.5) + 1)]
    else:
        bounds = [words[i][0] for i in range(0, len(words), per_line)]
    terms = []
    for i in range(1, len(bounds), 2):
        a = bounds[i]; b = bounds[i + 1] if i + 1 < len(bounds) else dur
        terms.append(f"between(it,{a:.2f},{b:.2f})")
    return ("1+0.08*(" + "+".join(terms) + ")") if terms else "1"


def render(src, dst, ass, zexpr):
    vf = [
        f"scale={W}:{H}:force_original_aspect_ratio=increase", f"crop={W}:{H}",
        "hqdn3d=1.5:1.5:4:4",
        "eq=contrast=1.05:saturation=1.12:gamma=1.02",
        "unsharp=5:5:0.6:5:5:0.0",
        f"fps={FPS}",
    ]
    if zexpr != "1":
        vf += [f"zoompan=z='{zexpr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}"]
    if ass:
        vf += [f"ass={ass}"]
    af = "highpass=f=80,afftdn=nf=-25,acompressor=threshold=-18dB:ratio=3:attack=5:release=80,loudnorm=I=-14:TP=-1.5:LRA=9"
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src,
         "-vf", ",".join(vf), "-af", af,
         "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
         "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
         "-movflags", "+faststart", dst])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input"); ap.add_argument("output")
    ap.add_argument("--lang", default="kk")
    ap.add_argument("--no-cut", action="store_true")
    ap.add_argument("--no-subs", action="store_true")
    ap.add_argument("--no-zoom", action="store_true")
    ap.add_argument("--accent", default="FA7696")
    ap.add_argument("--words", type=int, default=3)
    ap.add_argument("--margin", type=float, default=0.12)
    a = ap.parse_args()

    tmp = tempfile.mkdtemp(prefix="reels_")
    cur = a.input
    if not a.no_cut:
        cut = os.path.join(tmp, "cut.mp4"); cut_pauses(cur, cut, a.margin); cur = cut
    words = [] if a.no_subs else transcribe(cur, a.lang)
    ass = None
    if words:
        ass = os.path.join(tmp, "subs.ass"); build_ass(words, ass, a.words, a.accent)
        with open(os.path.splitext(a.output)[0] + ".txt", "w", encoding="utf-8") as f:
            f.write(" ".join(w[2] for w in words) + "\n")
    z = "1" if a.no_zoom else zoom_expr(words, a.words, probe_duration(cur))
    render(cur, a.output, ass, z)
    print("Дайын:", a.output, f"({probe_duration(a.output):.1f} с)")


if __name__ == "__main__":
    sys.exit(main())
