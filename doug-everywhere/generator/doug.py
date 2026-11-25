"""Draws Doug (cartoon sprite) with costume variants. Logical canvas 600x760, supersampled."""
from PIL import Image, ImageDraw, ImageFont

OUT = (42, 29, 20)          # outline
SKIN = (241, 199, 163)
MUSTARD = (224, 161, 0)
RIB = (176, 125, 0)
HAIR = (74, 50, 34)
STASH = (59, 42, 30)
SS = 3                       # supersample factor


class Pen:
    def __init__(self, img, s):
        self.d = ImageDraw.Draw(img)
        self.s = s

    def _p(self, pts):
        return [(x * self.s, y * self.s) for x, y in pts]

    def e(self, cx, cy, rx, ry, fill, ow=4, oc=OUT):
        s = self.s
        self.d.ellipse([(cx - rx) * s, (cy - ry) * s, (cx + rx) * s, (cy + ry) * s], fill=fill,
                       outline=oc if ow else None, width=int(ow * s))

    def poly(self, pts, fill, ow=4, oc=OUT):
        self.d.polygon(self._p(pts), fill=fill, outline=oc if ow else None, width=int(ow * self.s) if ow else 1)

    def r(self, x0, y0, x1, y1, fill, rad=0, ow=4, oc=OUT):
        s = self.s
        self.d.rounded_rectangle([x0 * s, y0 * s, x1 * s, y1 * s], radius=rad * s, fill=fill,
                                 outline=oc if ow else None, width=int(ow * s))

    def l(self, pts, fill, w):
        self.d.line(self._p(pts), fill=fill, width=int(w * self.s), joint="curve")
        for x, y in (pts[0], pts[-1]):
            self.e(x, y, w / 2, w / 2, fill, ow=0)

    def arc(self, cx, cy, rx, ry, a0, a1, fill, w):
        s = self.s
        self.d.arc([(cx - rx) * s, (cy - ry) * s, (cx + rx) * s, (cy + ry) * s], a0, a1, fill=fill, width=int(w * s))

    def text(self, xy, txt, font, fill, anchor="mm"):
        self.d.text((xy[0] * self.s, xy[1] * self.s), txt, font=font, fill=fill, anchor=anchor)


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c[:3])


