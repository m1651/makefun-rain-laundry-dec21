#!/usr/bin/env python3
"""One frame: the exact second rain starts on just-hung laundry.

A single smug dark cloud has parked itself over the clothesline while
the sun shines everywhere else. The first fat drops are landing only
on the fresh clothes -- and one on the owner's nose.
No text. Drawn at 2x and downscaled for clean edges.
"""
import math
import os

from PIL import Image, ImageDraw

S = 2  # supersample factor; final image is 1024x1024
W = H = 1024 * S
INK = (28, 38, 64)          # thick cartoon outline
SKY_TOP = (84, 178, 248)
SKY_BOT = (196, 236, 255)
GRASS = (86, 190, 92)
GRASS_DARK = (58, 158, 74)
CLOUD = (74, 86, 116)
CLOUD_DARK = (52, 62, 90)
DROP = (38, 132, 255)
DROP_LIGHT = (150, 210, 255)
SKIN = (255, 203, 164)
HAIR = (92, 52, 30)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


def ellipse(d, x0, y0, x1, y1, fill, outline=INK, width=7):
    d.ellipse(box(x0, y0, x1, y1), fill=fill,
              outline=outline, width=sc(width) if outline else 1)


def line(d, seq, fill=INK, width=8):
    d.line(pts(seq), fill=fill, width=sc(width), joint="curve")
    for x, y in (seq[0], seq[-1]):  # round caps
        r = width / 2
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=fill)


def poly(d, seq, fill, outline=INK, width=7):
    d.polygon(pts(seq), fill=fill)
    if outline:
        d.line(pts(seq + [seq[0]]), fill=outline, width=sc(width),
               joint="curve")


def rrect(d, x0, y0, x1, y1, r, fill, outline=INK, width=7):
    d.rounded_rectangle(box(x0, y0, x1, y1), radius=sc(r), fill=fill,
                        outline=outline, width=sc(width) if outline else 1)


def teardrop(d, cx, cy, w, h, tilt=0.0):
    """One fat raindrop: round belly, pointy top, white glint."""
    shape = []
    for i in range(41):
        t = i / 40 * 2 * math.pi
        # teardrop param: pinches toward the top
        x = math.sin(t) * (math.sin(t / 2) ** 3)
        y = -math.cos(t)
        shape.append((cx + x * w * 1.55, cy + y * h / 2))
    if tilt:
        ct, st = math.cos(tilt), math.sin(tilt)
        shape = [(cx + (x - cx) * ct - (y - cy) * st,
                  cy + (x - cx) * st + (y - cy) * ct) for x, y in shape]
    poly(d, shape, DROP, width=6)
    ellipse(d, cx - w * 0.42, cy + h * 0.05, cx - w * 0.08, cy + h * 0.34,
            DROP_LIGHT, outline=None)


def splash(d, cx, cy, r=34):
    """Crown splash where a drop has just landed."""
    for ang in (-55, -25, 0, 25, 55):
        a = math.radians(ang - 90)
        x2, y2 = cx + math.cos(a) * r, cy + math.sin(a) * r * 0.9
        line(d, [(cx, cy), (x2, y2)], fill=DROP, width=7)
        ellipse(d, x2 - 7, y2 - 7, x2 + 7, y2 + 7, DROP, outline=None)
    ellipse(d, cx - 10, cy - 7, cx + 10, cy + 7, DROP, outline=None)


def wet_spot(d, cx, cy, r):
    """Dark soaked patch spreading on cloth (drawn translucent)."""
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    blobs = [(0, 0, r), (-r * 0.55, r * 0.25, r * 0.62),
             (r * 0.55, r * 0.2, r * 0.58), (r * 0.1, r * 0.55, r * 0.55)]
    for dx, dy, rr in blobs:
        od.ellipse(box(cx + dx - rr, cy + dy - rr * 0.8,
                       cx + dx + rr, cy + dy + rr * 0.8),
                   fill=(30, 70, 140, 82))
    return overlay


def clothespin(d, x, y, color=(255, 190, 60)):
    rrect(d, x - 9, y - 6, x + 9, y + 34, 6, color, width=5)
    line(d, [(x, y + 2), (x, y + 30)], width=4)


