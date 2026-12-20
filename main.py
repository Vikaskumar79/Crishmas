"""Run with Python 3.10+ and pygame-ce or double-click PixelChristmas.exe."""

import os, sys

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
if "--smoke" in sys.argv:
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    os.environ["SDL_AUDIODRIVER"] = "dummy"
import pygame as pg
import tempfile
from game import Game


def viewport(w, h):
    factor = min(w / 400, h / 450)
    if factor >= 2:
        factor = int(factor)
    r = pg.Rect(0, 0, max(1, int(400 * factor)), max(1, int(450 * factor)))
    r.center = (w // 2, h // 2)
    return r


def main():
    pg.mixer.pre_init(44100, -16, 2, 512)
    pg.init()
    if pg.mixer.get_init():
        pg.mixer.set_num_channels(16)
        pg.mixer.set_reserved(2)
    dw, dh = pg.display.get_desktop_sizes()[0]
    window = (
        (800, 900)
        if dh >= 980 and dw >= 850
        else (560, 630) if dh >= 700 else (400, 450)
    )
    full = False
    screen = pg.display.set_mode(window, pg.RESIZABLE)
    pg.display.set_caption("Pixel Christmas  |  The Last Wish")
    smoke = "--smoke" in sys.argv
    td = tempfile.TemporaryDirectory() if smoke else None
    game = Game(td.name if td else None)
    pg.display.set_icon(pg.transform.smoothscale(game.art.a["14"], (32, 32)))
    clock = pg.time.Clock()
    frames = 0
    while not game.quit:
        dt = (
            1 / 60
            if smoke
            else min(0.1, clock.tick(30 if "--30fps" in sys.argv else 60) / 1000)
        )
        r = viewport(*screen.get_size())
        for e in pg.event.get():
            if e.type == pg.QUIT:
                game.quit = True
            if e.type == pg.KEYDOWN:
                game.key(e.key, bool(e.mod & pg.KMOD_SHIFT))
            if e.type == pg.MOUSEMOTION or (
                e.type == pg.MOUSEBUTTONDOWN and e.button == 1
            ):
                game.pointer(
                    ((e.pos[0] - r.x) * 400 / r.w, (e.pos[1] - r.y) * 450 / r.h),
                    e.type == pg.MOUSEBUTTONDOWN,
                )
            if e.type == pg.MOUSEBUTTONUP or e.type == pg.WINDOWFOCUSLOST:
                game.hold = 0
            if e.type == pg.WINDOWFOCUSLOST and game.scene == "run" and not game.paused:
                game.pause()
        if game.fullscreen != full:
            full = game.fullscreen
            if full:
                window = screen.get_size()
            screen = pg.display.set_mode(
                (dw, dh) if full else window, pg.FULLSCREEN if full else pg.RESIZABLE
            )
            r = viewport(*screen.get_size())
        keys = pg.key.get_pressed()
        axis = int(keys[pg.K_d] or keys[pg.K_RIGHT]) - int(
            keys[pg.K_a] or keys[pg.K_LEFT]
        )
        game.update(dt, axis)
        screen.fill((6, 10, 22))
        surface = game.draw()
        screen.blit(pg.transform.scale(surface, r.size), r)
        pg.display.flip()
        frames += 1
        if smoke and frames == 30:
            break
    if game.run:
        game.run.save()
    game.story.save()
    pg.quit()
    if td:
        td.cleanup()


if __name__ == "__main__":
    main()
