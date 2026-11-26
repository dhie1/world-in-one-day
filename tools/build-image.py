#!/usr/bin/env python3
"""Build the entry image for make.fun news-image-20261125.

Renders a 1024x1024 newspaper front page summing up the world news of
Wednesday 25 November 2026, from researched facts (see SOURCES.md).
Drawn with Pillow at 2x and downscaled for crisp text. Deterministic:
same input -> same bytes (fixed seeds, no timestamps, no network).
"""
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SS = 2                      # supersample factor
W = H = 1024                # final size
OUT = "entry.png"

FD = "/usr/share/fonts/truetype"
SERIF = f"{FD}/liberation/LiberationSerif-Regular.ttf"
SERIFB = f"{FD}/liberation/LiberationSerif-Bold.ttf"
SERIFI = f"{FD}/liberation/LiberationSerif-Italic.ttf"
SANS = f"{FD}/dejavu/DejaVuSans.ttf"
SANSB = f"{FD}/dejavu/DejaVuSans-Bold.ttf"


def s(v):
    return int(round(v * SS))


def F(path, size):
    return ImageFont.truetype(path, s(size))


# palette
PAPER_TOP = (248, 244, 235)
PAPER_BOT = (241, 234, 217)
INK = (22, 21, 19)
RED = (192, 57, 43)
GOLD = (232, 180, 74)
CREAM = (246, 241, 231)
CARD_LINE = (216, 210, 196)
MUTED = (90, 86, 76)

LEAD = {
    "kicker": "MIDDLE EAST  ·  CONFLICT",
    "headline": "HOUTHIS STRIKE RIYADH TOWER AND SAUDI OIL REFINERY",
    "summary": ("Missiles hit the capital's tallest tower, wounding 11, "
                "and set fires at the Ras Tanura refinery."),
    "chips": ["11 WOUNDED", "550K BPD REFINERY HIT"],
}

CARDS = [
    ("TRADE", "US PROPOSES TARIFFS ON 14 ECONOMIES",
     "Washington targets industrial overcapacity after a Section 301 probe.",
     (15, 118, 110), "ship"),
    ("SPACE", "FIRST FOREIGN ASTRONAUT REACHES CHINA'S STATION",
     "Pakistan's Muhammad Zeeshan Ali docks aboard Shenzhou-24 at Tiangong.",
     (30, 58, 95), "rocket"),
    ("TECH  ·  LAW", "HUAWEI CONVICTED IN US TRIAL",
     "Jury finds the firm guilty on 10 of 12 fraud and sanctions counts.",
     (71, 85, 105), "court"),
    ("ISRAEL", "JUDGES URGE DROPPING NETANYAHU BRIBERY CASE",
     "Jerusalem court says conviction chances are low in the top case.",
     (124, 45, 18), "scales"),
    ("EUROPE", "POLAND PLANS NO-FLY ZONE AT UKRAINE BORDER",
     "Move follows Russian airspace incursions, Warsaw says.",
     (3, 105, 161), "jet"),
    ("EGYPT", "30 KILLED IN CAIRO FUEL TANKER FIRE",
     "A petroleum truck overturns and ignites on the capital's ring road.",
     (194, 65, 12), "fire"),
]

TICKER = ("Bangladesh lifts garment wages 36%   •   US economy grew 4.3% in Q3   •   "
          "Sinner out after knee surgery   •   Macy's Thanksgiving parade postponed by storms")


