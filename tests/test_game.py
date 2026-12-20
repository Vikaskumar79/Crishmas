import sys, os, unittest, tempfile, itertools, json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.update(SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
from main import pg, Game, viewport
from story import Story, Run, WORLD
from game import paginate
from art import count, LIGHTS

pg.init()
pg.display.set_mode((400, 450))
if pg.mixer.get_init():
    pg.mixer.set_reserved(2)


class TestGame(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def game(self):
        g = Game(self.tmp.name)
        g.act("skip")
        return g

    def test_orders(self):
        g = self.game()
        for order in itertools.permutations(range(3)):
            g.story.reset()
            g.home()
            for n in order:
                self.assertEqual(g.scene, "room")
                g.draw()
                g.pointer([(162, 284), (205, 292), (239, 278)][n], True)
                g.update(2)
                if n == 0:
                    g.draw()
                    g.key(pg.K_RETURN)
                    g.update(0.6)
                    g.act("home")
                if n == 1:
                    g.update(3)
                    g.act("home")
                if n == 2:
                    g.d["assist"] = True
                    for i in range(1100):
                        g.update(1 / 60, 1)
                        if g.scene != "run":
                            break
                self.assertIn(n, g.d["gifts"])
                self.assertFalse(g.story.award(n))
            self.assertEqual(g.scene, "finale")
            g.update(8)
            self.assertEqual(g.scene, "envelope")
            g.draw()
            g.key(pg.K_RETURN)
            g.draw()
            self.assertEqual(g.scene, "letter")
            g.act("home")
            self.assertEqual(g.scene, "room")
            self.assertTrue(Story(self.tmp.name).data["final"])

    def test_jump(self):
        story = Story(self.tmp.name)
        for fps in (30, 60):
            r = Run(story, True)
            for _ in range(fps * 14):
                if any(60 < b - r.x < 68 for b in WORLD["banks"]):
                    r.jump()
                r.update(1 / fps, 1)
            self.assertEqual(len(r.collected), 10)

    def test_save_watch(self):
        g = self.game()
        g.start_run()
        for _ in range(120):
            g.update(1 / 60, 1)
        g.pause()
        x = g.run.x
        g.update(2, 1)
        self.assertEqual(g.run.x, x)
        g.act("home")
        self.assertEqual(Story(self.tmp.name).data["flakes"], [0])
        before = json.dumps(g.d)
        g.act("watch")
        g.update(30.1)
        g.draw()
        g.key(pg.K_ESCAPE)
        self.assertEqual(g.scene, "room")
        self.assertEqual(before, json.dumps(g.d))
        g.start_run()
        g.pause()
        g.act("bypass")
        self.assertEqual(g.d["gifts"], [2])
        self.assertEqual(g.d["flakes"], [0])

    def test_key_controls(self):
        g = self.game()
        g.draw()
        g.key(pg.K_TAB)
        g.key(pg.K_RETURN)
        self.assertEqual(g.gift, 0)
        g.key(pg.K_SPACE)
        g.draw()
        g.key(pg.K_RETURN)
        g.update(0.7)
        g.key(pg.K_ESCAPE)
        self.assertEqual(g.d["gifts"], [0])
        g.pause()
        g.act("reset")
        g.key(pg.K_ESCAPE)
        self.assertEqual(g.d["gifts"], [0])
        g.act("reset")
        g.draw()
        g.key(pg.K_RETURN)
        self.assertEqual(g.d["gifts"], [0])
        g.act("yes")
        self.assertEqual(g.d["gifts"], [])

    def test_recovery(self):
        s = Story(self.tmp.name)
        s.path.write_text("{")
        self.assertTrue(Story(self.tmp.name).warning)
        self.assertTrue(list(s.path.parent.glob("*.backup-*")))

    def test_layout(self):
        for w, h in [(1366, 768), (1920, 1080), (640, 720)]:
            self.assertTrue(pg.Rect(0, 0, w, h).contains(viewport(w, h)))
        self.assertTrue(len(paginate("winter " * 500)) > 10)
        self.assertEqual(len(set(map(tuple, LIGHTS))), 88)
        self.assertEqual([count(t) for t in (0, 10.5, 12, 30)], [0, 88, 88, 0])

    def test_intro(self):
        g = self.game()
        g.goto("intro")
        g.update(12)
        self.assertEqual(g.scene, "room")
        g.open(1)
        g.act("skip")
        g.act("mute")
        g.act("skip")
        g.draw()
        self.assertEqual(g.d["gifts"], [1])


class ExtraChecks(unittest.TestCase):
    def test_muted_missing_photo(self):
        from art import Art

        a = Art("no-such-photo.png")
        self.assertNotIn("photo", a.a)

    def test_30_second_loop(self):
        with tempfile.TemporaryDirectory() as d:
            g = Game(d)
            g.act("skip")
            g.act("watch")
            for i in range(901):
                g.update(1 / 30)
                if i % 10 == 0:
                    g.draw()
            self.assertAlmostEqual(g.t, 1 / 30, places=4)
            g.act("leavewatch")
            self.assertEqual(g.scene, "room")

    def test_all_gift_sprites(self):
        with tempfile.TemporaryDirectory() as d:
            g = Game(d)
            for i in range(3):
                g.open(i)
                for j in range(60):
                    g.update(1 / 30)
                    g.draw()
                g.home()

    def test_replay(self):
        with tempfile.TemporaryDirectory() as d:
            g = Game(d)
            g.d.update(final=True, gifts=[0, 1, 2], flakes=[0, 1], assist=True)
            g.home()
            g.act("replay")
            for j in range(530):
                g.update(1 / 30, 1)
                if j % 10 == 0:
                    g.draw()
            self.assertEqual(g.scene, "room")
            self.assertEqual(g.d["flakes"], [0, 1])

    def test_all_states(self):
        with tempfile.TemporaryDirectory() as d:
            g = Game(d)
            g.goto("finale")
            for i in range(241):
                g.update(1 / 30)
                g.draw()
            self.assertEqual(g.scene, "envelope")
            g.act("letter")
            g.draw()
            g.act("pause")
            g.draw()


if __name__ == "__main__":
    unittest.main()
