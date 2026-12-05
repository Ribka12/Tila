"""Perceptual hash (dHash) shared by the Python bot and the JavaScript Mini App.

Algorithm (must stay identical to webapp/index.html):
 1. flatten onto white, resize to 72x64 (box filter)
 2. integer gray = 299*R + 587*G + 114*B
 3. sum gray over 8x8 blocks  -> 8 rows x 9 columns grid
 4. bit = 1 if grid[r][c+1] > grid[r][c]  -> 64 bits, row-major, MSB first
Integer math only, so Python and JS agree exactly on the same 72x64 pixels.
"""
import io
import numpy as np
from PIL import Image

W, H = 72, 64
MATCH_DISTANCE = 10     # <= this: same photo (resize, JPEG, blur, light edits)
REVIEW_DISTANCE = 14    # 11..14: "possible match", alert only, no auto-delete


def _flatten(img: Image.Image) -> Image.Image:
    img = img.convert("RGBA")
    bg = Image.new("RGBA", img.size, (255, 255, 255, 255))
    return Image.alpha_composite(bg, img).convert("RGB")


def hash_from_pixels(rgb: np.ndarray) -> str:
    """rgb: uint8 array shape (64, 72, 3). Returns 16 hex chars."""
    a = rgb.astype(np.int64)
    g = 299 * a[..., 0] + 587 * a[..., 1] + 114 * a[..., 2]
    sums = g.reshape(8, 8, 9, 8).sum(axis=(1, 3))      # (8 rows, 9 cols)
    bits = (sums[:, 1:] > sums[:, :-1]).astype(np.uint8).flatten()
    value = 0
    for b in bits:
        value = (value << 1) | int(b)
    return f"{value:016x}"


def dhash_image(img: Image.Image) -> str:
    small = _flatten(img).resize((W, H), Image.BOX)
    return hash_from_pixels(np.asarray(small, dtype=np.uint8))


def dhash_bytes(data: bytes) -> str:
    with Image.open(io.BytesIO(data)) as im:
        im.load()
        return dhash_image(im)


def dhash_variants(img: Image.Image) -> list:
    """[hash of the image, hash of its mirror image]. Leakers often mirror a photo to dodge matching, so we compare both
    against what the survivor registered (registration itself stays a single hash, identical on phone and server)."""
    from PIL import ImageOps
    flat = _flatten(img)
    return [dhash_image(flat), dhash_image(ImageOps.mirror(flat))]


def dhash_variants_bytes(data: bytes) -> list:
    with Image.open(io.BytesIO(data)) as im:
        im.load()
        return dhash_variants(im)


def best_distance(variants, registered: str) -> int:
    return min(distance(v, registered) for v in variants)


def distance(h1: str, h2: str) -> int:
    return bin(int(h1, 16) ^ int(h2, 16)).count("1")


def valid_hash(h: str) -> bool:
    return isinstance(h, str) and len(h) == 16 and all(c in "0123456789abcdef" for c in h.lower())
