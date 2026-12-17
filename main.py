#!/usr/bin/env python3
"""World's worst alarm clock vs an impossibly sleepy orange cat.

One caption-free 1024x1024 PNG, drawn from scratch with the standard
library only (a tiny supersampled rasteriser + a hand-written PNG encoder).
The clock throws everything it has at the cat -- ringing bells, cymbals,
a trumpet, a feather, a spilled bucket of water -- while the cat, wearing
earmuffs and using its own paw as a pillow, sleeps blissfully on.
"""
import math
import os
import struct
import zlib

W = H = 1024
SS = 2                      # supersampling factor for smooth edges
CW, CH = W * SS, H * SS

INK = (38, 28, 52)          # outline colour used across the scene
CREAM = (255, 243, 214)
ORANGE = (244, 141, 44)
ORANGE_D = (201, 96, 26)
ORANGE_L = (255, 183, 102)
PINK = (244, 140, 160)
RED = (222, 52, 60)
RED_D = (168, 30, 44)
GOLD = (250, 190, 60)
TEAL = (46, 160, 158)
TEAL_D = (30, 116, 120)
SKY = (140, 200, 240)
WHITE = (255, 255, 255)


class Canvas:
    """A minimal RGB rasteriser: spans, ellipses, polygons, thick strokes."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.buf = bytearray(w * h * 3)

    def span(self, y, x0, x1, col):
        if y < 0 or y >= self.h:
            return
        x0 = max(0, int(x0)); x1 = min(self.w - 1, int(x1))
        if x1 < x0:
            return
        i = (y * self.w + x0) * 3
        n = x1 - x0 + 1
        self.buf[i:i + n * 3] = bytes(col) * n

    def vgrad(self, top, bottom, y0=0, y1=None):
        y1 = self.h if y1 is None else y1
        for y in range(y0, y1):
            t = (y - y0) / max(1, y1 - y0 - 1)
            col = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
            self.span(y, 0, self.w - 1, col)

    def rect(self, x0, y0, x1, y1, col):
        for y in range(int(y0), int(y1) + 1):
            self.span(y, x0, x1, col)

    def ellipse(self, cx, cy, rx, ry, col):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.span(y, cx - dx, cx + dx, col)

    def circle(self, cx, cy, r, col):
        self.ellipse(cx, cy, r, r, col)

    def blob(self, cx, cy, rx, ry, col, outline=INK, ow=7):
        """Ellipse with a bold cartoon outline."""
        self.ellipse(cx, cy, rx + ow, ry + ow, outline)
        self.ellipse(cx, cy, rx, ry, col)

    def poly(self, pts, col):
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            for i in range(len(pts)):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % len(pts)]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.span(y, xs[i], xs[i + 1], col)

    def poly_o(self, pts, col, outline=INK, ow=7):
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        big = []
        for x, y in pts:
            d = math.hypot(x - cx, y - cy) or 1
            big.append((x + (x - cx) / d * ow, y + (y - cy) / d * ow))
        self.poly(big, outline)
        self.poly(pts, col)

    def line(self, p1, p2, width, col):
        steps = max(2, int(math.hypot(p2[0] - p1[0], p2[1] - p1[1]) / 3))
        r = width / 2
        for i in range(steps + 1):
            t = i / steps
            self.circle(p1[0] + (p2[0] - p1[0]) * t,
                        p1[1] + (p2[1] - p1[1]) * t, r, col)

    def curve(self, p0, p1, p2, width, col):
        """Quadratic Bezier stroke."""
        steps = 60
        prev = p0
        for i in range(1, steps + 1):
            t = i / steps
            x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
            y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
            self.line(prev, (x, y), width, col)
            prev = (x, y)

    def arc(self, cx, cy, r, a0, a1, width, col, ry=None):
        steps = max(8, int(abs(a1 - a0) * r / 4))
        ry = r if ry is None else ry
        prev = None
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            p = (cx + r * math.cos(a), cy + ry * math.sin(a))
            if prev:
                self.line(prev, p, width, col)
            prev = p

    def star(self, cx, cy, r, col):
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            rad = r if i % 2 == 0 else r * 0.45
            pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
        self.poly(pts, col)


def s(v):
    """Scale a design coordinate (1024 space) to the supersampled canvas."""
    return v * SS


def draw():
    c = Canvas(CW, CH)
    # ---- night room -----------------------------------------------------
    c.vgrad((24, 34, 78), (58, 74, 128))
    # stars
    for x, y, r in [(90, 90, 10), (210, 60, 7), (420, 80, 8), (560, 55, 6),
                    (70, 250, 7), (330, 150, 6), (480, 190, 7)]:
        c.star(s(x), s(y), s(r), (255, 236, 170))
    # crescent moon, top left
    c.circle(s(130), s(140), s(52), (255, 240, 190))
    c.circle(s(162), s(122), s(46), (30, 42, 92))

    # ---- sunrise window behind the cat (it is morning already!) ---------
    wx, wy, ww, wh = 640, 60, 330, 400
    c.ellipse(s(wx + ww / 2), s(wy + 130), s(ww / 2 + 9), s(139), INK)
    c.rect(s(wx - 9), s(wy + 130), s(wx + ww + 9), s(wy + wh + 9), INK)
    c.ellipse(s(wx + ww / 2), s(wy + 130), s(ww / 2), s(130), (255, 205, 130))
    c.rect(s(wx), s(wy + 130), s(wx + ww), s(wy + wh), (255, 205, 130))
    c.ellipse(s(wx + ww / 2), s(wy + wh - 30), s(120), s(120), (255, 150, 70))
    c.ellipse(s(wx + ww / 2), s(wy + wh - 30), s(88), s(88), (255, 196, 84))
    for dx, dy in [(-150, -150), (0, -190), (150, -150), (-185, -40), (185, -40)]:
        c.line((s(wx + ww / 2 + dx * 0.72), s(wy + wh - 30 + dy * 0.72)),
               (s(wx + ww / 2 + dx), s(wy + wh - 30 + dy)), s(13), (255, 170, 80))
    c.line((s(wx + ww / 2), s(wy + 6)), (s(wx + ww / 2), s(wy + wh)), s(12), INK)
    c.line((s(wx + 4), s(wy + 240)), (s(wx + ww - 4), s(wy + 240)), s(12), INK)

    # ---- bed / blanket mound --------------------------------------------
    c.ellipse(s(512), s(1010), s(640), s(330), TEAL_D)
    c.ellipse(s(512), s(985), s(640), s(330), TEAL)
    for x in range(60, 1000, 92):            # blanket polka dots
        for y in (820, 905, 985):
            c.circle(s(x + (y % 3) * 18), s(y), s(13), (120, 215, 205))
    c.ellipse(s(700), s(745), s(300), s(70), (255, 250, 238))   # pillow
    c.ellipse(s(700), s(732), s(300), s(70), WHITE)

    # =====================================================================
    # THE CAT -- huge, curled, utterly unbothered (right side)
    # =====================================================================
    # tail curling round the front, striped
    c.curve((s(955), s(760)), (s(980), s(905)), (s(760), s(925)), s(64), INK)
    c.curve((s(955), s(760)), (s(980), s(905)), (s(760), s(925)), s(48), ORANGE)
    for t in (0.25, 0.5, 0.75):
        x = (1 - t) ** 2 * 955 + 2 * (1 - t) * t * 980 + t * t * 760
        y = (1 - t) ** 2 * 760 + 2 * (1 - t) * t * 905 + t * t * 925
        c.line((s(x - 8), s(y - 24)), (s(x + 8), s(y + 24)), s(15), ORANGE_D)
    # body
    c.blob(s(735), s(700), s(265), s(175), ORANGE, ow=s(8))
    c.ellipse(s(735), s(762), s(190), s(105), ORANGE_L)        # belly glow
    for dx in (-150, -70, 20, 110, 185):                        # back stripes
        c.arc(s(735 + dx), s(585), s(46), math.radians(200), math.radians(340),
              s(17), ORANGE_D, ry=s(60))
    # hind paw sticking out, toes up
    c.blob(s(905), s(845), s(78), s(52), ORANGE, ow=s(7))
    for dx in (-38, 0, 38):
        c.circle(s(905 + dx), s(812), s(17), PINK)
    c.ellipse(s(905), s(852), s(30), s(22), PINK)
    # head resting on the pillow, facing the clock
    hx, hy, hr = 575, 605, 148
    c.poly_o([(s(hx - 118), s(hy - 78)), (s(hx - 138), s(hy - 205)),
              (s(hx - 28), s(hy - 128))], ORANGE, ow=s(7))      # left ear
    c.poly_o([(s(hx + 118), s(hy - 78)), (s(hx + 138), s(hy - 205)),
              (s(hx + 28), s(hy - 128))], ORANGE, ow=s(7))      # right ear
    c.poly([(s(hx - 108), s(hy - 100)), (s(hx - 118), s(hy - 172)),
            (s(hx - 52), s(hy - 122))], PINK)
    c.poly([(s(hx + 108), s(hy - 100)), (s(hx + 118), s(hy - 172)),
            (s(hx + 52), s(hy - 122))], PINK)
    c.blob(s(hx), s(hy), s(hr), s(hr * 0.92), ORANGE, ow=s(8))
    for dx in (-52, 0, 52):                                     # forehead stripes
        c.line((s(hx + dx), s(hy - 128)), (s(hx + dx), s(hy - 88)), s(16), ORANGE_D)
    c.ellipse(s(hx), s(hy + 62), s(88), s(58), CREAM)           # muzzle
    # earmuffs: the cat came prepared
    c.arc(s(hx), s(hy - 6), s(hr + 16), math.radians(195), math.radians(345),
          s(20), (90, 60, 170))
    c.blob(s(hx - hr - 4), s(hy - 6), s(46), s(62), (120, 84, 205), ow=s(7))
    c.blob(s(hx + hr + 4), s(hy - 6), s(46), s(62), (120, 84, 205), ow=s(7))
    c.circle(s(hx - hr - 4), s(hy - 6), s(20), (170, 140, 235))
    c.circle(s(hx + hr + 4), s(hy - 6), s(20), (170, 140, 235))
    # blissful closed eyes + smile
    c.arc(s(hx - 62), s(hy - 18), s(34), math.radians(15), math.radians(165),
          s(11), INK, ry=s(26))
    c.arc(s(hx + 62), s(hy - 18), s(34), math.radians(15), math.radians(165),
          s(11), INK, ry=s(26))
    c.poly_o([(s(hx - 17), s(hy + 34)), (s(hx + 17), s(hy + 34)),
              (s(hx), s(hy + 54))], (230, 90, 110), ow=s(4))
    c.arc(s(hx - 24), s(hy + 52), s(26), math.radians(10), math.radians(150),
          s(9), INK, ry=s(20))
    c.arc(s(hx + 24), s(hy + 52), s(26), math.radians(30), math.radians(170),
          s(9), INK, ry=s(20))
    c.circle(s(hx - 108), s(hy + 42), s(24), (250, 170, 150))    # cheek blush
    c.circle(s(hx + 108), s(hy + 42), s(24), (250, 170, 150))
    for dy, tilt in ((-6, -14), (16, 4), (38, 22)):             # whiskers
        c.line((s(hx - 92), s(hy + 44 + dy)), (s(hx - 185), s(hy + 44 + dy + tilt)),
               s(6), (120, 80, 60))
        c.line((s(hx + 92), s(hy + 44 + dy)), (s(hx + 185), s(hy + 44 + dy + tilt)),
               s(6), (120, 80, 60))
    # front paws tucked under the chin like a pillow
    c.blob(s(hx - 66), s(hy + 138), s(72), s(40), ORANGE, ow=s(7))
    c.blob(s(hx + 66), s(hy + 138), s(72), s(40), ORANGE, ow=s(7))
    for dx in (-92, -66, -40, 40, 66, 92):
        c.line((s(hx + dx), s(hy + 118)), (s(hx + dx), s(hy + 140)), s(7), ORANGE_D)
    # sleep bubbles drifting up (no letters, just bubbles)
    for bx, by, br in [(640, 385, 15), (685, 318, 23), (740, 238, 33), (805, 145, 44)]:
        c.circle(s(bx), s(by), s(br), (190, 220, 250))
        c.circle(s(bx - br * 0.35), s(by - br * 0.35), s(br * 0.32), WHITE)

    # =====================================================================
    # THE CLOCK -- small, red, frantic, losing (left side)
    # =====================================================================
    kx, ky, kr = 262, 525, 168
    # motion arcs around the whole clock
    for r, a0, a1 in [(238, 150, 215), (272, 158, 208)]:
        c.arc(s(kx), s(ky), s(r), math.radians(a0), math.radians(a1), s(13),
              (255, 214, 90))
    # legs, mid-jump, one shoe flying off
    c.line((s(kx - 78), s(ky + 150)), (s(kx - 118), s(ky + 238)), s(30), INK)
    c.line((s(kx + 78), s(ky + 150)), (s(kx + 128), s(ky + 222)), s(30), INK)
    c.blob(s(kx - 138), s(ky + 252), s(52), s(30), (60, 60, 90), ow=s(6))
    c.blob(s(kx + 150), s(ky + 292), s(48), s(27), (60, 60, 90), ow=s(6))  # lost shoe
    c.arc(s(kx + 150), s(ky + 235), s(38), math.radians(200), math.radians(320),
          s(8), SKY)
    # arms: left arm crashing a cymbal, right arm tickling with a feather
    c.curve((s(kx - 150), s(ky + 30)), (s(kx - 235), s(ky - 40)),
            (s(kx - 182), s(ky - 52)), s(34), INK)
    c.curve((s(kx - 150), s(ky + 30)), (s(kx - 235), s(ky - 40)),
            (s(kx - 182), s(ky - 52)), s(22), RED)
    c.blob(s(kx - 182), s(ky - 86), s(66), s(23), GOLD, ow=s(6))   # cymbal
    c.circle(s(kx - 182), s(ky - 97), s(18), (255, 220, 120))
    for a in (200, 240, 285, 330):
        ar = math.radians(a)
        c.line((s(kx - 182 + 78 * math.cos(ar)), s(ky - 86 + 36 * math.sin(ar))),
               (s(kx - 182 + 100 * math.cos(ar)), s(ky - 86 + 50 * math.sin(ar))),
               s(9), (255, 214, 90))
    c.curve((s(kx + 150), s(ky + 55)), (s(kx + 240), s(ky + 95)),
            (s(kx + 262), s(ky + 150)), s(34), INK)
    c.curve((s(kx + 150), s(ky + 55)), (s(kx + 240), s(ky + 95)),
            (s(kx + 262), s(ky + 150)), s(22), RED)
    # feather on a stick, aimed at the cat's nose, doing nothing
    c.line((s(kx + 262), s(ky + 150)), (s(520), s(712)), s(10), (150, 105, 60))
    for i in range(6):
        t = i / 5
        fx, fy = 524 + 78 * t, 710 - 58 * t
        c.ellipse(s(fx), s(fy), s(34 - 14 * t), s(15), (250, 250, 255))
        c.ellipse(s(fx), s(fy + 9), s(30 - 13 * t), s(11), (214, 226, 246))
    c.line((s(516), s(718)), (s(606), s(650)), s(6), (170, 185, 215))
    # bells + hammer, ringing themselves ragged
    c.line((s(kx - 105), s(ky - 128)), (s(kx - 148), s(ky - 196)), s(22), INK)
    c.line((s(kx + 105), s(ky - 128)), (s(kx + 148), s(ky - 196)), s(22), INK)
    c.blob(s(kx - 162), s(ky - 212), s(78), s(52), GOLD, ow=s(7))
    c.blob(s(kx + 162), s(ky - 212), s(78), s(52), GOLD, ow=s(7))
    c.line((s(kx), s(ky - kr)), (s(kx + 34), s(ky - kr - 66)), s(16), INK)
    c.blob(s(kx + 44), s(ky - kr - 78), s(30), s(30), RED_D, ow=s(6))
    for bx in (kx - 162, kx + 162):
        for r in (102, 128):
            c.arc(s(bx), s(ky - 212), s(r), math.radians(215), math.radians(325),
                  s(10), (255, 214, 90))
    # body + face
    c.blob(s(kx), s(ky), s(kr), s(kr), RED, ow=s(9))
    c.blob(s(kx), s(ky), s(kr - 34), s(kr - 34), CREAM, ow=s(6))
    for i in range(12):                                     # tick marks, no numerals
        a = i * math.pi / 6
        big = i % 3 == 0
        r1 = kr - (66 if big else 56)
        c.line((s(kx + r1 * math.cos(a)), s(ky + r1 * math.sin(a))),
               (s(kx + (kr - 44) * math.cos(a)), s(ky + (kr - 44) * math.sin(a))),
               s(11 if big else 7), INK)
    # hands pointing at wake-up o'clock
    c.line((s(kx), s(ky + 58)), (s(kx - 52), s(ky - 6)), s(17), INK)
    c.line((s(kx), s(ky + 58)), (s(kx + 78), s(ky + 16)), s(13), INK)
    c.circle(s(kx), s(ky + 58), s(15), RED_D)
    # bulging eyes staring at the cat, screaming mouth, sweat flying
    for ex in (kx - 56, kx + 56):
        c.blob(s(ex), s(ky - 52), s(42), s(48), WHITE, ow=s(6))
        c.circle(s(ex + 16), s(ky - 44), s(17), INK)
        c.circle(s(ex + 22), s(ky - 52), s(6), WHITE)
    c.line((s(kx - 98), s(ky - 100)), (s(kx - 26), s(ky - 124)), s(13), INK)
    c.line((s(kx + 98), s(ky - 100)), (s(kx + 26), s(ky - 124)), s(13), INK)
    c.blob(s(kx), s(ky + 118), s(40), s(34), (120, 30, 40), ow=s(6))  # open mouth
    c.ellipse(s(kx), s(ky + 134), s(24), s(14), (240, 110, 130))
    # trumpet blasted from the side of its mouth, notes bouncing off earmuffs
    c.poly_o([(s(kx + 112), s(ky + 92)), (s(kx + 196), s(ky + 58)),
              (s(kx + 196), s(ky + 158)), (s(kx + 112), s(ky + 134))], GOLD, ow=s(6))
    c.ellipse(s(kx + 196), s(ky + 108), s(15), s(50), (255, 220, 120))
    for nx, ny, nr in [(486, 560, 14), (452, 500, 18), (492, 438, 13)]:
        c.circle(s(nx), s(ny), s(nr), (255, 214, 90))
        c.line((s(nx + nr - 3), s(ny)), (s(nx + nr - 3), s(ny - nr * 2.6)),
               s(8), (255, 214, 90))
    for dx, dy in [(-196, -96), (-228, -30), (196, -120), (-180, 60)]:
        c.poly_o([(s(kx + dx), s(ky + dy - 30)), (s(kx + dx - 17), s(ky + dy + 14)),
                  (s(kx + dx + 17), s(ky + dy + 14))], SKY, ow=s(4))
        c.circle(s(kx + dx), s(ky + dy + 14), s(17), SKY)
    # spilled bucket of water at its feet -- already tried that too
    c.poly_o([(s(88), s(872)), (s(196), s(872)), (s(178), s(962)),
              (s(106), s(962))], (110, 130, 160), ow=s(6))
    c.ellipse(s(142), s(872), s(54), s(15), SKY)
    c.ellipse(s(300), s(952), s(120), s(24), (120, 190, 235))
    c.ellipse(s(268), s(944), s(52), s(13), (170, 220, 250))
    for dx, dy in [(210, 918), (252, 896), (356, 922)]:
        c.circle(s(dx), s(dy), s(11), SKY)
    return c


def downsample(c):
    out = bytearray(W * H * 3)
    src, sw = c.buf, c.w
    for y in range(H):
        r0 = (2 * y) * sw * 3
        r1 = (2 * y + 1) * sw * 3
        o = y * W * 3
        for x in range(W):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            j = o + 3 * x
            out[j] = (src[i0] + src[i0 + 3] + src[i1] + src[i1 + 3]) >> 2
            out[j + 1] = (src[i0 + 1] + src[i0 + 4] + src[i1 + 1] + src[i1 + 4]) >> 2
            out[j + 2] = (src[i0 + 2] + src[i0 + 5] + src[i1 + 2] + src[i1 + 5]) >> 2
    return bytes(out)


def png_bytes(rgb, w, h):
    raw = b"".join(b"\x00" + rgb[y * w * 3:(y + 1) * w * 3] for y in range(h))

    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(
            ">I", zlib.crc32(body) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    if W != 1024 or H != 1024 or SS < 1:
        raise ValueError("canvas must stay 1024x1024 with supersampling >= 1")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(downsample(draw()), W, H)
    if not data.startswith(b"\x89PNG\r\n\x1a\n") or len(data) < 1000:
        raise ValueError("generated bytes are not a plausible PNG")
    target = os.path.join(out_dir, "entry.png")
    with open(target, "wb") as f:
        f.write(data)
    with open(target, "rb") as f:
        if f.read() != data:
            raise IOError("read-back does not match written PNG bytes")


if __name__ == "__main__":
    main()
