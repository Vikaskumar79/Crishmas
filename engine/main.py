import asyncio, json, tempfile
from pathlib import Path
import pygame as pg
from game import Game

async def main():
    pg.mixer.pre_init(44100, -16, 2, 512)
    pg.init()
    if pg.mixer.get_init():
        pg.mixer.set_num_channels(16)
        pg.mixer.set_reserved(2)
    screen = pg.display.set_mode((400, 450))
    pg.display.set_caption("Pixel Christmas | The Last Wish")
    import platform
    win = platform.window
    folder = tempfile.TemporaryDirectory()
    saved = str(win.christmasReadProgress())
    if saved:
        (Path(folder.name) / "progress.json").write_text(saved, encoding="utf8")
    game = Game(folder.name)
    game.words.update(json.loads(str(win.christmasWishJSON)))
    game.goto("intro")
    clock = pg.time.Clock()
    completed = False
    last_saved = ""
    fingers = {}
    win.christmasReady()
    while not game.quit:
        dt = min(0.1, clock.tick(0) / 1000)
        for e in pg.event.get():
            if e.type == pg.QUIT:
                game.quit = True
            elif e.type == pg.KEYDOWN:
                game.key(e.key, bool(e.mod & pg.KMOD_SHIFT))
            elif e.type == pg.FINGERDOWN:
                pos = (e.x * 400, e.y * 450)
                key = next((k for k, rect in reversed(game.buttons) if rect.collidepoint(pos)), None)
                game.pointer(pos, True)
                if key in ("left", "right"):
                    fingers[e.finger_id] = -1 if key == "left" else 1
            elif e.type == pg.FINGERUP:
                fingers.pop(e.finger_id, None)
                game.hold = 0
            elif (e.type == pg.MOUSEMOTION or (e.type == pg.MOUSEBUTTONDOWN and e.button == 1)) and not getattr(e, "touch", False):
                game.pointer(e.pos, e.type == pg.MOUSEBUTTONDOWN)
            elif e.type in (pg.MOUSEBUTTONUP, pg.WINDOWFOCUSLOST):
                game.hold = 0
                if e.type == pg.WINDOWFOCUSLOST:
                    fingers.clear()
                if e.type == pg.WINDOWFOCUSLOST and game.scene == "run" and not game.paused:
                    game.pause()
        keys = pg.key.get_pressed()
        axis = int(keys[pg.K_d] or keys[pg.K_RIGHT]) - int(keys[pg.K_a] or keys[pg.K_LEFT])
        game.update(dt, axis or (next(reversed(fingers.values())) if fingers and game.scene == "run" and not game.paused else 0))
        screen.blit(game.draw(), (0, 0))
        pg.display.flip()
        if game.scene == "letter" and game.page + 1 == len(game.pages) and not completed:
            completed = True
            win.christmasComplete()
        if not game.d["final"] and completed:
            completed = False
            win.christmasReset()
        payload = json.dumps(game.d)
        if payload != last_saved:
            win.christmasWriteProgress(payload)
            last_saved = payload
        await asyncio.sleep(0)
    win.christmasComplete()
    pg.quit()
    folder.cleanup()

asyncio.run(main())
