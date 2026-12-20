"""Scene controller for The Last Wish."""

import pygame as pg
import json, math
from math import sin, pi
from art import Art, AS, CREAM, GOLD, RED, INK, GIFTS, ease, font
from story import Story, Run, ROOT, WORLD


class Audio:
    def __init__(self):
        self.bank = {}
        if pg.mixer.get_init():
            for n in range(79, 86):
                try:
                    self.bank[n] = pg.mixer.Sound(str(AS / f"{n}.wav"))
                except (pg.error, OSError):
                    pass
        self.muted = False

    def cue(self, n):
        if n in self.bank and not self.muted:
            self.bank[n].play()

    def mix(self, mute, fire, quiet):
        if not self.bank:
            return
        if mute:
            if not self.muted:
                pg.mixer.stop()
        self.muted = mute
        if mute:
            return
        for i, n, v in [(0, 79, 0.10 if quiet else 0.34), (1, 81, 0.5 if fire else 0)]:
            if n in self.bank:
                c = pg.mixer.Channel(i)
                if not c.get_busy():
                    c.play(self.bank[n], loops=-1)
                c.set_volume(v)


def paginate(value, width=248, rows=8):
    lines = []
    for block in value.split("\n"):
        line = ""
        for word in block.split():
            if line and font(14, 2).size(line + " " + word)[0] > width:
                lines.append(line)
                line = ""
            while font(14, 2).size(word)[0] > width:
                cut = 1
                while cut < len(word) and font(14, 2).size(word[: cut + 1])[0] <= width:
                    cut += 1
                lines.append(word[:cut])
                word = word[cut:]
            line = (line + " " + word).strip()
        lines.append(line)
    return [lines[i : i + rows] for i in range(0, len(lines), rows)] or [[]]


