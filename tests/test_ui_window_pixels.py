"""Run with DAODAN_TEST_XVFB=1 xvfb-run -a -s '-screen 0 1280x800x24' /usr/bin/python3 ..."""
import base64
import hashlib
import os
from pathlib import Path
import sys
import threading
import time
import unittest
from unittest.mock import patch


@unittest.skipUnless(os.environ.get("DAODAN_TEST_XVFB") == "1", "needs a private Xvfb display")
class WindowPixels(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks/ui-vision"))
        self.addCleanup(sys.path.pop, 0)
        import window_pixels as pilot
        from Xlib import X, display

        self.pilot = pilot
        self.client = display.Display()
        self.addCleanup(self.client.close)
        root = self.client.screen().root
        self.window = root.create_window(240, 150, 500, 300, 0, 24, background_pixel=0xffffff,
                                         event_mask=X.ButtonPressMask | X.ButtonReleaseMask)
        self.window.map()
        self.window.set_input_focus(X.RevertToPointerRoot, X.CurrentTime)
        self.client.sync()
        area = [20, 10, 160, 50]
        initial = pilot.capture(*pilot.frame(self.client, self.window.id), area)
        digest = hashlib.sha256(base64.b64decode(initial["png"])).hexdigest()
        self.region = [{"region": area, "sha256": digest}]
        selected = pilot.main(self.window.id, self.region, None)
        self.picture = pilot.main(self.window.id, self.region, selected)
        self.request = {"x": 80, "y": 25, **selected}

    def test_require_exactly_one_match_and_a_fresh_capture(self):
        wrong = dict(self.region[0], sha256="not reviewed")
        for choices in ([], [wrong], self.region * 2):
            self.assertIsNone(self.pilot.main(self.window.id, choices, None))
        choices = [wrong, *self.region]
        selected = self.pilot.main(self.window.id, choices, None)
        self.assertEqual(selected["slot"], 1)
        self.assertEqual(self.pilot.main(self.window.id, [None, *self.region], None), selected)
        self.assertIsNone(self.pilot.main(self.window.id, [None], None))
        self.window.fill_rectangle(self.window.create_gc(foreground=0), 0, 100, 300, 30)
        self.client.sync()
        with self.assertRaises(ValueError):
            self.pilot.main(self.window.id, choices, selected)

    def test_unapproved_or_ambiguous_candidates_never_return_pixels_or_a_target(self):
        geometry, image = self.pilot.frame(self.client, self.window.id)
        first, second = (20, 10, 180, 60), (200, 150, 360, 200)
        grant = {"sha256": self.region[0]["sha256"]}
        for boxes, policies in (([first], []), ([first], [{"sha256": "wrong"}]), ([first, second], [grant])):
            with patch.object(self.pilot, "discover", return_value=(geometry, image, boxes)):
                self.assertEqual(self.pilot.locate(self.client, self.window.id, policies),
                                 {"candidates": len(boxes), "selected": None})

    def test_find_the_same_painted_target_after_relocation_without_a_position_hint(self):
        from Xlib import X

        self.window.change_attributes(event_mask=X.PointerMotionMask | X.ButtonPressMask | X.ButtonReleaseMask)
        black = self.window.create_gc(foreground=0)
        grey = self.window.create_gc(foreground=0x808080)
        grants, clicks = [], []
        places = ([15, 10, 90, 35], [235, 126, 90, 35])
        for left, top, width, height in places:
            area = [left, top, width, height]
            self.window.clear_area()
            self.window.fill_rectangle(black, *area)
            self.client.sync()
            if not grants:
                png = self.pilot.capture(*self.pilot.frame(self.client, self.window.id), area)["png"]
                grants.append({"sha256": hashlib.sha256(base64.b64decode(png)).hexdigest()})
            stopped = threading.Event()

            def paint():
                active = False
                while not stopped.is_set():
                    if not self.client.pending_events():
                        stopped.wait(.002)
                        continue
                    event = self.client.next_event()
                    if event.type == X.MotionNotify:
                        inside = left <= event.event_x < left + width and top <= event.event_y < top + height
                        if active != inside:
                            active = inside
                            self.window.fill_rectangle(grey if active else black, *area)
                            self.client.sync()
                    elif event.type == X.ButtonRelease:
                        clicks.append((event.event_x, event.event_y))
                        self.window.fill_rectangle(black, 0, 280, 25, 10)
                        self.client.sync()

            responder = threading.Thread(target=paint)
            responder.start()
            try:
                match = self.pilot.main(self.window.id, grants, None, automatic=True)
                self.assertEqual(match["candidates"], 1)
                target = match["selected"]
                self.assertEqual(target["region"], area)
                self.assertEqual(clicks, [])
                if area == places[-1]:
                    fresh = self.pilot.main(self.window.id, grants, target, automatic=True)
                    self.assertEqual(fresh["png"], png)
                    command = dict(target, x=28, y=15)
                    reply = self.pilot.main(self.window.id, grants, command, automatic=True)
                    self.assertEqual(reply["status"], "executed")
                    self.assertEqual(clicks, [(left + 28, top + 15)])
                    self.assertEqual(tuple(reply["effect"]["bounds"]), (0, 280, 25, 290))
                    probe = {"effect": reply["effect"]}
                    self.assertEqual(self.pilot.main(self.window.id, grants, probe, automatic=True),
                                     {"candidates": 0, "selected": None})
                    with self.assertRaises(ValueError):
                        self.pilot.main(self.window.id, grants, {"effect": dict(reply["effect"], stamp="old")},
                                        automatic=True)
                    with self.assertRaises(ValueError):  # no crop of another picture
                        self.pilot.main(self.window.id, grants, target, automatic=True)
                    self.assertEqual(self.pilot.main(self.window.id, grants, command, automatic=True),
                                     {"status": "stale"})
                    self.assertEqual(len(clicks), 1)
            finally:
                stopped.set()
                responder.join()

    def test_delivery_and_effect_are_both_required(self):
        from Xlib import X
        self.assertTrue(base64.b64decode(self.picture["png"]).startswith(b"\x89PNG"))
        self.assertEqual(self.pilot.main(self.window.id, self.region, self.request)["status"], "unknown")
        events = []
        while self.client.pending_events():
            events.append(self.client.next_event().type)
        self.assertEqual(events, [X.ButtonPress, X.ButtonRelease])
        seen = []

        def respond():
            until = time.monotonic() + 4
            while time.monotonic() < until:
                if not self.client.pending_events():
                    time.sleep(.01)
                    continue
                event = self.client.next_event()
                if event.type == X.ButtonRelease:
                    seen.append((event.event_x, event.event_y))
                    self.window.fill_rectangle(self.window.create_gc(foreground=0), 0, 200, 300, 30)
                    self.client.sync()
                    return

        responder = threading.Thread(target=respond)
        responder.start()
        try:
            self.assertEqual(self.pilot.main(self.window.id, self.region, self.request)["status"], "executed")
        finally:
            responder.join()
        self.assertEqual(seen, [(100, 35)])
        self.assertEqual(self.pilot.main(self.window.id, self.region, self.request)["status"], "stale")
        self.assertFalse(self.client.pending_events())

    def test_refuse_wrong_window_invalid_coordinates_repaint_and_overlay(self):
        from Xlib import X

        with self.assertRaises(ValueError):
            self.pilot.main(self.window.id + 1, self.region, self.request)
        for x in (-1, 160, True, 2.5):
            self.assertEqual(self.pilot.main(self.window.id, self.region, dict(self.request, x=x))["status"], "denied")
        self.client.screen().root.set_input_focus(X.RevertToPointerRoot, X.CurrentTime)
        self.client.sync()
        with self.assertRaises(ValueError):
            self.pilot.main(self.window.id, self.region, self.request)
        self.window.set_input_focus(X.RevertToPointerRoot, X.CurrentTime)
        self.window.configure(x=260)
        self.client.sync()
        self.assertEqual(self.pilot.main(self.window.id, self.region, self.request)["status"], "stale")
        self.window.configure(x=240)
        self.window.fill_rectangle(self.window.create_gc(foreground=0), 0, 100, 300, 30)
        self.client.sync()
        self.assertEqual(self.pilot.main(self.window.id, self.region, self.request)["status"], "stale")
        self.client.screen().root.create_window(0, 0, 50, 50, 0, 24).map()
        self.client.sync()
        with self.assertRaises(ValueError):
            self.pilot.main(self.window.id, self.region, self.request)
        self.assertFalse(self.client.pending_events())


if __name__ == "__main__":
    unittest.main()
