"""Pixel renderer. All layout units are relative to the 400 x 450 room."""

import pygame as pg
import json, math
from math import sin, cos, pi
from functools import lru_cache
from story import ROOT, WORLD

AS = ROOT / "assets"
LIGHTS = json.loads((AS / "lights.json").read_text())
GOLD = (255, 211, 121)
CREAM = (255, 241, 202)
INK = (19, 26, 48)
RED = (147, 43, 55)
COLORS = [
    (255, 196, 61),
    (255, 83, 76),
    (100, 245, 143),
    (100, 205, 255),
    (255, 159, 212),
]
GIFTS = [(162, 284), (205, 292), (239, 278)]


def ease(v):
    x = min(1, max(0, v))
    return x * x * (3 - 2 * x)


def count(t):
    return int(t * 88 / 10.5) if t < 10.5 else math.ceil(88 * (1 - ease((t - 20) / 9)))


@lru_cache(80)
def font(size, style=0):
    return pg.font.Font(
        str(
            AS / (["DejaVuSans-Bold", "DejaVuSerif-Bold", "DejaVuSans"][style] + ".ttf")
        ),
        size,
    )


class Art:
    def __init__(self, photo=""):
        self.s = pg.Surface((400, 450))
        self.a = {
            f.stem: pg.image.load(str(f)).convert_alpha()
            for f in AS.glob("*.png")
            if f.stem not in ["26", "16", "font", "ref"]
        }
        if photo:
            try:
                p = pg.image.load(str(ROOT / photo)).convert_alpha()
                r = pg.Rect(0, 0, 1, 1).fit(p.get_rect())
                r.center = p.get_rect().center
                self.a["photo"] = p.subsurface(r)
            except (pg.error, OSError, ValueError, TypeError):
                pass
        self.backdrop = pg.Surface((400, 450))
        self.s.fill((9, 15, 36))
        self.glow(200, 210, 245, (28, 44, 72))
        self.backdrop.blit(self.s, (0, 0))
        self.motion = True

    @lru_cache(240)
    def resize(self, key, w, h, flip):
        a = self.a[key]
        if not h:
            h = max(1, round(a.get_height() * w / a.get_width()))
        b = pg.transform.smoothscale(a, (w, h))
        return pg.transform.flip(b, True, False) if flip else b

    def put(self, k, x, y, w, h=0, alpha=1, angle=0, flip=False, light=1):
        if w < 1 or alpha <= 0:
            return
        a = self.resize(str(k), round(w), round(h), flip)
        if angle:
            a = pg.transform.rotate(a, angle)
        if light < 1:
            a = a.copy()
            a.fill(
                (
                    int(255 * light),
                    int(255 * light),
                    int(255 * min(1, light + 0.12)),
                    255,
                ),
                special_flags=pg.BLEND_RGBA_MULT,
            )
        if alpha < 1:
            a = a.copy()
            a.set_alpha(int(255 * alpha))
        self.s.blit(a, a.get_rect(center=(round(x), round(y))))

    @lru_cache(96)
    def halo(self, r, c):
        a = pg.Surface((2 * r, 2 * r), pg.SRCALPHA)
        for i in range(r, 0, -1):
            pg.draw.circle(a, (*c, round(255 * (1 - i / r) ** 1.6)), (r, r), i)
        return a

    def glow(self, x, y, r, c=GOLD, v=1):
        if v > 0:
            a = self.halo(r, c)
            a.set_alpha(round(255 * min(v, 1)))
            self.s.blit(a, (round(x) - r, round(y) - r))

    def shade(self, v=0.72, c=(3, 8, 28), rect=None):
        r = pg.Rect(rect or (0, 0, 400, 450))
        a = pg.Surface(r.size)
        a.fill(c)
        a.set_alpha(round(v * 255))
        self.s.blit(a, r)

    def label(self, s, x, y, size=13, color=CREAM, style=0, limit=390):
        f = font(size, style)
        while size > 8 and f.size(s)[0] > limit:
            size -= 1
            f = font(size, style)
        a = f.render(s, True, color)
        self.s.blit(a, a.get_rect(center=(x, y)))

    def panel(self, r, fill=INK, edge=(181, 133, 69)):
        r = pg.Rect(r)
        pg.draw.rect(self.s, (7, 12, 26), r.move(0, 3), border_radius=6)
        pg.draw.rect(self.s, fill, r, border_radius=6)
        pg.draw.rect(self.s, edge, r, 1, border_radius=6)

    def back(self, t):
        self.s.blit(self.backdrop, (0, 0))
        for i in range(75):
            b = int(150 + 50 * sin(3 * t + i))
            pg.draw.rect(
                self.s,
                (b, b, 200),
                (97 * i % 400, (41 * i * i + 17 * i) % 450, 1 + i % 2, 1 + i % 2),
            )

    def snow(self, t, r, amount=95):
        self.s.set_clip(r)
        x, y, w, h = r
        for i in range(amount):
            k = 1 + (i % 3 == 0)
            pg.draw.rect(
                self.s,
                (195, 220, 255) if k == 1 else (255, 255, 255),
                (
                    x + (i * 73.131 + 4 * sin(t * pi / 3 + i) + 13) % w,
                    y + (i * 37.29 + t * h * k / 6) % h,
                    k,
                    k,
                ),
            )
        self.s.set_clip(None)

    def window(self, t, flight=-1, extra=False):
        self.put(21, 307, 125, 151, 144)
        if self.motion:
            self.snow(t, (235, 57, 144, 132), 190 if extra else 65)
        if 0 <= flight < 4:
            self.s.set_clip((235, 57, 144, 132))
            self.glow(307, 103, 87, (103, 154, 241), 0.55)
            x = 155 + flight * 63
            y = 105 - 14 * sin(pi * flight / 4)
            pg.draw.line(
                self.s, (15, 10, 35), (int(x + 16), int(y)), (int(x + 50), int(y))
            )
            self.put(55, x, y, 52)
            self.put(56 + int(flight * 8) % 4, x + 48, y - 4, 48)
            self.s.set_clip(None)
        self.put(20, 307, 131, 195, 175)

    def tabby(self, t, twitch, b):
        # Keep the paws planted while the back rises.
        a = self.resize("1", 116, 66, False)
        if b < 1:
            a = a.copy()
            a.fill(
                (int(255 * b), int(255 * b), int(255 * min(1, b + 0.14)), 255),
                special_flags=pg.BLEND_RGBA_MULT,
            )
        self.s.blit(a, (58, 335))
        if not self.motion:
            return
        breath = round(1 - cos(2 * pi * t / 5))
        self.s.set_clip((119, 324, 62, 56))
        self.put(1, 116, 368 - breath, 116, 66 + breath * 2)
        self.s.set_clip(None)
        if twitch > 0:
            ear = a.subsurface((35, 9, 23, 20))
            tip = pg.transform.rotate(
                ear, round(10 * sin(19 * twitch) * sin(pi * twitch))
            )
            self.s.blit(tip, tip.get_rect(center=(104, 354)))
        tail = a.subsurface((39, 52, 19, 12))
        self.s.blit(tail, (97, 387 - round(1.3 * (1 + sin(2 * pi * t / 5)))))

    def room(self, t, clock, steam=-1, twitch=0, snowfall=False, flight=-1):
        n = count(t)
        l = ease((t - 10.5) / 1.5) * (1 - ease((t - 20) / 8))
        b = 0.22 + 0.61 * l + 0.17 * n / 88
        m = clock if self.motion else 0
        self.put(23, 200, 225, 400, 450)
        self.put(6, 152, 365, 302, 132)
        self.put(22, 392, 180, 51, 231)
        self.put(7, 78, 224, 144, 113)
        self.put(8, 77, 256, 71, 23)
        self.put(10, 78, 181, 144, 17)
        self.put(11, 78, 200, 102, 26)
        self.put(24, 35, 169, 38)
        self.put(12, 75, 110, 65, 72)
        self.shade(1 - b)
        self.window(m, flight, snowfall)
        self.put(13, 194, 176, 124, 228, light=b)
        self.put(14, 194, 67, 36, light=b)
        if l:
            self.glow(78, 268, 105, (255, 115, 28), l * (0.4 + 0.06 * sin(10 * m)))
            self.put(9, 77, 245, 68, 34, l)
            for j in range(6):
                f = (m * 1.85 + j * 0.377) % 1
                self.put(
                    25,
                    52 + 10 * j + 1.8 * sin(m * 9 + j),
                    252 - f * 21,
                    8,
                    15 + 9 * sin(pi * f),
                    l * sin(pi * f),
                    sin(10 * m + j) * 13,
                )
                if self.motion:
                    pg.draw.circle(
                        self.s,
                        GOLD,
                        (round(53 + 10 * j + 2 * cos(m * 8 + j)), round(234 - f * 18)),
                        1,
                    )
            for x, y in [(21, 164), (49, 158)]:
                self.glow(x, y, 18, (255, 158, 57), l * 0.8)
                self.put(25, x, y, 5, 10 + 2 * sin(11 * m + x), l)
            self.glow(194, 67, 56, GOLD, l * 0.8)
            self.put(15, 194, 67, 48 + 6 * sin(m * 5), alpha=l)
        for i, (x, y) in enumerate(LIGHTS[:n]):
            col = COLORS[i % 5]
            self.glow(x, y, 10, col, 0.78 + 0.15 * sin(4 * m + i))
            pg.draw.rect(self.s, col, (x - 2, y - 2, 4, 4))
            pg.draw.rect(self.s, CREAM, (x - 1, y - 1, 2, 2))
        if t < 10.5 and self.motion:
            for i in reversed(range(8)):
                u = max(0, t * 88 / 10.5 - i * 0.13)
                a = LIGHTS[int(u)]
                z = LIGHTS[min(87, int(u) + 1)]
                self.put(
                    15,
                    a[0] + (z[0] - a[0]) * (u % 1),
                    a[1] + (z[1] - a[1]) * (u % 1),
                    23 - 2 * i,
                )
        self.put(2, 284, 288, 123, 145, light=b)
        for j, (x, y) in enumerate(GIFTS):
            self.put(17 + j, x, y, [44, 57, 42][j], light=b)
        self.put(3, 357, 342, 80, 90, light=b)
        self.put(4, 345, 292, 26, light=b)
        self.put(5, 374, 302, 30, light=b)
        self.tabby(m, twitch, b)
        if steam >= 0:
            for i in range(98):
                u = i / 98
                if u > steam * 0.62:
                    continue
                a = pi * u
                dx = 13 * sin(a) ** 3
                dy = -(10 * cos(a) - 4 * cos(2 * a) - 2 * cos(3 * a))
                for sign in [-1, 1]:
                    pg.draw.circle(
                        self.s,
                        CREAM,
                        (round(343 + sign * dx), round(254 + dy - 3 * steam)),
                        1,
                    )
            for i in range(17):
                self.s.set_at((343 + round(2 * sin(i * 0.45 + m * 3)), 278 - i), CREAM)

    def village(self, r):
        t = r.clock
        cam = max(0, min(WORLD["length"] - 400, r.x - 165))
        if r.finish is not None:
            cam += ease(r.finish) * (WORLD["length"] - 400 - cam)
        self.put(53, 138 - cam * 0.015, 225, 800, 450)
        self.put(54, 352 - cam * 0.33, 273, 1512, 214)
        if self.motion:
            self.snow(t, (0, 0, 400, 380))
        for j in range(4):
            self.put(49, 500 + j * 998 - cam, 415, 1000, 72)
        for pos in WORLD["banks"]:
            self.put(50, pos - cam, 369, 86, 24)
        a = ease((r.finish or 0) - 0.2)
        x = 1846 - cam
        self.put(51, x, 238, 215, 284)
        self.put(52, x, 238, 215, 284, a)
        if a:
            self.glow(x, 120, 62, GOLD, a * (0.74 + 0.22 * sin(6 * t)))
        for j, (x, y) in enumerate(WORLD["flakes"]):
            if j not in r.collected and -30 < x - cam < 430:
                yy = 379 - y + 3 * sin(4 * t + j)
                self.glow(x - cam, yy, 26, GOLD, 0.55)
                self.put(30, x - cam, yy, 25)
        pose = r.pose()
        h = {
            31: 83,
            35: 77,
            39: 77,
            40: 72,
            41: 87,
            42: 77,
            43: 67,
            44: 78,
            45: 73,
            46: 65,
            47: 81,
        }.get(pose, 82)
        x = r.x - cam
        pg.draw.ellipse(self.s, (82, 98, 158), (x - 19, 378, 38, 5))
        self.put(
            pose,
            x,
            380 - r.y - h / 2 - (5 if pose in [35, 39] else 0),
            round(h * self.a[str(pose)].get_width() / self.a[str(pose)].get_height()),
            h,
            flip=r.face < 0,
        )
        if r.spark:
            sx, sy, start = r.spark
            u = (t - start) * 2
            if u < 1:
                self.put(48, sx - cam, 379 - sy, 48 + u * 60, alpha=1 - u)
