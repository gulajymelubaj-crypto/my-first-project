"""Edit plan: pause cuts, time remap, subtitles, animated callouts, zoom beats, SFX cues.
Writes work/plan.json used by every later step."""
import json, re

SRC_DUR = 69.40
END = 69.30  # end of last word + breath

# Short pauses found by energy analysis (seconds, source timeline)
PAUSES = [(3.94, 4.15), (22.31, 22.5), (24.87, 25.13), (27.04, 27.25), (28.78, 28.99),
          (30.08, 30.28), (32.5, 32.7), (34.7, 34.88), (39.23, 39.44), (42.04, 42.22),
          (43.55, 43.76), (45.69, 45.94), (46.51, 46.74), (52.47, 52.77), (53.65, 53.84),
          (55.64, 55.86), (65.34, 65.55)]
PAD = 0.045

keep, cur = [], 0.0
for s, e in PAUSES:
    a, b = s + PAD, e - PAD
    if b - a >= 0.08:
        keep.append((cur, a)); cur = b
keep.append((cur, END))

def remap(t):
    acc = 0.0
    for a, b in keep:
        if t < a:
            return acc
        if t <= b:
            return acc + (t - a)
        acc += b - a
    return acc

DUR = round(sum(b - a for a, b in keep), 3)

# Subtitle chunks: (source start time, text). *x* = yellow, ~x~ = blue
CHUNKS = [
    (0.00, "*2027* жылы сенің"), (0.98, "праймың болғанын қаласаң,"),
    (2.62, "онда мен қазір айтатын"), (3.86, "дәл осы *3 әрекетті*"), (5.28, "міндетті түрде жаса!"),
    (6.42, "Ең *біріншісі* —"), (7.44, "өткен *2026* жылыңа"), (8.72, "~аудит~ жаса"),
    (10.26, "Осы жылы не істедім,"), (11.90, "қандай ~нәтижеге~ жеттім,"), (13.10, "қандай нәтижеге жетпедім,"),
    (14.60, "*табысым* артты ма,"), (15.46, "артқан жоқ па,"), (16.24, "өмірімде *өзгерістер* болды ма,"),
    (17.76, "қандай *жаман әдеттерден*"), (19.18, "арылдым,"), (19.70, "қандай *жетістіктерге* жеттім"),
    (20.94, "деген сияқты,"), (21.68, "өзіңнің бір жыл бұрынғы"), (23.38, "~версияңа~ қайта оралып,"),
    (24.88, "неге жеттің, неге жетпедің —"), (26.56, "бірінші ~аудит~ жаса."),
    (28.08, "*Екіншісі* —"), (28.72, "~нақты жоспар~ құр."),
    (30.06, "Оны өміріңнің нақты"), (31.30, "сфераларына қарай,"), (32.40, "~колесо баланса~ арқылы"),
    (33.70, "жасасаң болады."), (34.58, "Өміріңнің *8 сферасында*"), (36.66, "жету үшін қандай"),
    (37.54, "әрекеттер жасауға болады"), (38.82, "деген нақты жоспарларыңды"), (40.34, "құрсаң болады."),
    (41.18, "*Үшіншісі* —"), (41.92, "нақты жоспарың бойынша"), (43.44, "әрекет етуді"),
    (44.38, "*бүгіннен* бастап көр!"), (45.66, "Яғни біз жаңа жылды,"), (47.36, "жаңа кезеңді, жаңа айды,"),
    (49.22, "~дүйсенбіні~,"), (50.24, "айдың басын күтудің"), (51.48, "ешқандай ~қажеті жоқ~."),
    (52.42, "Әрбір күніміз —"), (53.60, "ол біздің ~жетістікке~"), (54.82, "жетуімізге *бір қадам*"),
    (56.44, "жасауға *жаңа мүмкіндік*"), (57.90, "болып табылады."), (58.56, "Сол үшін өзгерісті"),
    (59.80, "дәл осы видеоны"), (60.82, "көргеннен кейін"), (61.58, "*бастап кет!*"),
    (62.36, "Ал ~блогты~ қалай,"), (63.36, "неден бастарымды"), (64.10, "білмей жүрмін дейтін болсаң,"),
    (65.30, "менің жеке *разборыма*"), (66.34, "келсең болады,"), (66.98, "ол үшін директке"),
    (68.26, "*«РАЗБОР»* сөзін қалдыр!"),
]

