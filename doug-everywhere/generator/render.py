"""Render 'I Gave One Face 15 Lives' as an animated video."""
import math, os, random, subprocess, sys, json
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance
from multiprocessing import Pool

from scenes import SCENES
from doug import draw_doug, COSTUMES, Pen, OUT, shade

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "fonts")
W, H, FPS = 1920, 1080, 30
LEAD, TAIL = 0.55, 1.35
BG_SS = 2
LIVES = ["cave", "egypt", "rome", "viking", "knight", "renaissance", "pirate", "west", "jazz",
         "diner", "aerobics", "emo", "today", "robot", "space"]

def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)

CAP = font("LuckiestGuy.ttf", 66)
ERA = font("LuckiestGuy.ttf", 74)
SMALL = font("LuckiestGuy.ttf", 40)
BIG = font("LuckiestGuy.ttf", 190)
BRIC = font("Bricolage.ttf", 44)


def vo_info(key):
    path = os.path.join(HERE, "vo", key + ".wav")
    if not os.path.exists(path):
        return None, 0.0
    a, sr = sf.read(path)
    return a, len(a) / sr


def scene_duration(s):
    if s["key"] == "title":
        return 2.6
    if s["key"] == "end":
        return 6.5
    _, d = vo_info(s["key"])
    extra = 1.6 if s["key"] == "space" else 0
    return LEAD + d + TAIL + extra


def mouth_track(key, n_frames):
    a, d = vo_info(key)
    track = [False] * n_frames
    if a is None:
        return track
    sr = len(a) / d
    hop = int(sr / FPS)
    rms = [float(np.sqrt(np.mean(a[i * hop:(i + 1) * hop] ** 2))) if i * hop < len(a) else 0 for i in range(int(d * FPS) + 1)]
    thr = max(rms) * 0.22
    off = int(LEAD * FPS)
    for i, v in enumerate(rms):
        if off + i < n_frames:
            track[off + i] = v > thr and (i % 5 != 4)  # flap
    return track


# ---------------------------------------------------------------- backgrounds
def grad(p, top, bot, y0=0, y1=1080):
    for y in range(y0, y1, 4):
        t = (y - y0) / max(1, (y1 - y0))
        c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        p.d.rectangle([0, y * p.s, 1920 * p.s, (y + 4) * p.s], fill=c)


