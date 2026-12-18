"""Exercise unmodified FlowState in Kiri only. See upstream-reuse.md for staging."""
import io
import json
from pathlib import Path


def main():
    if Path.cwd() != Path("/work"):
        raise SystemExit("Run this fixture inside the benchmark Kiri container")
    from PIL import Image
    from engine.identity import IdentityIndex, StateKey, hamming_distance, screenshot_dhash, text_simhash

    def crop(data):
        buf = io.BytesIO()
        Image.frombytes("L", (18, 16), bytes(data)).save(buf, format="PNG")
        return screenshot_dhash(buf.getvalue())

    ramp = crop([x * 14 for x in range(18)] * 16)
    noisy = crop([x * 14 + (40 if y in (6, 7) and x in (8, 9) else 0) for y in range(16) for x in range(18)])
    stripes = crop([x * 14 if x % 2 == 0 else 255 - x * 14 for x in range(18)] * 16)

    # Insert both explicitly to exercise lookup order independently of enrollment.
    def key(shape, pixels):
        return StateKey("/view", False, shape, "", 123, pixels)

    index = IdentityIndex()
    index.add(key("first", noisy), "first")
    index.add(key("second", ramp), "second")
    print(json.dumps({
        "noise_bits": hamming_distance(ramp, noisy),
        "stripe_bits": hamming_distance(ramp, stripes),
        "same_counter": text_simhash("Page 1") == text_simhash("Page 200"),
        "same_unicode": text_simhash("保存") == text_simhash("削除"),
        "exact_after_fuzzy": index.find(key("second", ramp)),
        "inverted_canvas": index.find(key("second", ramp ^ ((1 << 64) - 1))),
    }))


if __name__ == "__main__":
    main()