def shirt(d, x, y, w, h, color, stripe=None):
    """T-shirt hanging from the line at (x, y), w wide, h tall."""
    body = [(x + w * 0.22, y), (x + w * 0.78, y),
            (x + w, y + h * 0.30), (x + w * 0.80, y + h * 0.46),
            (x + w * 0.80, y + h), (x + w * 0.20, y + h),
            (x + w * 0.20, y + h * 0.46), (x, y + h * 0.30)]
    poly(d, body, color)
    # collar scoop
    d.arc(box(x + w * 0.34, y - h * 0.10, x + w * 0.66, y + h * 0.16),
          0, 180, fill=INK, width=sc(6))
    if stripe:
        for i, fy in enumerate((0.58, 0.74, 0.90)):
            line(d, [(x + w * 0.21, y + h * fy),
                     (x + w * 0.79, y + h * fy)], fill=stripe, width=13)
    clothespin(d, x + w * 0.30, y - 4)
    clothespin(d, x + w * 0.70, y - 4)


def sock(d, x, y, color, flip=1):
    shape = [(x, y), (x + 44 * flip, y), (x + 44 * flip, y + 78),
             (x + 74 * flip, y + 108), (x + 74 * flip, y + 140),
             (x + 34 * flip, y + 140), (x, y + 112)]
    poly(d, shape, color)
    line(d, [(x + 2, y + 22), (x + 42 * flip, y + 22)],
         fill=(255, 255, 255), width=11)
    clothespin(d, x + 22 * flip, y - 4, color=(255, 110, 150))


