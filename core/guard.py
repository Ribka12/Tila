"""Decision logic for the Guardian Bot (no Telegram dependency, so it is unit-testable)."""
from dataclasses import dataclass
from . import hashing, detector


@dataclass
class ImageVerdict:
    action: str            # "delete" | "alert" | "ignore"
    chat_id: int = 0       # survivor to alert
    distance: int = 99


def check_image(db, image_bytes: bytes) -> ImageVerdict:
    try:
        hv = hashing.dhash_variants_bytes(image_bytes)      # original + mirrored, computed in memory, image is never stored
    except Exception:
        return ImageVerdict("ignore")
    best = ImageVerdict("ignore")
    for chat_id, reg in db.all_hashes():
        d = hashing.best_distance(hv, reg)
        if d < best.distance:
            best = ImageVerdict("ignore", chat_id, d)
    if best.distance <= hashing.MATCH_DISTANCE:
        best.action = "delete"
    elif best.distance <= hashing.REVIEW_DISTANCE:
        best.action = "alert"          # possible match: humans decide, nothing auto-deleted
    return best


def check_group_text(text: str):
    """Returns (should_delete, detector Result)."""
    r = detector.analyze(text)
    return (r.level == "high" and r.kind in ("extortion", "abuse", "threat")), r
