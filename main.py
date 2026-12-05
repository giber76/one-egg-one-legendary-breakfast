"""One Egg, One Legendary Breakfast — make.fun entrypoint.

The entry is a single photograph of a legendary breakfast built from one
egg and plain kitchen ingredients: one perfect sunny-side-up egg with a
glossy runny yolk, nested in a crispy hash-brown nest with blistered cherry
tomatoes, garlicky mushrooms, wilted spinach, buttered sourdough soldiers
and a smear of herbed butter — one egg, stretched generously.

The photograph (plate.jpg, 1024x1024) was composed and rendered in the
build session. This program is a copy-only entrypoint: it verifies the
bundled plate and writes it, byte for byte, to /output/entry.png, the
single image the judge compares. No network, no randomness, no re-render.
"""

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLATE = HERE / "plate.jpg"
OUTPUT_DIR = Path(os.environ.get("OUTPUT_DIR", "/output"))
OUTPUT = OUTPUT_DIR / "entry.png"

# The gate: a whole PNG or JPEG, at most 1 MiB, 1024 by 1024 pixels.
MAX_BYTES = 1_048_576
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024


def jpeg_dimensions(data: bytes) -> tuple[int, int]:
    """Read width and height from the JPEG Start-Of-Frame segment."""
    i = 2
    while i < len(data) - 9:
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):  # SOF0/1/2: baseline/extended/progressive
            height = int.from_bytes(data[i + 5:i + 7], "big")
            width = int.from_bytes(data[i + 7:i + 9], "big")
            return width, height
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        length = int.from_bytes(data[i + 2:i + 4], "big")
        i += 2 + length
    raise ValueError("no SOF segment found in plate.jpg")


def main() -> int:
    data = PLATE.read_bytes()

    # JPEG magic: FF D8 FF, ending FF D9.
    if not (data[:3] == b"\xff\xd8\xff" and data[-2:] == b"\xff\xd9"):
        print("plate.jpg is not a whole JPEG", file=sys.stderr)
        return 1
    if len(data) > MAX_BYTES:
        print(f"plate.jpg is {len(data)} bytes, over the 1 MiB gate",
              file=sys.stderr)
        return 1
    width, height = jpeg_dimensions(data)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        print(f"plate.jpg is {width}x{height}, gate wants "
              f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT}", file=sys.stderr)
        return 1

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_bytes(data)
    print(f"wrote {OUTPUT} ({len(data)} bytes, "
          f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