def draw():
    img = Image.new("RGB", (W, H), SKY_BOT)
    d = ImageDraw.Draw(img)

    # --- sky gradient -------------------------------------------------
    for i in range(H):
        t = i / H
        col = tuple(int(SKY_TOP[c] + (SKY_BOT[c] - SKY_TOP[c]) * t)
                    for c in range(3))
        d.line([(0, i), (W, i)], fill=col)

    # --- sun, top-left, shining on everything except the laundry -----
    sx, sy = 128, 122
    for k in range(12):
        a = k * math.pi / 6
        line(d, [(sx + math.cos(a) * 86, sy + math.sin(a) * 86),
                 (sx + math.cos(a) * 122, sy + math.sin(a) * 122)],
             fill=(255, 176, 32), width=15)
    ellipse(d, sx - 76, sy - 76, sx + 76, sy + 76, (255, 214, 64), width=8)
    # blissfully unaware sun face
    ellipse(d, sx - 34, sy - 22, sx - 14, sy - 2, INK, outline=None)
    ellipse(d, sx + 14, sy - 22, sx + 34, sy - 2, INK, outline=None)
    d.arc(box(sx - 32, sy - 6, sx + 32, sy + 42), 15, 165,
          fill=INK, width=sc(7))

    # small innocent white clouds far from the line
    for cx, cy, r in ((880, 96, 46), (928, 112, 36), (838, 114, 34)):
        ellipse(d, cx - r, cy - r * 0.62, cx + r, cy + r * 0.62,
                (255, 255, 255), outline=None)
    for cx, cy, r in ((238, 238, 34), (272, 250, 26)):
        ellipse(d, cx - r, cy - r * 0.6, cx + r, cy + r * 0.6,
                (255, 255, 255), outline=None)

    # --- grass ---------------------------------------------------------
    d.rectangle(box(0, 846, 1024, 1024), fill=GRASS)
    line(d, [(0, 846), (1024, 846)], fill=GRASS_DARK, width=8)
    for gx in range(36, 1024, 74):  # grass tufts, dry and sunny
        for dx, hh in ((-12, 30), (0, 42), (12, 28)):
            line(d, [(gx + dx, 1006), (gx + dx * 1.7, 1006 - hh)],
                 fill=GRASS_DARK, width=7)
    for fx, fy, fc in ((120, 918, (255, 110, 150)), (902, 936, (255, 214, 64)),
                       (812, 898, (255, 110, 150)), (196, 962, (255, 255, 255))):
        for k in range(5):
            a = k * 2 * math.pi / 5
            ellipse(d, fx + math.cos(a) * 13 - 10, fy + math.sin(a) * 13 - 10,
                    fx + math.cos(a) * 13 + 10, fy + math.sin(a) * 13 + 10,
                    fc, outline=None)
        ellipse(d, fx - 8, fy - 8, fx + 8, fy + 8, (255, 176, 32),
                outline=None)

    # --- poles and sagging line ---------------------------------------
    line_y = lambda x: 356 + 34 * math.sin(math.pi * (x - 92) / (932 - 92))
    for px in (92, 932):
        rrect(d, px - 13, 318, px + 13, 862, 10, (150, 102, 62), width=7)
        ellipse(d, px - 20, 300, px + 20, 340, (150, 102, 62), width=7)
        line(d, [(px, 862), (px - 46, 896)], fill=(120, 80, 46), width=11)
        line(d, [(px, 862), (px + 46, 896)], fill=(120, 80, 46), width=11)
    rope = [(x, line_y(x)) for x in range(92, 933, 16)]
    line(d, rope, fill=INK, width=7)

    # --- the laundry: fresh, bright, just hung ------------------------
    shirt(d, 138, line_y(218) + 6, 160, 196, (255, 255, 255),
          stripe=(255, 84, 84))
    # striped towel
    tx, ty = 330, line_y(400) + 6
    rrect(d, tx, ty, tx + 140, ty + 216, 12, (64, 200, 220), width=7)
    for i, c in enumerate(((255, 214, 64), (255, 255, 255),
                           (255, 110, 150), (255, 255, 255))):
        yy = ty + 42 + i * 44
        line(d, [(tx + 12, yy), (tx + 128, yy)], fill=c, width=17)
    clothespin(d, tx + 34, ty - 4)
    clothespin(d, tx + 106, ty - 4)
    # polka-dot underpants -- the comedy centrepiece
    ux, uy = 500, line_y(570) + 6
    poly(d, [(ux, uy), (ux + 140, uy), (ux + 128, uy + 118),
             (ux + 78, uy + 74), (ux + 62, uy + 74), (ux + 12, uy + 118)],
         (255, 110, 170))
    rrect(d, ux - 2, uy - 4, ux + 142, uy + 26, 9, (255, 255, 255), width=6)
    for dx, dy in ((36, 52), (76, 44), (114, 56), (52, 86), (104, 90)):
        ellipse(d, ux + dx - 13, uy + dy - 13, ux + dx + 13, uy + dy + 13,
                (255, 255, 255), outline=None)
    clothespin(d, ux + 30, uy - 8, color=(120, 220, 120))
    clothespin(d, ux + 110, uy - 8, color=(120, 220, 120))
    # socks + a small yellow shirt at the far end
    sock(d, 668, line_y(690) + 6, (255, 150, 50))
    sock(d, 732, line_y(754) + 6, (150, 110, 255))
    shirt(d, 818, line_y(873) + 4, 110, 142, (255, 214, 64))

    # --- THE cloud: one dark cloud, parked exactly over the line -----
    puffs = [(512, 196, 168, 104), (372, 228, 118, 82), (652, 228, 118, 82),
             (442, 158, 116, 84), (584, 158, 116, 84), (512, 246, 150, 66)]
    for cx, cy, rx, ry in puffs:  # outline pass, then fill pass
        ellipse(d, cx - rx, cy - ry, cx + rx, cy + ry, CLOUD, width=9)
    for cx, cy, rx, ry in puffs:
        ellipse(d, cx - rx + 7, cy - ry + 7, cx + rx - 7, cy + ry - 7,
                CLOUD, outline=None)
    for cx, cy, rx, ry in ((420, 268, 92, 34), (612, 268, 92, 34)):
        ellipse(d, cx - rx, cy - ry, cx + rx, cy + ry, CLOUD_DARK,
                outline=None)
    # smug cloud face, looking down at its work
    ellipse(d, 446, 188, 482, 232, (255, 255, 255), width=5)
    ellipse(d, 542, 188, 578, 232, (255, 255, 255), width=5)
    ellipse(d, 456, 210, 478, 232, INK, outline=None)
    ellipse(d, 552, 210, 574, 232, INK, outline=None)
    line(d, [(442, 182), (484, 194)], width=9)   # smug slanted brows
    line(d, [(582, 182), (540, 194)], width=9)
    d.arc(box(478, 214, 548, 264), 20, 150, fill=(255, 255, 255), width=sc(8))

    # --- first fat drops: ONLY under the cloud, ONLY on the laundry --
    drops = [(218, 316, 30, 78), (400, 330, 34, 88), (570, 322, 34, 88),
             (700, 336, 27, 70), (873, 326, 25, 64), (310, 300, 24, 62),
             (486, 296, 26, 68), (764, 306, 24, 62)]
    for cx, cy, w, h in drops:
        teardrop(d, cx, cy, w, h, tilt=0.10)

    # splashes + wet spots where drops have already landed
    img_rgba = img.convert("RGBA")
    for cx, cy, r in ((225, 446, 32), (400, 468, 36), (570, 452, 34),
                      (700, 446, 26)):
        img_rgba.alpha_composite(wet_spot(d, cx, cy, r))
    img = img_rgba.convert("RGB")
    d = ImageDraw.Draw(img)
    splash(d, 225, 440, 34)
    splash(d, 400, 462, 38)
    splash(d, 570, 446, 36)
    splash(d, 700, 440, 28)

    # --- the owner, foreground centre, realising -----------------------
    ox = 512  # head centre x; head tilted up at the cloud
    # legs / shoes
    line(d, [(478, 884), (466, 972)], fill=(64, 84, 160), width=44)
    line(d, [(546, 884), (560, 972)], fill=(64, 84, 160), width=44)
    ellipse(d, 416, 962, 500, 998, (255, 84, 84), width=7)
    ellipse(d, 526, 962, 610, 998, (255, 84, 84), width=7)
    # body: teal top
    poly(d, [(446, 742), (578, 742), (596, 896), (428, 896)],
         (32, 178, 170))
    # left arm still raised, last clothespin in hand, frozen mid-hang
    line(d, [(456, 766), (374, 622)], fill=SKIN, width=36)
    line(d, [(456, 766), (414, 696)], fill=(32, 178, 170), width=46)
    rrect(d, 356, 566, 382, 624, 8, (255, 84, 84), width=6)
    line(d, [(369, 574), (369, 618)], width=5)
    ellipse(d, 342, 600, 398, 656, SKIN, width=7)
    # right arm down, holding the now-empty basket
    line(d, [(568, 766), (648, 856)], fill=SKIN, width=36)
    line(d, [(568, 766), (606, 810)], fill=(32, 178, 170), width=46)
    # empty laundry basket
    poly(d, [(606, 852), (788, 852), (762, 972), (632, 972)],
         (255, 190, 90))
    rrect(d, 596, 834, 798, 868, 14, (240, 160, 60), width=7)
    for bx in (646, 682, 718, 750):
        line(d, [(bx, 884), (bx - 6, 952)], fill=(200, 128, 44), width=10)
    line(d, [(622, 916), (774, 916)], fill=(200, 128, 44), width=10)
    d.arc(box(626, 766, 770, 872), 180, 360, fill=INK, width=sc(9))
    ellipse(d, 632, 838, 682, 884, SKIN, width=7)  # hand on handle

    # head, big for thumbnail readability
    ellipse(d, ox - 96, 548, ox + 96, 748, SKIN, width=9)
    # hair cap swept back
    d.pieslice(box(ox - 96, 536, ox + 96, 688), 180, 360, fill=HAIR)
    d.arc(box(ox - 96, 536, ox + 96, 688), 180, 360, fill=INK, width=sc(8))
    ellipse(d, ox - 96, 588, ox - 62, 644, HAIR, outline=None)
    ellipse(d, ox + 62, 588, ox + 96, 644, HAIR, outline=None)
    # ears
    ellipse(d, ox - 112, 648, ox - 82, 696, SKIN, width=7)
    ellipse(d, ox + 82, 648, ox + 112, 696, SKIN, width=7)
    # eyes rolled up at the cloud, brows raised in betrayal
    for ex in (ox - 42, ox + 42):
        ellipse(d, ex - 27, 634, ex + 27, 684, (255, 255, 255), width=6)
        ellipse(d, ex - 11, 634, ex + 11, 658, INK, outline=None)
        d.arc(box(ex - 34, 606, ex + 34, 654), 195, 345,
              fill=HAIR, width=sc(11))
    # nose, with THE drop splashing on it
    line(d, [(ox + 2, 678), (ox + 16, 702), (ox - 2, 708)], width=7)
    # flat, deadpan, betrayed mouth + one cheek line
    line(d, [(ox - 34, 726), (ox + 34, 726)], width=9)
    line(d, [(ox - 58, 706), (ox - 46, 720)], width=6)
    # the drop on the nose, and one just above the forehead
    teardrop(d, ox + 44, 588, 26, 68, tilt=0.10)
    splash(d, ox + 18, 696, 19)

    return img.resize((1024, 1024), Image.LANCZOS)


def main():
    img = draw()
    for target in ("/output/entry.png", "output/entry.png"):
        try:
            os.makedirs(os.path.dirname(target) or ".", exist_ok=True)
            img.save(target, "PNG", optimize=True)
            print(f"wrote {target} {img.size[0]}x{img.size[1]}")
            return
        except OSError:
            continue
    raise SystemExit("could not write entry.png anywhere")


if __name__ == "__main__":
    main()
