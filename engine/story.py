"""Persistent story state and fixed-step Snowflake Run physics."""

from pathlib import Path
import json, os, time

ROOT = Path(__file__).resolve().parent
WORLD = json.loads((ROOT / "data/village.json").read_text())


def initial():
    return dict(
        gifts=[], flakes=[], x=54, final=False, mute=False, assist=False, reduced=False
    )


class Story:
    def __init__(self, folder=None):
        self.path = (
            Path(
                folder
                or Path(os.environ.get("LOCALAPPDATA") or Path.home())
                / "PixelChristmas"
            )
            / "progress.json"
        )
        self.data = initial()
        self.warning = ""
        if self.path.exists():
            try:
                d = json.loads(self.path.read_text(encoding="utf8"))
                if not isinstance(d, dict) or any(
                    type(d.get(k)) != type(v) for k, v in self.data.items()
                ):
                    raise ValueError
                for k, n in [("gifts", 3), ("flakes", 10)]:
                    if not all(type(x) == int and 0 <= x < n for x in d[k]) or len(
                        set(d[k])
                    ) != len(d[k]):
                        raise ValueError
                if not 0 <= d["x"] <= WORLD["length"] or (
                    d["final"] and len(d["gifts"]) < 3
                ):
                    raise ValueError
                self.data = d
            except (OSError, ValueError, TypeError):
                self.warning = "Save damaged. A fresh story has started."
                try:
                    self.path.rename(
                        self.path.with_suffix(".backup-" + str(time.time_ns()))
                    )
                except OSError:
                    self.warning = "Could not back up save. Saving disabled."

    def save(self):
        if "disabled" in self.warning:
            return
        try:
            self.path.parent.mkdir(exist_ok=True, parents=True)
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(self.data), encoding="utf8")
            tmp.replace(self.path)
        except OSError:
            self.warning = "Could not save progress."

    def award(self, n):
        if n in self.data["gifts"]:
            return False
        self.data["gifts"].append(n)
        self.save()
        return True

    def reset(self):
        self.data.update(
            {
                k: v
                for k, v in initial().items()
                if k not in ("mute", "assist", "reduced")
            }
        )
        self.save()


class Run:
    speed = 156

    def __init__(self, story, replay=False):
        self.story = story
        self.replay = replay
        self.x = 54 if replay else story.data["x"]
        self.collected = [] if replay else story.data["flakes"]
        self.y = self.vy = self.clock = self.stride = self.buffer = self.landed = (
            self.acc
        ) = 0.0
        self.face = 1
        self.moving = False
        self.crouch = 0
        self.spark = None
        self.finish = 0.0 if len(self.collected) == 10 else None

    def save(self):
        if not self.replay:
            self.story.data["x"] = round(self.x)
            self.story.save()

    def jump(self):
        self.buffer = 0.14

    def update(self, dt, axis):
        before = len(self.collected)
        self.acc += dt
        step = 1 / 120
        while self.acc + 1e-10 >= step:
            self.acc -= step
            self.step(step, axis)
        return len(self.collected) > before

    def step(self, dt, axis):
        self.clock += dt
        if self.finish is not None:
            self.finish += dt
            self.moving = False
            return
        self.buffer = max(0, self.buffer - dt)
        self.landed = max(0, self.landed - dt)
        if axis:
            self.face = axis
        ahead = [(b - self.x) * axis for b in WORLD["banks"]]
        auto = self.story.data["assist"] and axis and any(0 < d <= 66 for d in ahead)
        if self.y == 0 and not self.crouch and (self.buffer or auto):
            self.crouch = 0.05
            self.buffer = 0
        if self.crouch:
            self.crouch = max(0, self.crouch - dt)
            if self.crouch < 1e-8:
                self.crouch = 0
                self.vy = 452
        self.vy -= 1090 * dt
        self.y += self.vy * dt
        if self.y <= 0:
            if self.vy < -80:
                self.landed = 0.13
            self.y = self.vy = 0
        nx = min(WORLD["length"] - 24, max(24, self.x + axis * self.speed * dt))
        for b in WORLD["banks"]:
            if abs(nx - b) < 31 and abs(self.x - b) >= 31 and self.y < 20:
                nx = self.x
        self.moving = nx != self.x
        if self.moving:
            self.stride += dt
        self.x = nx
        for i, (x, y) in enumerate(WORLD["flakes"]):
            if (
                i not in self.collected
                and abs(self.x - x) < 30
                and self.y - 9 < y < self.y + 82
            ):
                self.collected.append(i)
                self.spark = (x, y, self.clock)
                if len(self.collected) == 10:
                    self.finish = 0
                self.save()

    def pose(self):
        if self.crouch:
            return 40
        if self.y > 0:
            return (
                41
                if self.vy > 310
                else (
                    42
                    if self.vy > 85
                    else 43 if self.vy > -90 else 44 if self.vy > -370 else 45
                )
            )
        if self.landed:
            return 46 if self.landed > 0.07 else 47
        return 32 + int(self.stride * 10) % 8 if self.moving else 31