def draw_doug(c, eyes=True, mouth=False):
    """c = costume dict. Returns RGBA 600x760."""
    W, H = 600, 760
    img = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    p = Pen(img, SS)
    skin = c.get("skin", SKIN)
    hair = c.get("hair", HAIR)
    sw = c.get("sweater", MUSTARD)
    rib = c.get("rib", RIB)
    hat = c.get("hat")
    ex = c.get("extras", set())
    style = c.get("hairstyle", "normal")

    # --- behind head
    if hat == "coif":
        p.e(300, 300, 185, 205, (150, 155, 165))
    if hat == "nemes":
        p.poly([(150, 200), (105, 520), (200, 520), (185, 260)], (230, 185, 40))
        p.poly([(450, 200), (495, 520), (400, 520), (415, 260)], (230, 185, 40))
        for y in range(240, 520, 40):
            p.l([(130 - (y - 240) * 0.08, y), (190, y)], (40, 70, 150), 10)
            p.l([(410, y), (470 + (y - 240) * 0.08, y)], (40, 70, 150), 10)
    if style == "80s":
        for (x, y, r) in [(140, 260, 55), (460, 260, 55), (130, 340, 45), (470, 340, 45)]:
            p.e(x, y, r, r, hair)

    # --- body
    p.r(70, 505, 530, 820, sw, rad=130)
    if c.get("fur"):
        for (x, y) in [(150, 600), (230, 690), (390, 620), (460, 700), (300, 760), (180, 760), (420, 770)]:
            p.e(x, y, 26, 16, shade(sw, 0.72), ow=0)
        for x in range(110, 500, 40):
            p.poly([(x, 812), (x + 20, 840), (x + 40, 812)], sw, ow=0)
    if "armor" in ex:
        p.e(120, 560, 75, 55, (170, 175, 185))
        p.e(480, 560, 75, 55, (170, 175, 185))
        p.r(200, 520, 400, 820, sw, rad=10)
        p.poly([(300, 600), (340, 650), (300, 700), (260, 650)], (180, 30, 40))
    if "robot" in ex:
        for x in range(120, 500, 60):
            p.l([(x, 600), (x, 820)], shade(sw, 0.85), 4)
    # neck + collar
    p.r(250, 440, 350, 530, shade(skin, 0.9), rad=20)
    p.poly([(215, 500), (300, 590), (385, 500), (360, 495), (300, 555), (240, 495)], rib)
    if "bowtie" in ex:
        p.poly([(300, 545), (245, 520), (245, 575)], (30, 30, 30))
        p.poly([(300, 545), (355, 520), (355, 575)], (30, 30, 30))
        p.e(300, 545, 14, 14, (60, 60, 60))
    if "apron" in ex:
        p.r(190, 590, 410, 820, (250, 250, 250), rad=16)
        p.r(190, 590, 410, 620, (220, 40, 50), rad=8)

    # --- ears + head
    p.e(152, 320, 24, 36, skin)
    p.e(448, 320, 24, 36, skin)
    p.e(300, 300, 150, 172, skin)
    if "robot" in ex:
        p.l([(170, 250), (430, 250)], shade(skin, 0.8), 4)
        p.l([(300, 135), (300, 250)], shade(skin, 0.8), 4)
        for (x, y) in [(185, 300), (415, 300), (215, 420), (385, 420)]:
            p.e(x, y, 8, 8, shade(skin, 0.7), ow=2)

    # --- hair
    if style in ("normal", "cave", "80s", "emo"):
        p.e(300, 152, 140, 58, hair)
        for (x, y, r) in [(182, 205, 34), (418, 205, 34), (230, 132, 46), (300, 118, 50), (370, 132, 46)]:
            p.e(x, y, r, r * 0.85, hair)
        p.e(300, 165, 128, 42, hair, ow=0)
    if style == "cave":
        for (x, y, r) in [(160, 160, 48), (440, 160, 48), (300, 95, 60), (220, 100, 50), (380, 100, 50),
                          (150, 250, 34), (450, 250, 34)]:
            p.e(x, y, r, r, hair)
        p.e(300, 165, 135, 42, hair, ow=0)
    if style == "80s":
        for (x, y, r) in [(200, 110, 50), (300, 90, 56), (400, 110, 50), (150, 180, 48), (450, 180, 48)]:
            p.e(x, y, r, r, hair)
    if style == "bald":
        pass

    # --- face
    cheek = (236, 160, 150)
    p.e(212, 368, 26, 15, cheek, ow=0)
    p.e(388, 368, 26, 15, cheek, ow=0)
    browc = c.get("brow", STASH)
    p.l([(198, 242), (272, 210)], browc, 17)
    p.l([(328, 210), (402, 242)], browc, 17)
    for i, x in enumerate((245, 355)):
        if "robot" in ex and i == 1:
            p.e(x, 285, 36, 36, (255, 60, 60), ow=5)
            p.e(x, 285, 16, 16, (255, 220, 200), ow=0)
            continue
        if eyes:
            p.e(x, 287, 30, 34, (255, 255, 255), ow=4)
            p.e(x + 3, 294, 13, 14, (25, 22, 35), ow=0)
            p.e(x + 7, 289, 4, 4, (255, 255, 255), ow=0)
            if "tired" in ex:
                p.arc(x, 318, 26, 12, 20, 160, shade(skin, 0.8), 4)
        else:
            p.arc(x, 280, 28, 18, 20, 160, OUT, 6)
    p.e(300, 350, 31, 27, shade(skin, 0.92))
    # mouth (under mustache)
    if mouth:
        p.e(300, 452, 34, 26, (80, 25, 30))
        p.e(300, 468, 18, 9, (220, 100, 110), ow=0)
    else:
        p.arc(300, 440, 28, 14, 20, 160, (138, 74, 58), 6)
    p.poly([(196, 425), (214, 388), (256, 370), (300, 382), (344, 370), (386, 388), (404, 425),
            (372, 413), (340, 428), (300, 414), (260, 428), (228, 413)], c.get("stash", STASH))

    # --- hats
    if hat == "nemes":
        p.e(300, 170, 160, 75, (230, 185, 40))
        for x in range(170, 440, 45):
            p.l([(x, 115), (x + 5, 220)], (40, 70, 150), 12)
        p.r(150, 200, 450, 228, (40, 70, 150), rad=10)
        p.e(300, 130, 16, 22, (220, 50, 50), ow=3)
    if hat == "roman":
        p.e(300, 60, 120, 40, (190, 30, 40))
        for x in range(200, 410, 22):
            p.l([(x, 45), (x, 85)], (150, 20, 30), 5)
        p.d.pieslice([140 * SS, 75 * SS, 460 * SS, 330 * SS], 180, 360, fill=(180, 185, 195), outline=OUT, width=4 * SS)
        p.r(135, 192, 465, 216, (150, 155, 165), rad=8)
        p.r(140, 205, 175, 360, (180, 185, 195), rad=12)
        p.r(425, 205, 460, 360, (180, 185, 195), rad=12)
    if hat == "viking":
        p.poly([(165, 170), (95, 70), (80, 20), (135, 70), (200, 140)], (245, 235, 210))
        p.poly([(435, 170), (505, 70), (520, 20), (465, 70), (400, 140)], (245, 235, 210))
        p.d.pieslice([145 * SS, 70 * SS, 455 * SS, 330 * SS], 180, 360, fill=(160, 165, 175), outline=OUT, width=4 * SS)
        p.r(140, 190, 460, 218, (120, 90, 50), rad=8)
        for x in range(170, 440, 45):
            p.e(x, 204, 6, 6, (230, 200, 90), ow=0)
    if hat == "coif":
        p.d.pieslice([118 * SS, 95 * SS, 482 * SS, 400 * SS], 180, 360, fill=(150, 155, 165), outline=OUT, width=4 * SS)
        for x in range(140, 470, 22):
            for y in range(140, 245, 22):
                if (x - 300) ** 2 / 180 ** 2 + (y - 248) ** 2 / 150 ** 2 < 1:
                    p.arc(x, y, 9, 7, 0, 180, (120, 125, 135), 2)
    if hat == "beret":
        p.e(275, 140, 160, 46, (120, 20, 40))
        p.e(270, 92, 10, 12, (120, 20, 40))
    if hat == "tricorn":
        p.poly([(100, 195), (170, 90), (300, 50), (430, 90), (500, 195), (300, 160)], (30, 28, 34))
        p.l([(130, 180), (300, 145), (470, 180)], (210, 170, 60), 6)
        p.e(300, 110, 20, 18, (250, 250, 250), ow=3)
        p.e(293, 108, 4, 4, (30, 28, 34), ow=0)
        p.e(307, 108, 4, 4, (30, 28, 34), ow=0)
    if hat == "cowboy":
        p.poly([(195, 175), (205, 60), (260, 80), (300, 65), (340, 80), (395, 60), (405, 175)], (140, 90, 45))
        p.r(200, 140, 400, 168, (70, 40, 20), rad=4)
        p.e(300, 182, 245, 42, (150, 98, 50))
        p.e(300, 172, 200, 22, (140, 90, 45), ow=0)
    if hat == "fedora":
        p.r(190, 60, 410, 175, (60, 60, 66), rad=40)
        p.r(190, 135, 410, 168, (20, 20, 22), rad=4)
        p.e(300, 178, 215, 34, (60, 60, 66))
        p.e(300, 170, 175, 16, (60, 60, 66), ow=0)
    if hat == "papercap":
        p.poly([(185, 185), (215, 95), (385, 95), (415, 185)], (250, 250, 250))
        p.r(200, 140, 400, 158, (220, 40, 50), rad=2, ow=0)
    if hat == "headband":
        p.r(150, 182, 450, 214, (255, 60, 170), rad=14)
    if "robot" in ex:
        p.l([(300, 128), (300, 50)], (120, 125, 135), 8)
        p.e(300, 42, 18, 18, (255, 60, 60))

    # --- extras in front
    if "eyepatch" in ex:
        p.l([(160, 240), (440, 330)], (20, 20, 20), 7)
        p.e(355, 287, 40, 36, (20, 20, 20))
    if style == "emo":
        p.poly([(140, 215), (175, 110), (300, 80), (430, 120), (470, 230), (430, 350), (395, 310),
                (360, 250), (300, 225), (240, 230)], hair)
    if "sweat" in ex:
        p.poly([(445, 230), (432, 262), (458, 262)], (120, 190, 255), ow=3)
        p.e(445, 266, 13, 13, (120, 190, 255), ow=3)

    # --- held item + hand
    item = c.get("hold")
    hx, hy = 455, 650
    if item:
        if item == "torch":
            p.l([(hx - 20, hy + 60), (hx + 40, hy - 140)], (110, 70, 35), 18)
        elif item == "sandwich":
            p.poly([(hx - 70, hy - 20), (hx + 50, hy - 70), (hx + 70, hy - 20)], (240, 200, 120))
            p.poly([(hx - 70, hy - 20), (hx + 70, hy - 20), (hx + 60, hy - 4), (hx - 60, hy - 4)], (90, 190, 70))
            p.poly([(hx - 70, hy - 4), (hx + 70, hy - 4), (hx + 70, hy + 12), (hx - 70, hy + 12)], (230, 120, 110))
        elif item == "soupcone":
            p.poly([(hx - 45, hy - 40), (hx + 45, hy - 40), (hx, hy + 70)], (215, 165, 95))
            for k in range(-30, 40, 20):
                p.l([(hx + k, hy - 38), (hx + k / 3, hy + 40)], (180, 125, 60), 3)
            p.e(hx, hy - 45, 52, 20, (235, 120, 40))
            p.e(hx - 15, hy - 50, 10, 5, (255, 190, 120), ow=0)
        elif item == "phone":
            p.r(hx - 35, hy - 110, hx + 35, hy - 10, (190, 195, 205), rad=10)
            p.r(hx - 24, hy - 98, hx + 24, hy - 40, (90, 160, 255), rad=4)
        elif item == "coupon":
            pass  # drawn as overlay so it can blow away
        p.e(hx, hy, 34, 32, skin)
        for k in (-14, 0, 14):
            p.arc(hx + k - 10, hy - 4, 8, 10, 270, 90, shade(skin, 0.75), 3)
    out = img.resize((W, H), Image.LANCZOS)
    return out