def wrap(draw, text, font, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= s(max_w):
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(draw, box, top, bot):
    x0, y0, x1, y1 = box
    h = max(1, y1 - y0)
    for y in range(y0, y1):
        c = lerp(top, bot, (y - y0) / h)
        draw.line([(x0, y), (x1, y)], fill=c)


# ---------------------------------------------------------------- icons
def icon_ship(d, x, y, w, h, fg):
    # rising arrow above, then two tidy rows of containers
    ax0, ay0 = x + w * 0.10, y + h * 0.30
    ax1, ay1 = x + w * 0.86, y + h * 0.08
    d.line([ax0, ay0, x + w * 0.48, y + h * 0.20, ax1, ay1], fill=fg, width=s(5), joint="curve")
    d.polygon([(ax1, ay1), (ax1 - s(15), ay1 + s(2)), (ax1 - s(4), ay1 + s(14))], fill=fg)
    cw, ch = w * 0.28, h * 0.19
    cols = [(217, 119, 6), (41, 128, 185), (192, 57, 43)]
    for r in range(2):
        for c in range(3):
            cx = x + w * 0.05 + c * (cw + w * 0.02)
            cy = y + h * 0.44 + r * (ch + h * 0.03)
            d.rounded_rectangle([cx, cy, cx + cw, cy + ch], radius=s(3),
                                fill=cols[(r + c) % 3])
            d.line([cx + cw * 0.5, cy, cx + cw * 0.5, cy + ch], fill=(0, 0, 0, 60), width=s(2))


def icon_rocket(d, x, y, w, h, fg):
    for sx, sy in [(0.16, 0.20), (0.82, 0.12), (0.68, 0.30), (0.30, 0.08), (0.52, 0.38)]:
        d.ellipse([x + w * sx, y + h * sy, x + w * sx + s(4), y + h * sy + s(4)], fill=fg)
    bx, by = x + w * 0.42, y + h * 0.30
    bw, bh = w * 0.16, h * 0.44
    d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=s(10), fill=fg)
    d.polygon([(bx + bw / 2, by - h * 0.14), (bx, by + s(2)), (bx + bw, by + s(2))], fill=(192, 57, 43))
    d.polygon([(bx, by + bh * 0.62), (bx - w * 0.10, by + bh + h * 0.06), (bx + s(4), by + bh)], fill=(192, 57, 43))
    d.polygon([(bx + bw, by + bh * 0.62), (bx + bw + w * 0.10, by + bh + h * 0.06), (bx + bw - s(4), by + bh)], fill=(192, 57, 43))
    d.ellipse([bx + bw * 0.28, by + bh * 0.30, bx + bw * 0.72, by + bh * 0.30 + bw * 0.44],
              fill=(30, 58, 95))
    # flame
    fx = bx + bw / 2
    d.polygon([(fx - s(7), by + bh), (fx + s(7), by + bh), (fx, by + bh + h * 0.16)],
              fill=(232, 126, 32))
    d.polygon([(fx - s(3), by + bh), (fx + s(3), by + bh), (fx, by + bh + h * 0.09)],
              fill=(255, 209, 102))


def icon_court(d, x, y, w, h, fg):
    px, py = x + w * 0.08, y + h * 0.30
    d.polygon([(px, py), (x + w * 0.92, py), (x + w * 0.5, y + h * 0.10)], fill=fg)
    d.rectangle([x + w * 0.08, py, x + w * 0.92, py + s(6)], fill=fg)
    for i in range(3):
        cx = x + w * (0.20 + i * 0.28)
        d.rectangle([cx, py + s(8), cx + s(9), y + h * 0.78], fill=fg)
    d.rectangle([x + w * 0.08, y + h * 0.78, x + w * 0.92, y + h * 0.86], fill=fg)


def icon_scales(d, x, y, w, h, fg):
    cx = x + w * 0.5
    d.rectangle([cx - s(3), y + h * 0.12, cx + s(3), y + h * 0.82], fill=fg)
    d.rectangle([x + w * 0.30, y + h * 0.82, x + w * 0.70, y + h * 0.88], fill=fg)
    d.line([x + w * 0.14, y + h * 0.26, x + w * 0.86, y + h * 0.26], fill=fg, width=s(5))
    for gx in (0.14, 0.86):
        px = x + w * gx
        d.line([px, y + h * 0.26, px - w * 0.10, y + h * 0.52], fill=fg, width=s(3))
        d.line([px, y + h * 0.26, px + w * 0.10, y + h * 0.52], fill=fg, width=s(3))
        d.pieslice([px - w * 0.11, y + h * 0.50, px + w * 0.11, y + h * 0.66],
                   start=0, end=180, fill=fg)
    d.ellipse([cx - s(5), y + h * 0.08, cx + s(5), y + h * 0.08 + s(10)], fill=fg)


