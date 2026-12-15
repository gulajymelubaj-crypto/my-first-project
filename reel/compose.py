"""Compose final picture: upscale 720p -> 1080x1920, jump-cut zoom + punch-ins, colour grade,
alpha-blend the rendered overlay frames. Usage: python3 compose.py [test t1,t2,...]"""
import json, subprocess, sys, os
import numpy as np, cv2

P = json.load(open("work/plan.json"))
FPS, W, H = 30, 1080, 1920
SW, SH = 720, 1280
AX, AY = 0.47, 0.34          # zoom anchor: face centre in source
BASE = W / SW

def zoom_at(t):
    z = 1.0
    for k in P["zoom"]:
        if t >= k["t"]:
            z = k["z"]
    for p in P["punch"]:
        d = t - p
        if -0.12 < d < 0.7:
            up = min(1, (d + 0.12) / 0.12)
            down = 1 if d < 0.15 else max(0, 1 - (d - 0.15) / 0.55)
            z *= 1 + 0.07 * up * down * down
    return z

# grade: gentle S-curve + warmth + saturation
x = np.arange(256) / 255.0
curve = np.clip(x + 0.08 * np.sin((x - 0.5) * np.pi) * (1 - abs(x - 0.5) * 0.6), 0, 1)
LUT = (curve * 255).astype(np.uint8)
LUT_B = np.clip(LUT.astype(int) - 3, 0, 255).astype(np.uint8)
LUT_R = np.clip(LUT.astype(int) + 4, 0, 255).astype(np.uint8)

def grade(img):
    b, g, r = cv2.split(img)
    img = cv2.merge([cv2.LUT(b, LUT_B), cv2.LUT(g, LUT), cv2.LUT(r, LUT_R)])
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.12, 0, 255)
    img = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
    blur = cv2.GaussianBlur(img, (0, 0), 1.6)
    return cv2.addWeighted(img, 1.35, blur, -0.35, 0)

def frame_out(src, t, idx):
    s = BASE * zoom_at(t)
    ax, ay = AX * SW, AY * SH
    tx = W / 2 - ax * s
    ty = H * 0.40 - ay * s
    tx = min(0, max(W - SW * s, tx)); ty = min(0, max(H - SH * s, ty))
    M = np.float32([[s, 0, tx], [0, s, ty]])
    img = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    img = grade(img)
    ov = cv2.imread(f"work/ov/{idx:05d}.png", cv2.IMREAD_UNCHANGED)
    if ov is not None:
        a = ov[..., 3:4].astype(np.float32) / 255.0
        img = (img.astype(np.float32) * (1 - a) + ov[..., :3].astype(np.float32) * a).astype(np.uint8)
    return img

def frames():
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", "work/cut.mov", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                         stdout=subprocess.PIPE)
    n = SW * SH * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        yield np.frombuffer(b, np.uint8).reshape(SH, SW, 3)

if len(sys.argv) > 2 and sys.argv[1] == "test":
    want = {round(float(t) * FPS) for t in sys.argv[2].split(",")}
    for i, f in enumerate(frames()):
        if i in want:
            cv2.imwrite(f"work/test_{i:05d}.jpg", frame_out(f, i / FPS, i))
    sys.exit()

nmax = int(P["dur"] * FPS)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                        "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "16",
                        "-pix_fmt", "yuv420p", "-profile:v", "high", "work/video.mp4"], stdin=subprocess.PIPE)
for i, f in enumerate(frames()):
    if i >= nmax:
        break
    enc.stdin.write(frame_out(f, i / FPS, i).tobytes())
    if i % 300 == 0:
        print("frame", i, flush=True)
enc.stdin.close(); enc.wait()
print("done")