def bg(key):
    img = Image.new("RGB", (W * BG_SS, H * BG_SS), (30, 30, 40))
    p = Pen(img, BG_SS)
    rnd = random.Random(key)
    if key in ("open", "today"):
        p.r(-10, -10, 1930, 1090, (205, 214, 226), ow=0)
        p.r(-10, 760, 1930, 1090, (150, 115, 85), ow=0)
        p.r(1180, 160, 1480, 380, (240, 240, 235), rad=4, ow=8, oc=(60, 50, 40))
        p.poly([(1200, 360), (1290, 250), (1350, 320), (1400, 270), (1460, 360)], (120, 170, 120), ow=0)
        p.e(1250, 220, 26, 26, (250, 200, 60), ow=0)
        p.r(380, 560, 1540, 900, (196, 170, 140), rad=60)
        p.r(330, 620, 470, 900, (180, 152, 122), rad=40)
        p.r(1450, 620, 1590, 900, (180, 152, 122), rad=40)
        p.l([(260, 900), (260, 330)], (60, 50, 40), 10)
        p.poly([(190, 330), (330, 330), (300, 230), (220, 230)], (250, 230, 180))
        if key == "today":
            p.e(960, 470, 420, 420, (255, 255, 255), ow=0)
            p.e(960, 470, 370, 370, (205, 214, 226), ow=0)
            p.r(0, 860, 1920, 1090, (90, 70, 55), ow=0)
            p.r(1180, 700, 1700, 880, (40, 40, 48), rad=14)
            p.r(1210, 720, 1670, 860, (110, 170, 240), rad=6, ow=0)
            p.text((1440, 790), "REC ● 00:02:08", font("LuckiestGuy.ttf", 34 * BG_SS), (255, 255, 255))
    elif key == "title":
        p.r(-10, -10, 1930, 1090, (224, 161, 0), ow=0)
        for i in range(0, 2400, 120):
            p.poly([(i, 0), (i + 60, 0), (i - 540, 1080), (i - 600, 1080)], (232, 175, 30), ow=0)
    elif key == "cave":
        grad(p, (40, 26, 20), (90, 55, 35))
        p.poly([(0, 0), (1920, 0), (1920, 260), (1600, 180), (1300, 260), (1000, 160), (700, 240), (300, 150), (0, 250)], (25, 16, 12), ow=0)
        p.r(-10, 860, 1930, 1090, (70, 45, 30), ow=0)
        p.e(1520, 900, 140, 40, (40, 30, 25), ow=0)
        for k in range(5):
            x = 1440 + k * 35
            p.l([(x, 900), (x + 30, 860)], (100, 70, 40), 14)
        # wall paintings
        c = (190, 110, 70)
        p.l([(260, 420), (420, 420)], c, 8); p.e(340, 400, 80, 40, c, ow=0)
        p.l([(280, 440), (280, 500)], c, 8); p.l([(400, 440), (400, 500)], c, 8)
        p.l([(500, 380), (500, 480)], c, 6); p.e(500, 370, 14, 14, c, ow=0)
    elif key == "egypt":
        grad(p, (250, 190, 110), (255, 230, 170), 0, 760)
        p.e(1650, 200, 90, 90, (255, 240, 180), ow=0)
        p.r(-10, 740, 1930, 1090, (230, 190, 120), ow=0)
        # crooked pyramid
        p.poly([(1150, 780), (1800, 780), (1640, 260)], (210, 160, 90))
        for y in range(330, 780, 55):
            t = (y - 260) / 520
            p.l([(1640 - 490 * t, y), (1640 + 160 * t, y)], (180, 130, 70), 4)
        p.poly([(160, 780), (560, 780), (360, 480)], (215, 170, 100))
    elif key == "rome":
        grad(p, (130, 180, 235), (200, 225, 250), 0, 620)
        p.r(-10, 300, 1930, 760, (210, 180, 140), ow=0)
        for i in range(-1, 14):
            x = i * 150 + 40
            p.r(x, 380, x + 100, 560, (150, 110, 80), rad=50, ow=0)
            p.r(x + 10, 610, x + 90, 740, (150, 110, 80), rad=40, ow=0)
        p.r(-10, 300, 1930, 340, (190, 160, 120), ow=0)
        for i in range(60):
            x = rnd.randint(0, 1920); y = rnd.randint(330, 370)
            p.e(x, y, 9, 9, rnd.choice([(200, 60, 60), (60, 90, 200), (240, 240, 240), (60, 160, 80)]), ow=0)
        p.r(-10, 760, 1930, 1090, (225, 195, 145), ow=0)
    elif key == "viking":
        grad(p, (70, 80, 100), (130, 140, 160), 0, 650)
        p.poly([(0, 300), (300, 200), (700, 320), (1100, 220), (1500, 330), (1920, 240), (1920, 650), (0, 650)], (90, 100, 120), ow=0)
    elif key == "knight":
        grad(p, (150, 190, 235), (210, 230, 250), 0, 700)
        p.r(1250, 160, 1920, 800, (150, 150, 160), ow=0)
        for x in range(1250, 1920, 110):
            p.r(x, 110, x + 60, 170, (150, 150, 160), ow=0)
        p.r(1480, 520, 1680, 800, (60, 40, 30), rad=100, ow=0)
        p.r(1180, 60, 1300, 800, (140, 140, 152), ow=0)
        p.poly([(1170, 60), (1240, -60), (1310, 60)], (60, 70, 140), ow=0)
        p.r(-10, 760, 1930, 1090, (110, 160, 80), ow=0)
    elif key == "renaissance":
        grad(p, (70, 40, 30), (110, 70, 45))
        p.r(-10, 820, 1930, 1090, (60, 40, 28), ow=0)
        p.r(80, 120, 520, 620, (140, 100, 60), rad=6, ow=10, oc=(200, 160, 60))
        p.e(300, 330, 130, 160, (90, 70, 50), ow=0)
        # easel
        p.l([(1380, 980), (1500, 360)], (120, 80, 45), 18)
        p.l([(1720, 980), (1600, 360)], (120, 80, 45), 18)
        p.l([(1550, 360), (1550, 1000)], (120, 80, 45), 18)
        p.r(1330, 380, 1770, 760, (245, 235, 210), rad=4, ow=8, oc=(120, 80, 45))
    elif key == "pirate":
        grad(p, (110, 200, 240), (190, 235, 250), 0, 640)
        p.r(-10, 600, 1930, 760, (40, 140, 190), ow=0)
        p.r(-10, 740, 1930, 1090, (240, 215, 160), ow=0)
        p.l([(1550, 760), (1600, 330)], (130, 90, 50), 34)
        for a in range(0, 360, 60):
            r = math.radians(a + 20)
            p.poly([(1600, 330), (1600 + 230 * math.cos(r), 330 + 120 * math.sin(r) + 60), (1600 + 150 * math.cos(r + 0.3), 330 + 80 * math.sin(r + 0.3))], (60, 150, 70), ow=0)
        p.r(1250, 760, 1520, 920, (130, 80, 40), rad=12)
        p.r(1250, 700, 1520, 780, (150, 95, 50), rad=30)
        p.r(1370, 760, 1400, 810, (220, 180, 60), rad=4)
    elif key == "west":
        grad(p, (255, 140, 80), (255, 210, 140), 0, 720)
        p.e(960, 700, 220, 220, (255, 230, 150), ow=0)
        p.r(-10, 700, 1930, 1090, (210, 150, 90), ow=0)
        p.r(80, 330, 600, 760, (150, 95, 55))
        p.r(60, 300, 620, 360, (120, 75, 40))
        p.text((340, 330), "SALOON", font("LuckiestGuy.ttf", 46 * BG_SS), (255, 230, 170))
        p.r(260, 520, 420, 760, (90, 55, 30), rad=4)
        p.l([(1650, 780), (1650, 470)], (70, 140, 70), 60)
        p.l([(1650, 620), (1560, 620), (1560, 540)], (70, 140, 70), 40)
        p.l([(1650, 580), (1740, 580), (1740, 500)], (70, 140, 70), 40)
    elif key == "jazz":
        p.r(-10, -10, 1930, 1090, (60, 45, 40), ow=0)
        for x in range(0, 1920, 80):
            p.r(x, 0, x + 40, 760, (75, 55, 48), ow=0)
        p.r(-10, 760, 1930, 1090, (40, 30, 28), ow=0)
        p.e(1550, 250, 80, 80, (240, 220, 160), ow=0)
        p.l([(1550, 0), (1550, 170)], (20, 20, 20), 6)
        p.r(1350, 600, 1800, 760, (30, 25, 25), rad=10)
        for x in range(1380, 1780, 50):
            p.r(x, 610, x + 36, 700, (240, 240, 235), rad=2, ow=0)
    elif key == "diner":
        p.r(-10, -10, 1930, 1090, (160, 225, 220), ow=0)
        p.r(-10, 200, 1930, 230, (220, 40, 50), ow=0)
        p.text((1300, 120), "DOUG'S", font("LuckiestGuy.ttf", 90 * BG_SS), (220, 40, 50))
        p.text((1300, 300), "SOUP CONES 5¢", font("LuckiestGuy.ttf", 44 * BG_SS), (40, 40, 50))
        for y in range(760, 1090, 60):
            for x in range(0, 1920, 60):
                if ((x // 60) + (y // 60)) % 2:
                    p.r(x, y, x + 60, y + 60, (30, 30, 34), ow=0)
                else:
                    p.r(x, y, x + 60, y + 60, (245, 245, 245), ow=0)
        p.r(-10, 620, 1930, 780, (220, 40, 50), ow=0)
        p.r(-10, 600, 1930, 640, (200, 200, 210), ow=0)
    elif key == "aerobics":
        grad(p, (40, 10, 80), (230, 60, 170), 0, 700)
        p.e(960, 560, 300, 300, (255, 160, 60), ow=0)
        for k in range(6):
            p.r(-10, 500 + k * 40, 1930, 512 + k * 40 + k * 3, (40 + k * 10, 10, 80), ow=0)
        p.r(-10, 700, 1930, 1090, (30, 10, 60), ow=0)
    elif key == "emo":
        p.r(-10, -10, 1930, 1090, (45, 40, 60), ow=0)
        p.r(130, 160, 470, 600, (20, 20, 25), ow=0)
        p.text((300, 300), "MY", font("LuckiestGuy.ttf", 70 * BG_SS), (200, 30, 40))
        p.text((300, 400), "FEELINGS", font("LuckiestGuy.ttf", 56 * BG_SS), (200, 30, 40))
        p.text((300, 500), "TOUR '06", font("LuckiestGuy.ttf", 40 * BG_SS), (230, 230, 230))
        p.r(1420, 140, 1800, 520, (20, 22, 40), rad=4, ow=10, oc=(90, 80, 70))
        p.e(1700, 240, 40, 40, (230, 230, 220), ow=0)
        p.r(-10, 820, 1930, 1090, (60, 30, 70), ow=0)
    elif key == "robot":
        grad(p, (10, 10, 40), (60, 20, 90), 0, 800)
        for i in range(14):
            x = i * 145 - 20; h = rnd.randint(250, 650)
            p.r(x, 800 - h, x + 125, 820, (25 + i % 3 * 10, 25, 60), ow=0)
        p.r(-10, 800, 1930, 1090, (20, 20, 40), ow=0)
        p.l([(0, 870), (1920, 870)], (0, 230, 255), 4)
    elif key in ("space", "end"):
        p.r(-10, -10, 1930, 1090, (8, 8, 20), ow=0)
        p.e(1600, 220, 140, 140, (90, 70, 150), ow=0)
        p.e(1600, 220, 230, 40, (0, 0, 0), ow=0)
        p.arc(1600, 220, 230, 40, 0, 180, (180, 160, 230), 8)
    return img.resize((W, H), Image.LANCZOS)


# ---------------------------------------------------------------- per-frame bits
def stars(d, t, seed=3, n=220):
    r = random.Random(seed)
    for i in range(n):
        x, y = r.randint(0, W), r.randint(0, H); ph = r.random() * 6
        b = int(140 + 115 * (0.5 + 0.5 * math.sin(t * 3 + ph)))
        s = r.choice([1, 1, 2, 3])
        d.ellipse([x - s, y - s, x + s, y + s], fill=(b, b, b))


def flame(d, x, y, t, scale=1.0):
    for k, (col, sz) in enumerate([((255, 120, 20), 1.0), ((255, 200, 40), 0.65), ((255, 250, 200), 0.32)]):
        f = 1 + 0.15 * math.sin(t * 25 + k * 2)
        w = 42 * sz * scale; h = 110 * sz * scale * f
        sway = 10 * math.sin(t * 13 + k)
        d.polygon([(x - w, y), (x + sway, y - h), (x + w, y), (x, y + w * 0.6)], fill=col)


def caption_layer(line, t_rel, dur):
    """Karaoke caption: returns RGBA image (W x 260) or None."""
    if not line or t_rel < 0:
        return None
    words = line.split()
    lens = [len(w) + 1 for w in words]
    tot = sum(lens)
    acc, idx = 0, len(words)
    pr = min(1.0, max(0.0, t_rel / dur))
    for i, L in enumerate(lens):
        acc += L
        if acc / tot >= pr:
            idx = i; break
    layer = Image.new("RGBA", (W, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    lines, cur = [], []
    for i, w in enumerate(words):
        test = " ".join(words[j] for j in cur + [i])
        if d.textlength(test.upper(), font=CAP) + 42 * len(cur) > 1640 and cur:
            lines.append(cur); cur = [i]
        else:
            cur.append(i)
    lines.append(cur)
    lines = lines[-3:]
    y = 300 - 84 * len(lines) + 6
    for ln in lines:
        txt = [words[i].upper() for i in ln]
        total = sum(d.textlength(w, font=CAP) for w in txt) + 42 * (len(txt) - 1)
        x = (W - total) / 2
        for i, wtxt in zip(ln, txt):
            col = (255, 200, 40) if i == idx and t_rel <= dur else (255, 255, 255)
            d.text((x, y), wtxt, font=CAP, fill=col, stroke_width=8, stroke_fill=(20, 15, 25))
            x += d.textlength(wtxt, font=CAP) + 42
        y += 84
    return layer


def era_tag(frame, era, t, life):
    if not era:
        return
    k = min(1, t / 0.25)
    sc = 0.4 + 0.6 * (1 - (1 - k) ** 3) + (0.08 * math.sin(k * math.pi) if k < 1 else 0)
    tmp = Image.new("RGBA", (760, 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    tw = d.textlength(era, font=ERA)
    d.rounded_rectangle([10, 30, tw + 70, 150], radius=14, fill=(224, 161, 0), outline=(20, 15, 25), width=6)
    d.text((40, 92), era, font=ERA, fill=(20, 15, 25), anchor="lm")
    tmp = tmp.rotate(4, resample=Image.BICUBIC, expand=False)
    tmp = tmp.resize((max(1, int(760 * sc)), max(1, int(200 * sc))), Image.BICUBIC)
    frame.paste(tmp, (50, 40), tmp)
    if life:
        d2 = ImageDraw.Draw(frame)
        txt = f"LIFE {life}/15"
        d2.text((W - 60, 90), txt, font=SMALL, fill=(255, 255, 255), anchor="rm", stroke_width=6, stroke_fill=(20, 15, 25))


def gray_grain(img, t):
    g = ImageOps.grayscale(img)
    g = ImageEnhance.Contrast(g).enhance(1.2)
    arr = np.asarray(g).astype(np.int16)
    noise = np.random.default_rng(int(t * 1000)).integers(-22, 22, arr.shape, dtype=np.int16)
    flick = int(10 * math.sin(t * 40))
    arr = np.clip(arr + noise + flick, 0, 255).astype(np.uint8)
    out = Image.fromarray(arr).convert("RGB")
    out = ImageEnhance.Color(out).enhance(1)
    # sepia-ish
    r, g2, b = out.split()
    return Image.merge("RGB", (r.point(lambda v: min(255, int(v * 1.07))), g2, b.point(lambda v: int(v * 0.88))))


def vhs(img, t):
    arr = np.asarray(img).astype(np.int16)
    arr[::4] = (arr[::4] * 0.78).astype(np.int16)
    shift = 6
    out = arr.copy()
    out[:, shift:, 0] = arr[:, :-shift, 0]
    band = int((t * 300) % H)
    out[band:band + 18] = np.clip(out[band:band + 18] + 35, 0, 255)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


# ---------------------------------------------------------------- scene renderer
def render_scene(idx):
    s = SCENES[idx]
    key = s["key"]
    dur = scene_duration(s)
    n = int(round(dur * FPS))
    _, vod = vo_info(key)
    base = bg(key)
    cos = COSTUMES[key]
    sprites = {(e, m): draw_doug(cos, e, m) for e in (True, False) for m in (True, False)}
    mouths = mouth_track(key, n)
    life = LIVES.index(key) + 1 if key in LIVES else 0
    dx = {"rome": 420, "knight": 360, "renaissance": 420, "west": 760, "pirate": 520, "egypt": 340,
          "diner": 600}.get(key, 660)
    out = os.path.join(HERE, "seg", f"{idx:02d}.mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                           "-crf", "19", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    rnd = random.Random(idx)
    for f in range(n):
        t = f / FPS
        tv = t - LEAD
        frame = base.copy()
        d = ImageDraw.Draw(frame)
        blink = (f % 95) in (0, 1, 2, 3) and f > 10
        mouth = mouths[f]
        spr = sprites[(not blink, mouth)]
        bob = int(6 * math.sin(t * 2.4))
        x, y = dx, 330 + bob
        rot = 0
        pre = []  # things behind doug

        if key == "title":
            k = min(1, t / 0.35)
            sc = 1 - (1 - k) ** 3
            for txt, yy, fs in [("I GAVE ONE FACE", 300, 120), ("15 LIVES", 520, 260)]:
                ft = font("LuckiestGuy.ttf", max(1, int(fs * (0.5 + 0.5 * sc))))
                d.text((780, yy), txt, font=ft, fill=(255, 255, 255), anchor="mm", stroke_width=12, stroke_fill=(20, 15, 25))
            d.text((780, 760), "(it went badly)", font=BRIC, fill=(20, 15, 25), anchor="mm")
            x, y = 1250, 360 + bob
        elif key == "cave":
            for k in range(3):
                flame(d, 1500 + k * 40, 880, t + k, 0.8)
        elif key == "egypt":
            if tv > 1.5:
                ft = min(1.0, (tv - 1.5) / 1.4)
                bx = 1640 - 120 * ft - 30; by = 300 + 470 * ft ** 2
                d.rectangle([bx, by, bx + 70, by + 45], fill=(190, 140, 75), outline=OUT, width=4)
        elif key == "rome":
            lx, ly = 1180, 560 + int(5 * math.sin(t * 3 + 1))
            d.ellipse([lx - 230, ly + 120, lx + 260, ly + 640], fill=(230, 170, 70), outline=OUT, width=5)
            d.line([(lx + 240, ly + 380), (lx + 360, ly + 260)], fill=(230, 170, 70), width=22)
            d.ellipse([lx + 335, ly + 225, lx + 385, ly + 275], fill=(170, 95, 35), outline=OUT, width=4)
            d.ellipse([lx - 200, ly - 190, lx + 200, ly + 200], fill=(170, 95, 35), outline=OUT, width=5)
            d.ellipse([lx - 130, ly - 120, lx + 130, ly + 140], fill=(230, 170, 70), outline=OUT, width=5)
            d.ellipse([lx - 70, ly - 40, lx - 40, ly - 10], fill=(30, 25, 20))
            d.ellipse([lx + 40, ly - 40, lx + 70, ly - 10], fill=(30, 25, 20))
            d.polygon([(lx - 25, ly + 30), (lx + 25, ly + 30), (lx, ly + 55)], fill=(80, 50, 40))
            mo = 12 + int(10 * abs(math.sin(t * 5))) if tv > 2.5 else 6
            d.ellipse([lx - 40, ly + 70, lx + 40, ly + 70 + mo * 2], fill=(110, 40, 40), outline=OUT, width=3)
            if tv > 3.2:
                d.text((lx + 230, ly - 160), "♥", font=font("LuckiestGuy.ttf", 90), fill=(230, 50, 70), anchor="mm")
        elif key == "viking":
            rot = 3.5 * math.sin(t * 2.2)
        elif key == "knight":
            gx = 1650 - min(1, max(0, tv) / 3.0) * 420
            gy = 820 + int(10 * abs(math.sin(t * 12)))
            d.ellipse([gx - 110, gy - 60, gx + 110, gy + 80], fill=(250, 250, 250), outline=OUT, width=5)
            d.rounded_rectangle([gx - 120, gy - 260, gx - 75, gy - 20], radius=22, fill=(250, 250, 250), outline=OUT, width=5)
            d.ellipse([gx - 150, gy - 300, gx - 50, gy - 210], fill=(250, 250, 250), outline=OUT, width=5)
            d.polygon([(gx - 150, gy - 262), (gx - 215, gy - 250), (gx - 150, gy - 238)], fill=(255, 150, 30), outline=OUT)
            d.ellipse([gx - 128, gy - 275, gx - 112, gy - 259], fill=(20, 20, 20))
            d.line([(gx - 20, gy + 75), (gx - 20, gy + 140)], fill=(255, 150, 30), width=8)
            d.line([(gx + 30, gy + 75), (gx + 30, gy + 140)], fill=(255, 150, 30), width=8)
            if int(t * 3) % 2 == 0:
                d.text((gx - 60, gy - 380), "HONK!", font=SMALL, fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=(20, 15, 25))
            x = dx - int(max(0, tv - 2.0) * 120)
        elif key == "renaissance":
            if tv > 2.2:
                hx, hy = 1550, 590
                c = (130, 80, 40)
                d.ellipse([hx - 130, hy - 50, hx + 110, hy + 50], fill=c)
                d.ellipse([hx + 70, hy - 120, hx + 170, hy - 50], fill=c)
                d.line([(hx + 80, hy - 60), (hx + 60, hy - 10)], fill=c, width=40)
                for lx2 in (hx - 100, hx - 60, hx + 40, hx + 80):
                    d.line([(lx2, hy + 30), (lx2, hy + 140)], fill=c, width=16)
                d.line([(hx - 130, hy - 20), (hx - 170, hy + 60)], fill=(60, 40, 20), width=12)
            else:
                d.text((1550, 570), "?", font=font("LuckiestGuy.ttf", 160), fill=(200, 190, 170), anchor="mm")
        elif key == "pirate":
            pass
        elif key == "west":
            tx = -200 + (t / dur) * 2400
            ty = 900 - abs(math.sin(t * 4)) * 60
            r = 70
            for a in range(0, 360, 30):
                ra = math.radians(a + t * 400)
                d.line([(tx, ty), (tx + r * math.cos(ra), ty + r * math.sin(ra))], fill=(150, 110, 60), width=5)
            d.ellipse([tx - r, ty - r, tx + r, ty + r], outline=(150, 110, 60), width=6)
        elif key == "aerobics":
            bob = int(40 * abs(math.sin(t * 7)))
            y = 350 - bob
            for k in range(8):
                yy = 700 + ((k * 50 + t * 120) % 400)
                d.line([(0, yy), (W, yy)], fill=(255, 60, 200), width=2)
            for k in range(-10, 11):
                d.line([(960 + k * 40, 700), (960 + k * 220, 1080)], fill=(255, 60, 200), width=2)
        elif key == "emo":
            r2 = random.Random(f // 2)
            for k in range(40):
                rx, ry = r2.randint(1420, 1800), r2.randint(140, 520)
                d.line([(rx, ry), (rx - 6, ry + 26)], fill=(140, 160, 220), width=2)
        elif key == "robot":
            for k in range(30):
                rr = random.Random(k)
                if (int(t * 2) + k) % 3:
                    wx, wy = rr.randint(0, W), rr.randint(300, 780)
                    d.rectangle([wx, wy, wx + 14, wy + 20], fill=(255, 220, 90) if k % 2 else (0, 230, 255))
            if tv > 3.0:
                for k in range(3):
                    st = (tv - 3.0) * 1.5 + k * 0.3
                    sx = 960 + 160 + k * 20; sy = 520 - st * 160
                    rr2 = 25 + st * 30
                    d.ellipse([sx - rr2, sy - rr2, sx + rr2, sy + rr2], fill=(220, 220, 230))
        elif key == "space":
            stars(d, t)
            pass
        elif key == "end":
            stars(d, t)

        # ---- place doug
        if key == "space":
            prog = max(0, (t - (LEAD + vod * 0.55)) / (dur - LEAD - vod * 0.55))
            sc = max(0.03, 1 - 0.97 * min(1, prog) ** 0.7)
            sw, sh = int(600 * sc), int(760 * sc)
            spr2 = spr.resize((sw, sh), Image.BICUBIC).rotate(8 * math.sin(t), expand=True, resample=Image.BICUBIC)
            cx, cy = 960, 520 + int(14 * math.sin(t * 1.3))
            frame.paste(spr2, (cx - spr2.width // 2, cy - spr2.height // 2), spr2)
        elif key == "end":
            spr2 = spr.resize((360, 456), Image.BICUBIC)
            frame.paste(spr2, (1420, 600 + bob), spr2)
        else:
            frame.paste(spr, (x, y), spr)
        d = ImageDraw.Draw(frame)

        # ---- things in front of doug
        if key == "cave":
            hx, hy = x + 495, y + 510
            flame(d, hx, hy, t, 1.1)
            if tv > 2.6:
                flame(d, x + 150, y + 620, t + 3, 0.7)
                for k in range(4):
                    ph = (t * 0.8 + k * 0.25) % 1
                    rr = 20 + ph * 50
                    cxs, cys = x + 150 + k * 10, y + 560 - ph * 260
                    d.ellipse([cxs - rr, cys - rr, cxs + rr, cys + rr], fill=(110, 105, 100))
        elif key == "viking":
            for k in range(3):
                yy = 820 + k * 70
                pts = [(xx, yy + 30 * math.sin(xx / 120 + t * 2.5 + k)) for xx in range(-40, W + 80, 40)]
                d.polygon(pts + [(W + 80, H + 10), (-40, H + 10)], fill=(30 + k * 15, 70 + k * 20, 110 + k * 20))
            d.polygon([(250, 880 + 20 * math.sin(t * 2.2)), (1650, 880 - 20 * math.sin(t * 2.2)), (1500, 1000), (400, 1000)], fill=(120, 75, 40), outline=OUT)
            for sx in range(330, 1600, 130):
                d.ellipse([sx - 45, 870, sx + 45, 960], fill=(200, 50, 40), outline=OUT, width=4)
                d.ellipse([sx - 12, 903, sx + 12, 927], fill=(230, 200, 90))
        elif key == "pirate":
            if tv < 2.3:
                cx2, cy2, ang = x + 455, y + 590, 10
            else:
                k = tv - 2.3
                cx2, cy2, ang = x + 455 + k * 520, y + 590 - k * 260 + 40 * math.sin(k * 6), 10 + k * 300
            cp = Image.new("RGBA", (220, 120), (0, 0, 0, 0))
            cd = ImageDraw.Draw(cp)
            cd.rectangle([4, 4, 216, 116], fill=(255, 250, 235), outline=(20, 15, 25), width=5)
            cd.rectangle([14, 14, 206, 106], outline=(200, 60, 60), width=3)
            cd.text((110, 60), "10% OFF", font=font("LuckiestGuy.ttf", 40), fill=(200, 60, 60), anchor="mm")
            cp = cp.rotate(ang, expand=True, resample=Image.BICUBIC)
            frame.paste(cp, (int(cx2 - cp.width / 2), int(cy2 - cp.height / 2)), cp)
            if tv < 2.3:
                d.ellipse([x + 455 - 34, y + 650 - 32, x + 455 + 34, y + 650 + 32], fill=(241, 199, 163), outline=OUT, width=4)
        elif key == "diner" and tv > 1.0:
            for k in range(2):
                ph = ((tv - 1) * 0.7 + k * 0.5) % 1
                d.ellipse([x + 420 + k * 30, y + 610 + ph * 160, x + 436 + k * 30, y + 632 + ph * 160], fill=(235, 120, 40))
        elif key == "jazz" and 1.4 < tv < 3.6:
            d.text((x + 560, y + 180), "*CRACK*", font=SMALL, fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=(20, 15, 25))
        elif key == "west" and tv > 2.6:
            d.text((x + 300, y - 60), "...", font=font("LuckiestGuy.ttf", 120), fill=(255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=(20, 15, 25))
        elif key == "end":
            k = min(1, t / 0.4)
            ft = font("LuckiestGuy.ttf", int(200 * (0.6 + 0.4 * (1 - (1 - k) ** 3))))
            d.text((780, 300), "WHERE NEXT?", font=ft, fill=(255, 200, 40), anchor="mm", stroke_width=12, stroke_fill=(0, 0, 0))
            d.text((780, 500), "Comment Doug's next life", font=font("LuckiestGuy.ttf", 72), fill=(255, 255, 255), anchor="mm")
            d.text((780, 590), "the top comment happens next week", font=BRIC, fill=(190, 190, 210), anchor="mm")
            pulse = 1 + 0.05 * math.sin(t * 6)
            bw, bh = 460 * pulse, 110 * pulse
            d.rounded_rectangle([780 - bw / 2, 760 - bh / 2, 780 + bw / 2, 760 + bh / 2], radius=20, fill=(230, 30, 40))
            d.text((780, 762), "SUBSCRIBE", font=font("LuckiestGuy.ttf", 64), fill=(255, 255, 255), anchor="mm")
            d.text((780, 920), "Doug is an AI-made character. He is not real.", font=font("Bricolage.ttf", 30), fill=(140, 140, 160), anchor="mm")

        # ---- camera + post
        if rot:
            frame = frame.rotate(rot, resample=Image.BILINEAR, fillcolor=(30, 40, 60)).resize((W, H))
            fr = frame.resize((int(W * 1.08), int(H * 1.08)), Image.BILINEAR)
            frame = fr.crop(((fr.width - W) // 2, (fr.height - H) // 2, (fr.width - W) // 2 + W, (fr.height - H) // 2 + H))
        elif key not in ("title", "end", "space"):
            z = 1 + 0.06 * (t / dur)
            cw, ch = int(W / z), int(H / z)
            frame = frame.crop(((W - cw) // 2, (H - ch) // 3, (W - cw) // 2 + cw, (H - ch) // 3 + ch)).resize((W, H), Image.BILINEAR)
        if key == "jazz":
            frame = gray_grain(frame, t)
        if key == "aerobics":
            frame = vhs(frame, t)
        if key == "viking":
            ov = Image.new("RGB", (W, H), (120, 200, 120))
            frame = Image.blend(frame, ov, 0.08 + 0.05 * math.sin(t * 2.2))

        # ---- overlays not affected by camera
        era_tag(frame, s["era"], t, life)
        if key == "open" and t > LEAD + vod + 0.1:
            pass
        cap = caption_layer(s["line"], tv, vod)
        if cap:
            frame.paste(cap, (0, H - 320), cap)
        # transition flash
        if f < 5 and idx > 0:
            frame = Image.blend(frame, Image.new("RGB", (W, H), (255, 255, 255)), (5 - f) / 6)
        if key == "space" and t > dur - 0.6:
            frame = Image.blend(frame, Image.new("RGB", (W, H), (0, 0, 0)), min(1, (t - (dur - 0.6)) / 0.6))
        ff.stdin.write(frame.tobytes())
    ff.stdin.close()
    ff.wait()
    return idx, n


if __name__ == "__main__":
    only = [int(a) for a in sys.argv[1:]]
    ids = only or list(range(len(SCENES)))
    with Pool(4) as pool:
        for idx, n in pool.imap_unordered(render_scene, ids):
            print("done", idx, SCENES[idx]["key"], n, flush=True)
