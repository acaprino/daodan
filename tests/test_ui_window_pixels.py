"""Run with DAODAN_TEST_XVFB=1 xvfb-run -a -s '-screen 0 1280x800x24' /usr/bin/python3 ..."""
import base64
import hashlib
import os
from pathlib import Path
import sys
import threading
import time
import unittest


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
