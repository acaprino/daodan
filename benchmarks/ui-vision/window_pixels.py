"""One private Xvfb window in Kiri. Keep handles, transforms and raw pixels in this process.

Use the same python-xlib as window_probe. PyAutoGUI and ComputerDevice can tap but cannot
attest delivery to the application. XTEST and RECORD share the display's pixel coordinates.
One bounded frame at a time, no CPU sizing. The outer driver times out a lost reader.
"""
import base64
import hashlib
import io
import json
import sys
import threading
import time

from PIL import Image, ImageChops
from Xlib import X, display
from Xlib.ext import record, xtest
from Xlib.protocol import rq


def frame(conn, identity):
    root = conn.screen().root
    [window] = [w for w in root.query_tree().children if w.get_attributes().map_state == X.IsViewable]
    focus = conn.get_input_focus().focus
    focused = getattr(focus, "id", focus)
    pointer = root.query_pointer()
    if (window.id != identity or window.get_attributes().win_class != X.InputOutput
            or focused not in (identity, X.PointerRoot) or pointer.mask
            or (focused == X.PointerRoot and pointer.child != window)):
        raise ValueError("ambiguous window")
    g, screen = window.get_geometry(), root.get_geometry()
    if g.depth != 24 or g.border_width or (screen.width, screen.height) != (1280, 800):
        raise ValueError("unexpected display")
    left, top = max(0, g.x), max(0, g.y)
    size = min(g.x + g.width, screen.width) - left, min(g.y + g.height, screen.height) - top
    pixels = root.get_image(left, top, *size, X.ZPixmap, 0xffffffff).data
    image = Image.frombytes("RGB", size, pixels, "raw", "BGRX")
    geometry = (focused, g.x, g.y, g.width, g.height, pointer.root_x, pointer.root_y)
    return geometry, image


def stamp(geometry, image):
    return hashlib.sha256(repr(geometry).encode() + image.tobytes()).hexdigest()


def capture(geometry, image, region):
    left, top, width, height = region
    if not (0 <= left < left + width <= image.width and 0 <= top < top + height <= image.height):
        raise ValueError("outside window")
    output = io.BytesIO()
    image.crop((left, top, left + width, top + height)).save(output, "PNG")
    if output.tell() > 45000:
        raise ValueError("crop exceeds channel budget")
    return {"stamp": stamp(geometry, image), "width": width, "height": height,
            "png": base64.b64encode(output.getvalue()).decode()}


def click(conn, identity, point, expected):
    """Observe the actual pair of delivered events. Never retry a missing receipt."""
    stream = display.Display()
    ready, events = threading.Event(), []

    def observe(packet):
        if packet.category == record.StartOfData:
            ready.set()
        if packet.category == record.FromServer and not packet.client_swapped:
            data = packet.data
            while data:
                event, data = rq.EventField(None).parse_binary_value(data, stream.display, None, None)
                if not event.send_event and event.window.id == identity:
                    events.append((event.type, event.detail, event.root_x, event.root_y))

    context = conn.record_create_context(0, [identity], [{
        "core_requests": (0, 0), "core_replies": (0, 0),
        "ext_requests": (0, 0, 0, 0), "ext_replies": (0, 0, 0, 0),
        "delivered_events": (X.ButtonPress, X.ButtonRelease), "device_events": (0, 0),
        "errors": (0, 0), "client_started": False, "client_died": False,
    }])
    conn.sync()
    reader = threading.Thread(target=stream.record_enable_context, args=(context, observe), daemon=True)
    reader.start()
    try:
        if not ready.wait(1):
            return "blocked"
        # Serialize just the final check and press on this private X server. No competing
        # client can swap the focused window between these two requests.
        conn.grab_server()
        try:
            if stamp(*frame(conn, identity)) != expected or conn.screen().root.query_pointer().child.id != identity:
                return "stale"
            xtest.fake_input(conn, X.ButtonPress, 1)
        finally:
            conn.ungrab_server()
        try:
            conn.sync()
            time.sleep(.12)
        finally:
            xtest.fake_input(conn, X.ButtonRelease, 1)
            conn.sync()
    finally:
        conn.record_disable_context(context)
        conn.sync()
        reader.join(1)
        conn.record_free_context(context)
        stream.close()
    if reader.is_alive() or events != [(kind, 1, *point) for kind in (X.ButtonPress, X.ButtonRelease)]:
        return "unknown"
    return "delivered"


def press(conn, identity, region, request):
    geometry, before = frame(conn, identity)
    if stamp(geometry, before) != request["stamp"]:
        return "stale"
    left, top, width, height = region
    x, y = request["x"], request["y"]
    if not (type(x) is type(y) is int and 0 <= x < width and 0 <= y < height):
        return "denied"
    point = max(0, geometry[1]) + left + x, max(0, geometry[2]) + top + y
    origin = geometry[-2:]

    def move(to):
        xtest.fake_input(conn, X.MotionNotify, x=to[0], y=to[1])
        conn.sync()

    try:
        move(point)
        time.sleep(.25)
        hovered, active = frame(conn, identity)
        if hovered != (*geometry[:-2], *point) or conn.screen().root.query_pointer().child.id != identity:
            return "stale"
        # Hover may highlight a control, but must not have changed the surrounding view.
        area = left, top, left + width, top + height
        change = ImageChops.difference(before, active)
        change.paste(0, area)
        if change.getbbox():
            return "stale"
        delivery = click(conn, identity, point, stamp(hovered, active))
        if delivery != "delivered":
            return delivery
    finally:
        move(origin)
    time.sleep(.45)
    final, after = frame(conn, identity)
    time.sleep(.2)
    if final != geometry or stamp(final, after) != stamp(*frame(conn, identity)):
        return "unknown"
    effect = ImageChops.difference(before, after)
    effect.paste(0, area)
    return "executed" if effect.getbbox() else "unknown"


def identify(geometry, image, policies):
    """Local only. One matching crop identifies a view, independent of list order."""
    found = None
    for slot, policy in enumerate(policies):
        if policy is None:  # Consumed in this visit, even if a menu heading stays visible.
            continue
        crop = capture(geometry, image, policy["region"])
        if hashlib.sha256(base64.b64decode(crop["png"])).hexdigest() == policy["sha256"]:
            if found is not None:
                return None
            found = {"slot": slot, "stamp": crop["stamp"]}
    return found


def main(identity, policies, request):
    conn = display.Display()
    try:
        if request is None:
            return identify(*frame(conn, identity), policies)
        region = policies[request["slot"]]["region"]
        if "x" not in request:
            current = frame(conn, identity)
            if request != identify(*current, policies):
                raise ValueError("stale capture")
            return capture(*current, region)
        return {"status": press(conn, identity, region, request)}
    finally:
        conn.close()


if __name__ == "__main__":
    print(json.dumps(main(int(sys.argv[1], 16), json.loads(sys.argv[2]), json.loads(sys.argv[3]))))
