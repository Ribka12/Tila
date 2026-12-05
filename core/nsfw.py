"""Optional explicit-image detector, used to tell a "bad" photo of a woman (auto-removed) from a normal one (she decides).

Uses NudeNet (pip install nudenet; ONNX model is bundled in the package; AGPL-3.0 licence - check it suits your project).
ON BY DEFAULT when nudenet is installed (NSFW_DETECT=auto); NSFW_DETECT=0 turns it off. Without the package, detector() returns None and every face-match counts as a NORMAL photo (she is asked).
It is a classifier: it makes mistakes in both directions, so it only ever decides "remove automatically", never anything punitive.
NOT verified in the build sandbox (no internet to install the package): run it on a few harmless test images first.
"""
import logging
import os

import numpy as np

log = logging.getLogger("tila.nsfw")
EXPLICIT = {"FEMALE_BREAST_EXPOSED", "FEMALE_GENITALIA_EXPOSED", "MALE_GENITALIA_EXPOSED", "BUTTOCKS_EXPOSED", "ANUS_EXPOSED"}
MIN_SCORE = float(os.getenv("NSFW_MIN_SCORE", "0.5"))
_det = None
_tried = False


def set_detector(fn):          # tests
    global _det, _tried
    _det, _tried = fn, True


def detector():
    """-> callable(bytes) -> bool, or None when disabled / unavailable."""
    global _det, _tried
    if _det is None and not _tried:
        _tried = True
        if os.getenv("NSFW_DETECT", "auto").lower() in ("0", "off", "false", "no"):
            log.info("explicit-image detector turned off (NSFW_DETECT=0)")
            return None
        try:
            from nudenet import NudeDetector
            import cv2
            nd = NudeDetector()

            def run(data: bytes) -> bool:
                img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
                if img is None:
                    return False
                found = nd.detect(img)
                return any(f.get("class") in EXPLICIT and f.get("score", 0) >= MIN_SCORE for f in found)
            _det = run
            log.info("explicit-image detector ready")
        except Exception as e:
            log.warning("NSFW detector unavailable (%s): pip install nudenet. Until then EXPLICIT photos of her are NOT auto-removed; she is asked about every face match instead.", e)
    return _det