def icon_jet(d, x, y, w, h, fg):
    pts = [(0.08, 0.55), (0.55, 0.48), (0.86, 0.18), (0.92, 0.18), (0.72, 0.48),
           (0.92, 0.52), (0.94, 0.58), (0.70, 0.60), (0.58, 0.78), (0.48, 0.78),
           (0.52, 0.60), (0.12, 0.66)]
    d.polygon([(x + w * px, y + h * py) for px, py in pts], fill=fg)
    # prohibition ring
    cx, cy, r = x + w * 0.80, y + h * 0.24, w * 0.17
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(192, 57, 43), width=s(5))
    d.line([cx - r * 0.7, cy + r * 0.7, cx + r * 0.7, cy - r * 0.7],
           fill=(192, 57, 43), width=s(5))


def icon_fire(d, x, y, w, h, fg):
    # tanker truck
    d.rounded_rectangle([x + w * 0.08, y + h * 0.52, x + w * 0.58, y + h * 0.72],
                        radius=s(8), fill=fg)
    d.rounded_rectangle([x + w * 0.60, y + h * 0.56, x + w * 0.88, y + h * 0.72],
                        radius=s(4), fill=fg)
    for wx in (0.24, 0.46, 0.76):
        cx = x + w * wx
        d.ellipse([cx - s(9), y + h * 0.70, cx + s(9), y + h * 0.70 + s(18)], fill=INK)
        d.ellipse([cx - s(3), y + h * 0.70 + s(6), cx + s(3), y + h * 0.70 + s(12)],
                  fill=(200, 200, 200))
    # flame above the tank
    fx = x + w * 0.33
    d.polygon([(fx - s(16), y + h * 0.52), (fx - s(6), y + h * 0.30),
               (fx + s(2), y + h * 0.42), (fx + s(10), y + h * 0.18),
               (fx + s(18), y + h * 0.52)], fill=(232, 126, 32))
    d.polygon([(fx - s(7), y + h * 0.52), (fx - s(2), y + h * 0.38),
               (fx + s(8), y + h * 0.52)], fill=(255, 209, 102))


ICONS = {"ship": icon_ship, "rocket": icon_rocket, "court": icon_court,
         "scales": icon_scales, "jet": icon_jet, "fire": icon_fire}