COSTUMES = {
    "open": dict(),
    "title": dict(),
    "cave": dict(hairstyle="cave", fur=True, sweater=(214, 150, 20), hold="torch"),
    "egypt": dict(hat="nemes", sweater=(240, 228, 200), rib=MUSTARD, extras={"sweat"}),
    "rome": dict(hat="roman", hold="sandwich"),
    "viking": dict(hat="viking", fur=True, skin=(185, 214, 150), extras={"tired"}),
    "knight": dict(hat="coif", extras={"armor", "sweat"}),
    "renaissance": dict(hat="beret", sweater=(120, 30, 50), rib=MUSTARD),
    "pirate": dict(hat="tricorn", extras={"eyepatch"}, hold="coupon"),
    "west": dict(hat="cowboy", extras={"tired"}),
    "jazz": dict(hat="fedora", extras={"bowtie", "sweat"}),
    "diner": dict(hat="papercap", extras={"apron"}, hold="soupcone"),
    "aerobics": dict(hat="headband", hairstyle="80s", sweater=(255, 90, 180), rib=(60, 220, 230), extras={"sweat"}),
    "emo": dict(hairstyle="emo", hair=(20, 18, 24), sweater=(30, 30, 36), rib=MUSTARD, hold="phone"),
    "today": dict(extras={"tired"}),
    "robot": dict(hairstyle="bald", skin=(184, 194, 204), extras={"robot"}),
    "space": dict(),
    "end": dict(),
}


if __name__ == "__main__":
    import sys
    sheet = Image.new("RGB", (600 * 6, 760 * 3), (200, 200, 210))
    for i, k in enumerate(COSTUMES):
        if i >= 18:
            break
        sp = draw_doug(COSTUMES[k], eyes=(i % 3 != 2), mouth=(i % 2 == 1))
        sheet.paste(sp, ((i % 6) * 600, (i // 6) * 760), sp)
    sheet.resize((1800, 1140)).save(sys.argv[1])