subs = []
for i, (t, txt) in enumerate(CHUNKS):
    end = CHUNKS[i + 1][0] if i + 1 < len(CHUNKS) else END
    s, e = remap(t), remap(end)
    words = []
    for m in re.finditer(r"\*[^*]+\*|~[^~]+~|\S+", txt):
        tok = m.group(0)
        col = "y" if tok.startswith("*") else "b" if tok.startswith("~") else ""
        for w in tok.strip("*~").split():
            words.append({"w": w, "c": col})
    n = len(words)
    for k, w in enumerate(words):
        w["t"] = round(s + (e - s) * 0.85 * k / n, 3)
    subs.append({"s": round(s, 3), "e": round(e, 3), "words": words})

# Big animated callouts beside the face (source time, kind, big text, label, icon, hold seconds)
CALL = [
    (0.00, "year", "2027", "ПРАЙМ ЖЫЛ", "star", 2.4),
    (4.52, "num", "3", "ӘРЕКЕТ", "spark", 1.8),
    (6.82, "num", "1", "АУДИТ", "check", 1.0),
    (7.90, "year", "2026", "АУДИТ", "check", 1.7),
    (28.08, "num", "2", "ЖОСПАР", "target", 2.4),
    (35.58, "num", "8", "СФЕРА", "wheel", 2.6),
    (41.18, "num", "3", "ӘРЕКЕТ", "rocket", 2.6),
    (55.46, "num", "1", "ҚАДАМ", "step", 2.0),
    (68.26, "cta", "РАЗБОР", "ДИРЕКТКЕ ЖАЗ", "chat", 1.2),
]
callouts = [{"t": round(remap(t), 3), "kind": k, "big": b, "label": l, "icon": ic,
             "hold": h} for t, k, b, l, ic, h in CALL]

# Step tracker (1 аудит / 2 жоспар / 3 әрекет)
steps = {"start": round(remap(6.42), 3), "end": round(remap(52.42), 3),
         "marks": [round(remap(6.42), 3), round(remap(28.08), 3), round(remap(41.18), 3)]}

hook = {"s": 0.0, "e": round(remap(6.2), 3), "title": "2027-ні өз жылың ет", "sub": "міндетті 3 әрекет"}

# Zoom: alternate framing at every jump cut + punch-ins on accents
zoom = []
acc, lv = 0.0, [1.0, 1.12, 1.04, 1.16]
for i, (a, b) in enumerate(keep):
    zoom.append({"t": round(acc, 3), "z": lv[i % len(lv)]})
    acc += b - a
punch = [round(c["t"], 3) for c in callouts] + [round(remap(t), 3) for t in (44.38, 61.58)]

# SFX cues
sfx = []
for c in callouts:
    sfx.append({"t": max(0, c["t"] - 0.12), "type": "whoosh"})
    sfx.append({"t": c["t"] + 0.02, "type": "pop"})
for t in steps["marks"]:
    sfx.append({"t": t + 0.05, "type": "click"})
for t in (44.38, 61.58, 19.70, 56.44):
    sfx.append({"t": remap(t), "type": "ding"})

plan = {"keep": keep, "dur": DUR, "subs": subs, "callouts": callouts, "steps": steps,
        "hook": hook, "zoom": zoom, "punch": punch, "sfx": sfx}
json.dump(plan, open("work/plan.json", "w"), ensure_ascii=False, indent=1)
print("segments", len(keep), "duration", DUR)