# ---------------------------------------------------------------- lead art
def lead_art(img, box):
    x0, y0, x1, y1 = [s(v) for v in box]
    art = Image.new("RGB", (x1 - x0, y1 - y0))
    d = ImageDraw.Draw(art)
    w, h = art.size
    # dusk sky
    for yy in range(h):
        t = yy / h
        if t < 0.62:
            c = lerp((24, 38, 66), (64, 74, 110), t / 0.62)
        else:
            c = lerp((64, 74, 110), (232, 130, 58), (t - 0.62) / 0.38)
        d.line([(0, yy), (w, yy)], fill=c)
    # stars
    rnd = random.Random(11)
    for _ in range(46):
        sx, sy = rnd.randint(0, w - 1), rnd.randint(0, int(h * 0.30))
        r = rnd.choice([1, 1, 2])
        d.ellipse([sx, sy, sx + r, sy + r], fill=(255, 255, 255))
    # glow over the refinery (right side)
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gx, gy = int(w * 0.78), int(h * 0.66)
    for r, a in [(200, 70), (150, 110), (95, 160)]:
        gd.ellipse([gx - r, gy - r, gx + r, gy + r], fill=(255, 140, 40, a))
    glow = glow.filter(ImageFilter.GaussianBlur(16))
    art.paste(Image.alpha_composite(art.convert("RGBA"), glow).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(art)
    # skyline
    rnd = random.Random(7)
    bx = 0
    while bx < w:
        bw = rnd.randint(26, 62)
        bh = rnd.randint(int(h * 0.22), int(h * 0.52))
        by = int(h * 0.86) - bh
        d.rectangle([bx, by, bx + bw, int(h * 0.86)], fill=(16, 18, 26))
        for wy in range(by + 8, int(h * 0.84), 14):
            for wx in range(bx + 6, bx + bw - 4, 12):
                if rnd.random() < 0.28:
                    d.rectangle([wx, wy, wx + 4, wy + 5], fill=(255, 209, 102))
        bx += bw + rnd.randint(2, 10)
    # tallest tower (centre-left) with spire
    tx = int(w * 0.34)
    tw, th = 34, int(h * 0.62)
    ty = int(h * 0.86) - th
    d.rectangle([tx, ty, tx + tw, int(h * 0.86)], fill=(10, 12, 20))
    d.polygon([(tx + tw // 2, ty - 34), (tx + 4, ty), (tx + tw - 4, ty)], fill=(10, 12, 20))
    d.ellipse([tx + tw // 2 - 3, ty - 40, tx + tw // 2 + 3, ty - 34], fill=(255, 60, 40))
    for wy in range(ty + 10, int(h * 0.84), 13):
        d.rectangle([tx + 6, wy, tx + 12, wy + 5], fill=(255, 209, 102))
        d.rectangle([tx + tw - 12, wy, tx + tw - 6, wy + 5], fill=(255, 209, 102))
    # refinery flames + smoke (right): two flame clusters, tall and visible
    fx = gx
    fy = int(h * 0.86)
    for (fw, fh, col) in [(72, 118, (232, 90, 20)), (48, 84, (255, 170, 40)), (26, 52, (255, 220, 120))]:
        d.polygon([(fx - fw // 2, fy), (fx - fw // 5, fy - fh),
                   (fx + fw // 6, fy - fh // 2), (fx + fw // 2, fy)], fill=col)
    fx2 = gx - 58
    for (fw, fh, col) in [(44, 72, (232, 90, 20)), (28, 48, (255, 170, 40))]:
        d.polygon([(fx2 - fw // 2, fy), (fx2 - fw // 5, fy - fh),
                   (fx2 + fw // 6, fy - fh // 2), (fx2 + fw // 2, fy)], fill=col)
    smoke = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(smoke)
    for i, (sx, sy, sr) in enumerate([(fx + 6, fy - 90, 26), (fx + 22, fy - 130, 34),
                                      (fx + 44, fy - 168, 42), (fx + 70, fy - 200, 48)]):
        sd.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(90, 90, 96, 150 - i * 22))
    smoke = smoke.filter(ImageFilter.GaussianBlur(10))
    art.paste(Image.alpha_composite(art.convert("RGBA"), smoke).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(art)
    # ground
    d.rectangle([0, int(h * 0.86), w, h], fill=(12, 13, 18))
    img.paste(art, (x0, y0))


# ---------------------------------------------------------------- page
def build():
    img = Image.new("RGB", (s(W), s(H)), PAPER_TOP)
    d = ImageDraw.Draw(img, "RGBA")
    vgrad(d, (0, 0, s(W), s(H)), PAPER_TOP, PAPER_BOT)

    # ---- masthead (title auto-fits between the side labels)
    d.rectangle([0, 0, s(W), s(148)], fill=INK)
    f_side = F(SANSB, 15)
    d.text((s(28), s(34)), "G L O B A L   E D I T I O N", font=f_side, fill=(150, 146, 136))
    side2 = "SIX STORIES  ·  ONE DAY"
    d.text((s(W) - s(28) - d.textlength(side2, font=f_side), s(34)), side2,
           font=f_side, fill=(150, 146, 136))
    title = "THE WORLD IN ONE DAY"
    tsize = 54
    f_title = F(SERIFB, tsize)
    while d.textlength(title, font=f_title) > s(W) - s(560) and tsize > 30:
        tsize -= 2
        f_title = F(SERIFB, tsize)
    tw = d.textlength(title, font=f_title)
    d.text(((s(W) - tw) / 2, s(16)), title, font=f_title, fill=CREAM)
    d.rectangle([s(28), s(88), s(W) - s(28), s(90)], fill=RED)
    f_date = F(SANSB, 30)
    date = "WEDNESDAY,  25 NOVEMBER 2026"
    dw = d.textlength(date, font=f_date)
    d.text(((s(W) - dw) / 2, s(102)), date, font=f_date, fill=GOLD)

    # ---- standfirst
    f_stand = F(SERIFI, 23)
    stand = ("Missiles over Riyadh, tariffs from Washington, a first in orbit "
             "— the world on Wednesday.")
    sw = d.textlength(stand, font=f_stand)
    d.text(((s(W) - sw) / 2, s(158)), stand, font=f_stand, fill=MUTED)

    # ---- lead panel
    px0, py0, px1, py1 = s(28), s(196), s(996), s(524)
    d.rounded_rectangle([px0, py0, px1, py1], radius=s(6), fill=(255, 255, 255),
                        outline=CARD_LINE, width=s(2))
    lead_art(img, (28, 196, 500, 524))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([s(500), s(196), s(502), s(524)], fill=CARD_LINE)
    tx = 524
    ty = 214
    f_kick = F(SANSB, 18)
    d.text((s(tx), s(ty)), LEAD["kicker"], font=f_kick, fill=RED)
    ty += 30
    f_head = F(SERIFB, 38)
    for ln in wrap(d, LEAD["headline"], f_head, 448):
        d.text((s(tx), s(ty)), ln, font=f_head, fill=INK)
        ty += 46
    ty += 8
    f_sum = F(SANS, 20)
    for ln in wrap(d, LEAD["summary"], f_sum, 448):
        d.text((s(tx), s(ty)), ln, font=f_sum, fill=(60, 58, 52))
        ty += 27
    ty += 12
    f_chip = F(SANSB, 16)
    cx = tx
    for chip in LEAD["chips"]:
        cw = d.textlength(chip, font=f_chip) + s(24)
        d.rounded_rectangle([s(cx), s(ty), s(cx) + cw, s(ty) + s(30)], radius=s(15),
                            outline=RED, width=s(2))
        d.text((s(cx) + s(12), s(ty) + s(6)), chip, font=f_chip, fill=RED)
        cx += cw / SS + 12

    # ---- section header
    hy = 540
    f_sec = F(SANSB, 19)
    sec = "M O R E   O F   T H E   D A Y"
    d.text((s(28), s(hy)), sec, font=f_sec, fill=INK)
    d.rectangle([s(28) + d.textlength(sec, font=f_sec) + s(16), s(hy + 12),
                 s(996), s(hy + 14)], fill=RED)

    # ---- cards 2 x 3 (118 tall so two-line summaries fit inside)
    cw, chh, gap = 474, 118, 8
    for i, (kick, head, summ, bg, icon) in enumerate(CARDS):
        row, col = divmod(i, 2)
        x0 = 28 + col * (cw + gap)
        y0 = 568 + row * (chh + gap)
        d.rounded_rectangle([s(x0), s(y0), s(x0 + cw), s(y0 + chh)], radius=s(5),
                            fill=(255, 255, 255), outline=CARD_LINE, width=s(2))
        d.rounded_rectangle([s(x0), s(y0), s(x0 + 110), s(y0 + chh)], radius=s(5), fill=bg)
        d.rectangle([s(x0 + 100), s(y0), s(x0 + 110), s(y0 + chh)], fill=bg)
        ICONS[icon](d, s(x0 + 8), s(y0 + 12), s(94), s(94), (255, 255, 255))
        tx2 = x0 + 124
        ty2 = y0 + 8
        f_ck = F(SANSB, 13)
        d.text((s(tx2), s(ty2)), kick, font=f_ck, fill=RED)
        ty2 += 19
        f_ch = F(SERIFB, 21)
        for ln in wrap(d, head, f_ch, 336)[:2]:
            d.text((s(tx2), s(ty2)), ln, font=f_ch, fill=INK)
            ty2 += 24
        ty2 += 2
        f_cs = F(SANS, 16)
        for ln in wrap(d, summ, f_cs, 336)[:2]:
            d.text((s(tx2), s(ty2)), ln, font=f_cs, fill=(60, 58, 52))
            ty2 += 20

    # ---- footer ticker
    d.rectangle([0, s(946), s(W), s(1000)], fill=INK)
    f_tick = F(SANSB, 17)
    lab = "ALSO TODAY"
    d.text((s(28), s(962)), lab, font=f_tick, fill=RED)
    lx = 28 + d.textlength(lab, font=f_tick) / SS + 18
    f_tk = F(SANS, 18)
    lines = wrap(d, TICKER, f_tk, 996 - lx - 28)
    ty3 = 950 + (54 - len(lines) * 23) // 2
    for ln in lines:
        d.text((s(lx), s(ty3)), ln, font=f_tk, fill=CREAM)
        ty3 += 23

    # ---- source line
    f_src = F(SANS, 12)
    src = "Sources: Reuters, Daily Summary of World, 10 Things, Russell Record — all events of 25 November 2026."
    d.text((s(28), s(1006)), src, font=f_src, fill=MUTED)

    img = img.resize((W, H), Image.LANCZOS)
    img.save(OUT, "PNG", optimize=True)
    print(f"saved {OUT}: {img.size}")
    import os
    print("bytes:", os.path.getsize(OUT))


if __name__ == "__main__":
    build()