class Game:
    def __init__(self, folder=None):
        self.story = Story(folder)
        self.d = self.story.data
        self.words = json.loads(
            (ROOT / "data/wishes.json").read_text(encoding="utf-8-sig")
        )
        self.art = Art(self.words.get("photo"))
        self.audio = Audio()
        self.audio.mix(self.d["mute"], False, False)
        self.clock = 0
        self.run = None
        self.paused = self.confirm = self.quit = False
        self.buttons = []
        self.hot = None
        self.focus = -1
        self.hold = 0
        self.extra = 0
        self.steam = -1
        self.twitch = 0
        self.page = 0
        self.flip = -1
        self.watch_return = ("room", 0, 0)
        self.flash = -1
        self.returning = False
        self.fullscreen = False
        self.goto("intro")

    def goto(self, scene):
        self.scene = scene
        self.t = 0
        self.focus = -1
        self.hot = None
        self.buttons = []
        self.hold = 0
        self.page = 0
        if scene == "letter":
            msg = self.words["letter"]
            msg += "\n\nWith love" + (
                ", " + self.words["sender"] if self.words["sender"] else ""
            )
            self.pages = paginate(msg)
        if scene == "memory":
            self.flip = -1
            self.pages = paginate(self.words["memory"])
        if scene == "wish":
            self.pages = paginate(self.words["wish"])
        if scene == "finale":
            self.audio.cue(84)

    def home(self):
        if self.run:
            self.run.save()
            self.run = None
            self.returning = True
        self.goto(
            "finale" if len(self.d["gifts"]) == 3 and not self.d["final"] else "room"
        )

    def start_run(self, replay=False):
        self.run = Run(self.story, replay)
        self.goto("run")

    def open(self, n):
        self.gift = n
        self.audio.cue(82)
        self.goto("opening")
        self.flash = -1

    def reward(self, n):
        if self.story.award(n):
            self.audio.cue(80)
            self.flash = n

    def pause(self):
        self.paused = not self.paused
        self.hold = 0
        self.confirm = False
        self.focus = -1
        self.buttons = []
        self.hot = None
        if self.run:
            self.run.save()
        if self.audio.bank:
            if self.paused:
                pg.mixer.pause()
            else:
                pg.mixer.unpause()

    def act(self, key):
        self.hold = 0
        if key in ("mute", "assist", "reduced"):
            self.d[key] = not self.d[key]
            self.story.save()
            if key == "mute":
                self.audio.mix(self.d[key], False, True)
                if self.paused and self.audio.bank:
                    pg.mixer.pause()
        elif key == "pause":
            self.pause()
        elif key == "quit":
            self.quit = True
        elif key == "reset":
            self.confirm = True
            self.focus = -1
            self.buttons = []
        elif key == "cancel":
            self.confirm = False
            self.focus = -1
            self.buttons = []
        elif key == "yes" and self.confirm:
            self.story.reset()
            self.run = None
            self.returning = False
            self.flash = -1
            self.pause()
            self.goto("intro")
        elif key == "watch":
            if self.paused:
                self.pause()
            self.watch_return = (self.scene, self.t, self.page)
            self.goto("watch")
        elif key == "leavewatch":
            self.scene, self.t, self.page = self.watch_return
            self.buttons = []
            self.focus = -1
            self.hot = None
        elif key == "home":
            if self.paused:
                self.pause()
            self.home()
        elif key == "skip":
            if self.scene == "intro":
                self.home()
            elif self.scene == "music":
                self.reward(1)
                self.goto("wish")
            elif self.scene == "finale":
                self.deliver()
            elif self.scene == "opening":
                self.reveal()
        elif key.startswith("gift"):
            self.open(int(key[-1]))
        elif key == "cat":
            self.twitch = 1
        elif key == "mug":
            self.steam = 0
        elif key == "snow":
            self.extra = 5
        elif key == "flip" and self.flip < 0:
            self.flip = 0
            self.audio.cue(82)
        elif key == "next":
            self.page = min(self.page + 1, len(self.pages) - 1)
        elif key == "prev":
            self.page = max(0, self.page - 1)
        elif key == "jump" and self.run:
            self.run.jump()
        elif key in ("left", "right"):
            self.hold = 1 if key == "right" else -1
        elif key == "bypass":
            if self.paused:
                self.pause()
            self.reward(2)
            self.home()
        elif key == "replay":
            self.flash = -1
            self.start_run(True)
        elif key == "letter":
            self.goto("letter")
            self.audio.cue(82)

    def deliver(self):
        self.d["final"] = True
        self.story.save()
        self.goto("envelope")
        self.audio.cue(80)

    def reveal(self):
        if self.gift == 0:
            self.goto("memory")
        elif self.gift == 1:
            self.goto("music")
            self.audio.cue(85)
        else:
            self.start_run(2 in self.d["gifts"])

    def update(self, dt, axis=0):
        if self.paused:
            return
        self.clock += dt
        old = self.t
        self.t += dt
        self.extra = max(0, self.extra - dt)
        self.twitch = max(0, self.twitch - dt)
        if self.steam >= 0:
            self.steam += dt
            if self.steam >= 3:
                self.steam = -1
        s = self.scene
        t = self.t
        self.art.motion = not self.d["reduced"]
        self.audio.mix(
            self.d["mute"],
            (s == "room" or (s in ("intro", "watch") and 11 < t < 26)),
            s in ("music", "wish", "finale"),
        )
        if s in ("watch", "intro") and old < 10.5 <= t:
            self.audio.cue(80)
        if s == "intro" and t >= 12:
            self.home()
        elif s == "watch":
            self.t %= 30
        elif s == "opening" and t >= 1.9:
            self.reveal()
        elif s == "memory" and self.flip >= 0:
            self.flip += dt
            if self.flip >= 0.55 and 0 not in self.d["gifts"]:
                self.reward(0)
        elif s == "music" and t >= 2.85:
            self.reward(1)
            self.goto("wish")
        elif s == "run":
            r = self.run
            if r.update(dt, axis or self.hold):
                self.audio.cue(83)
            if r.finish is not None:
                if r.finish >= 0.55 and 2 not in self.d["gifts"]:
                    self.reward(2)
                if r.finish >= 3.2:
                    self.home()
        elif s == "finale":
            if old < 2.5 <= t:
                self.audio.cue(80)
            if t >= 7.8:
                self.deliver()

    def key(self, k, shift=False):
        if k == pg.K_m:
            self.act("mute")
            return
        if k == pg.K_F11:
            self.fullscreen = not self.fullscreen
            return
        if k == pg.K_ESCAPE:
            if self.confirm:
                self.act("cancel")
            elif self.paused:
                self.pause()
            elif self.scene == "watch":
                self.act("leavewatch")
            elif self.scene in ("memory", "wish", "letter", "opening", "music"):
                self.home()
            else:
                self.pause()
            return
        if not self.paused:
            if self.scene == "watch":
                return
            if self.scene == "run" and k == pg.K_p:
                self.pause()
                return
            if k == pg.K_SPACE:
                if self.scene == "run":
                    self.act("jump")
                    return
                if self.scene in ("opening", "intro", "music", "finale"):
                    self.act("skip")
                    return
            if self.scene == "run" and k in (pg.K_LEFT, pg.K_RIGHT):
                return
        if not self.buttons:
            return
        if k in (pg.K_TAB, pg.K_RIGHT, pg.K_LEFT, pg.K_DOWN, pg.K_UP):
            delta = -1 if shift or k in (pg.K_UP, pg.K_LEFT) else 1
            self.focus = (
                (self.focus + delta) % len(self.buttons)
                if self.focus >= 0
                else (0 if delta == 1 else len(self.buttons) - 1)
            )
            self.hot = None
        if k in (pg.K_RETURN, pg.K_KP_ENTER, pg.K_SPACE):
            index = self.focus if self.focus >= 0 else 0
            if self.confirm and self.focus < 0:
                return
            self.act(self.buttons[index % len(self.buttons)][0])

    def pointer(self, pos, click=False):
        self.focus = -1
        self.hot = next(
            (key for key, r in reversed(self.buttons) if r.collidepoint(pos)), None
        )
        if click and self.hot:
            self.act(self.hot)

    def button(self, key, title, x, y, w=94, h=28, hidden=False):
        r = pg.Rect(0, 0, w, h)
        r.center = (x, y)
        selected = self.hot == key or len(self.buttons) == self.focus
        self.buttons.append((key, r))
        if hidden:
            if selected:
                pg.draw.rect(self.art.s, GOLD, r, 2, border_radius=5)
        else:
            self.art.panel(
                r, RED if selected else INK, GOLD if selected else (164, 125, 79)
            )
            self.art.label(title, x, y, 12, CREAM, 0, w - 8)

    def pause_menu(self):
        a = self.art
        a.shade()
        self.buttons = []
        a.panel((55, 34, 290, 382))
        if self.confirm:
            a.label("Start again?", 200, 114, 23, GOLD, 1)
            a.label("Your saved gifts and score will reset.", 200, 170, 12)
            self.button("cancel", "Keep progress", 200, 240, 190)
            self.button("yes", "Reset story", 200, 283, 190)
            return
        a.label("Paused", 200, 65, 22, GOLD, 1)
        opts = [
            ("pause", "Resume"),
            ("mute", "Sound   " + ("off" if self.d["mute"] else "on")),
            ("reduced", "Reduced motion   " + ("on" if self.d["reduced"] else "off")),
            ("assist", "Auto-jump   " + ("on" if self.d["assist"] else "off")),
        ]
        if self.scene == "run":
            opts.append(("bypass", "Finish story • skip run"))
        if self.scene in ("room", "letter", "envelope"):
            opts.append(("watch", "Watch room"))
        if self.scene == "watch":
            opts.append(("leavewatch", "Leave watch mode"))
        elif self.scene != "room":
            opts.append(("home", "Back to room"))
        opts.extend([("reset", "New story"), ("quit", "Quit")])
        for j, (k, v) in enumerate(opts):
            self.button(k, v, 200, 101 + 36 * j, 218)
        a.label("M   Sound    /    F11   Fullscreen", 200, 393, 11)

    def room_ui(self):
        a = self.art
        for j, (x, y) in enumerate(GIFTS):
            self.button("gift" + str(j), "", x, y, 39 if j != 1 else 45, 51, True)
            if j in self.d["gifts"]:
                pg.draw.circle(a.s, INK, (x, y - 29), 7)
                pg.draw.lines(
                    a.s,
                    GOLD,
                    False,
                    [(x - 4, y - 29), (x - 1, y - 26), (x + 4, y - 32)],
                    2,
                )
            elif a.motion:
                a.put(15, x, y - 24, 13 + 4 * sin(3 * self.clock + j))
        self.button("cat", "", 116, 370, 120, 72, True)
        self.button("mug", "", 345, 291, 33, 33, True)
        self.button("snow", "", 307, 122, 143, 138, True)
        a.panel((10, 10, 103, 26))
        a.label(f"Gifts  {len(self.d['gifts'])} / 3", 61, 23, 12, GOLD)
        self.button("watch", "Watch", 280, 23, 65, 26)
        self.button("pause", "Menu", 355, 23, 66, 26)
        if self.d["final"]:
            self.button("letter", "Read again", 122, 425, 141)
            self.button("replay", "Replay game", 278, 425, 141)
        else:
            current = self.hot or (
                self.buttons[self.focus][0]
                if 0 <= self.focus < len(self.buttons)
                else ""
            )
            hint = {
                "gift0": "Memory card",
                "gift1": "Music box",
                "gift2": "Snowflake Run",
                "cat": "Sleeping tabby",
                "mug": "Hot cocoa",
                "snow": "More snow",
            }.get(current, "Choose a gift   •   Click or Tab + Enter")
            a.panel((34, 413, 332, 27))
            a.label(hint, 200, 426, 12)

    def opening(self):
        a = self.art
        t = self.t
        p = ease((t - 0.32) / 0.81)
        q = ease((t - 1.05) / 0.8)
        n = self.gift
        k = 62 + n
        y = [341, 360, 335][n]
        a.back(self.clock)
        a.glow(200, 297, 133, (255, 171, 71), 0.74 * p)
        a.put(str(k) + "base", 200, y, 165)
        a.put(
            str(k) + "lid",
            200 - 119 * p,
            y - [82, 48, 86][n] - (94 if a.motion else 0) * sin(pi * p) + 36 * p,
            179 - 48 * p,
            angle=24 * p if a.motion else 0,
        )
        if a.motion:
            for j in range(12):
                u = (t - 0.55 - j * 0.046) / 0.8
                if 0 < u < 1:
                    a.put(
                        15,
                        200 + (-1) ** j * (28 + u * (78 + j % 4 * 17)),
                        y - 26 - u * (110 + 15 * (j % 4)),
                        8 + 5 * sin(u * pi),
                        alpha=sin(u * pi),
                    )
        if q > 0:
            a.put([27, 29, 30][n], 200, 258 - 122 * q, [180, 186, 109][n] * q, alpha=q)
        if self.t > 1.46 and n == 2:
            p = ease((t - 1.46) / 0.44)
            if a.motion:
                a.put(21, 200, 208, 90 + 395 * p, 90 + 395 * p, p)
                a.put(20, 200, 208, 125 + 535 * p, 112 + 481 * p, p)
            a.shade(ease((p - 0.48) / 0.52), c=(15, 33, 77))
        self.button("skip", "Skip", 348, 24, 75)

    def message(self):
        a = self.art
        s = self.scene
        a.back(self.clock)
        if s == "memory":
            if self.flip < 0:
                a.put(27, 200, 207, 310)
                if "photo" in a.a:
                    a.put("photo", 200, 207, 256, 256)
                self.button("flip", "Turn card", 200, 399, 146)
                return
            if self.flip < 0.55:
                a.put(
                    27 if self.flip < 0.275 else 28,
                    200,
                    207,
                    310 * abs(math.cos(pi * self.flip / 0.55)),
                    310,
                )
                return
        paper = 61 if s == "letter" else 28
        a.put(paper, 200, 205, 330, 377 if paper == 61 else 329)
        name = self.words["recipient"].strip()
        title = {
            "letter": "Merry Christmas" + (", " + name if name else "") + "!",
            "memory": "My favourite memory",
            "wish": "A wish for you",
        }[s]
        a.label(title, 200, 102, 20, (140, 38, 41), 1, 256)
        for j, row in enumerate(self.pages[self.page]):
            a.label(row, 200, 148 + j * 21, 14, (56, 31, 19), 2, 252)
        if len(self.pages) > 1:
            a.label(f"{self.page+1} / {len(self.pages)}", 200, 328, 11, RED)
        if self.page + 1 < len(self.pages):
            self.button("next", "Next", 242, 420, 90)
        else:
            self.button("home", "Back to room", 200, 420, 133)
        if self.page:
            self.button("prev", "Previous", 71, 420, 103)
        if s == "letter":
            self.button("pause", "Menu", 343, 420, 88)

    def draw(self):
        a = self.art
        s = self.scene
        t = self.t
        self.buttons = []
        if s in ("intro", "watch", "room", "finale", "envelope"):
            a.room(
                t if s in ("intro", "watch") else 14,
                self.clock,
                self.steam,
                self.twitch,
                self.extra > 0,
                t - 2.5 if s == "finale" else -1,
            )
            if s == "intro":
                self.button("skip", "Skip intro", 340, 24, 101)
            if s == "room":
                if self.flash >= 0 and t < 1.25 and a.motion:
                    x, y = GIFTS[self.flash]
                    p = ease(t / 1.1)
                    for j in range(5):
                        v = max(0, p - j * 0.04)
                        a.put(
                            15,
                            x + (194 - x) * v,
                            y + (67 - y) * v,
                            24 - 4 * j,
                            alpha=1 - ease((t - 1) / 0.25),
                        )
                if self.returning and t < 0.55:
                    a.shade(1 - ease(t / 0.55))
                if t >= 1.25:
                    self.flash = -1
                    self.returning = False
                self.room_ui()
            if s == "finale":
                for j, (x, y) in enumerate(GIFTS):
                    u = ease((t - 0.39 * j) / 1.42)
                    if 0 < u < 1 and a.motion:
                        end = (round(x + (194 - x) * u), round(y + (67 - y) * u))
                        pg.draw.line(a.s, GOLD, (x, y), end, 2)
                        a.put(15, *end, 28)
                a.glow(194, 67, 100, GOLD, ease(t - 1.35) * (1 - ease(t - 2.4)))
                if t >= 5.7:
                    p = ease((t - 5.7) / 2.1)
                    a.put(
                        60,
                        295 + 64 * p + 15 * sin(pi * p),
                        113 + 201 * p,
                        39 + 8 * p,
                        angle=22 * sin(pi * p),
                    )
                a.glow(
                    194,
                    137,
                    233,
                    GOLD,
                    0.35 * ease((t - 1.8) / 0.5) * (1 - ease((t - 2.3) / 0.6)),
                )
                self.button("skip", "Skip", 350, 24, 74)
            if s == "envelope":
                a.put(60, 359, 314, 47)
                a.glow(356, 306, 38, GOLD, 0.36)
                self.button("letter", "Open letter", 200, 416, 162)
                self.button("letter", "", 358, 314, 63, 45, True)
        elif s == "opening":
            self.opening()
        elif s == "music":
            a.back(self.clock)
            a.put(29, 200, 205, 242)
            for j in range(3):
                a.glow(
                    159 + j * 49,
                    153,
                    48,
                    GOLD,
                    ease((t - j * 0.63) * 6) * (1 - ease((t - 0.4 - j * 0.63) * 4)),
                )
            a.label("Three notes, one wish", 200, 366, 18, GOLD, 1)
            self.button("skip", "Skip", 347, 25, 77)
        elif s in ("letter", "memory", "wish"):
            self.message()
        elif s == "run":
            r = self.run
            a.village(r)
            if t < 0.5:
                a.shade(1 - ease(t / 0.5), c=(15, 33, 77))
            a.panel((10, 12, 100, 31))
            a.put(30, 28, 27, 18)
            a.label(f"{len(r.collected):02} / 10", 70, 27)
            self.button("pause", "Menu", 348, 27, 77)
            if r.finish is None:
                a.label(
                    "Pine Lane" if r.x < WORLD["split"] else "Star Hill", 200, 27, 14
                )
                self.button("left", "<", 39, 416, 55, 35)
                self.button("right", ">", 104, 416, 55, 35)
                self.button("jump", "Jump", 339, 416, 100, 35)
                if r.clock < 4:
                    a.label("A / D  +  Space", 198, 416, 12, INK)
                elif self.d["assist"]:
                    a.label("Auto-jump", 200, 416, 12, INK)
            else:
                a.panel((67, 54, 266, 36))
                a.label("The village lights are on!", 200, 72, 15, GOLD, 1)
        if s == "run" and self.run.finish is not None and self.run.finish > 2.65:
            a.shade(ease((self.run.finish - 2.65) / 0.55))
        if self.paused:
            self.pause_menu()
        if self.story.warning:
            a.label(self.story.warning, 200, 48, 12)
        return a.s
