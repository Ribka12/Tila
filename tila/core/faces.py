"""Consent-based face protection: recognise the survivor in group photos and blur / black-out her face.

Engine: OpenCV YuNet (face detector) + SFace (128-number face template). Needs two model files, see download_models.py.
Privacy design:
 - she registers HERSELF inside the Mini App ("Protect a photo" + "Also protect my face"): the face template is computed ON HER PHONE,
   so no photo or selfie is ever uploaded; only 128 numbers reach the bot (biometric data; /forget erases them)
 - group images are processed in memory and discarded
Looks: a woman can enrol up to MAX_FACES_PER_USER templates (with / without makeup, glasses, headscarf, other light) and each face found in a
group photo is also compared in evened-out-light and mirrored form; the best score wins. This helps a lot but is not magic.
Known limits (say them to the judges): face recognition is less accurate for some skin tones / bad light / small faces;
a wrong match blurs a stranger's face (low harm), a miss leaves her visible. Nothing here verifies that the person who
registers the photo is really the person in it - that needs liveness/ID checks (roadmap).
"""
import base64
import logging
import os
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

try:
    import cv2
except Exception:        # opencv not installed: face features simply stay off
    cv2 = None

log = logging.getLogger("tila.faces")
MODEL_DIR = Path(os.getenv("MODEL_DIR", Path(__file__).resolve().parent.parent / "models"))
DET_NAME = "face_detection_yunet_2023mar.onnx"
REC_NAME = "face_recognition_sface_2021dec.onnx"
THRESHOLD = float(os.getenv("FACE_THRESHOLD", "0.363"))   # OpenCV's published cosine threshold for SFace: enough to ASK her
STRICT = float(os.getenv("FACE_STRICT", "0.45"))          # stricter bar before anything is deleted automatically (explicit photos)
MAX_SIDE = 1600           # detection runs on a downscaled copy


@dataclass
class Face:
    box: tuple            # x, y, w, h in ORIGINAL image pixels
    feat: np.ndarray      # 128 floats
    variants: list = field(default_factory=list)   # extra templates of the SAME face: evened-out light, mirrored


@dataclass
class Match:
    chat_id: int
    box: tuple
    score: float


def _look_variants(aligned):
    """Cheap re-renderings of an aligned 112x112 face: lighting evened out (CLAHE on lightness) and mirrored."""
    out = []
    try:
        lab = cv2.cvtColor(aligned, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        l = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(4, 4)).apply(l)
        out.append(cv2.cvtColor(cv2.merge([l, a, b]), cv2.COLOR_LAB2BGR))
        out.append(cv2.flip(aligned, 1))
    except Exception:
        pass
    return out


class SFaceEngine:
    def __init__(self, det_path, rec_path):
        self.det = cv2.FaceDetectorYN.create(str(det_path), "", (320, 320), 0.8, 0.3, 5000)
        self.rec = cv2.FaceRecognizerSF.create(str(rec_path), "")

    def detect(self, bgr):
        h, w = bgr.shape[:2]
        scale = min(1.0, MAX_SIDE / max(h, w))
        img = cv2.resize(bgr, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA) if scale < 1 else bgr
        self.det.setInputSize((img.shape[1], img.shape[0]))
        _, rows = self.det.detect(img)
        out = []
        for row in (rows if rows is not None else []):
            aligned = self.rec.alignCrop(img, row)
            feat = self.rec.feature(aligned).astype(np.float32).reshape(-1)
            # Robustness to real life: the same woman in dim / harsh light, or turned the other way, should still match.
            extra = [self.rec.feature(v).astype(np.float32).reshape(-1) for v in _look_variants(aligned)]
            x, y, bw, bh = (float(v) / scale for v in row[:4])
            out.append(Face((x, y, bw, bh), feat, extra))
        return out

    def similarity(self, a, b):
        a = np.asarray(a, np.float32).reshape(1, -1)
        b = np.asarray(b, np.float32).reshape(1, -1)
        return float(self.rec.match(a, b, cv2.FaceRecognizerSF_FR_COSINE))


_engine = None
_tried = False


def get_engine():
    global _engine, _tried
    if _engine is None and not _tried:
        _tried = True
        det, rec = MODEL_DIR / DET_NAME, MODEL_DIR / REC_NAME
        if cv2 is None:
            log.warning("opencv not installed - face protection disabled")
        elif not (det.exists() and rec.exists()):
            log.warning("face models missing in %s - run: python download_models.py", MODEL_DIR)
        else:
            try:
                _engine = SFaceEngine(det, rec)
                log.info("face engine ready")
            except Exception as e:
                log.error("could not load face models: %s", e)
    return _engine


def set_engine(engine):          # used by tests
    global _engine, _tried
    _engine, _tried = engine, True


def decode(data: bytes):
    if cv2 is None:
        return None
    return cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)


MIN_FACE = 60            # px: a face narrower than this in the photo is too small to describe reliably


def enroll(data: bytes, engine=None):
    """Registers HERSELF from a photo she sent (processed in memory, nothing is kept but the 128 numbers).
    -> (status, template_bytes | None); status: ok | none (no face) | small | multi (more than one person) | unreadable | off (no engine).
    Faces much smaller than the biggest one (people far in the background) are ignored."""
    eng = engine or get_engine()
    if eng is None:
        return "off", None
    img = decode(data)
    if img is None:
        return "unreadable", None
    found = sorted(eng.detect(img), key=lambda f: f.box[2] * f.box[3], reverse=True)
    if not found:
        return "none", None
    big = found[0]
    if [f for f in found[1:] if f.box[2] >= 0.4 * big.box[2]]:
        return "multi", None
    if big.box[2] < MIN_FACE:
        return "small", None
    return "ok", np.asarray(big.feat, np.float32).reshape(-1).tobytes()


def parse_template(b64: str):
    """Face template computed ON THE PHONE (Mini App): base64 of 128 little-endian float32. Returns np.float32[128] or None."""
    try:
        raw = base64.b64decode(b64, validate=True)
    except Exception:
        return None
    if len(raw) != 512:
        return None
    v = np.frombuffer(raw, dtype="<f4").astype(np.float32)
    if not np.all(np.isfinite(v)) or not (0.1 < float(np.linalg.norm(v)) < 1000):
        return None
    return v


def find_matches(engine, faces, enrolled):
    """enrolled: list of (chat_id, template). Each detected face is matched to its best owner above THRESHOLD."""
    out = []
    for f in faces:
        best = None
        looks = [f.feat] + list(getattr(f, "variants", None) or [])
        for chat_id, emb in enrolled:            # she may have several templates (with / without makeup, glasses...): any one may match
            s = max(engine.similarity(x, emb) for x in looks)
            if best is None or s > best[0]:
                best = (s, chat_id)
        if best and best[0] >= THRESHOLD:
            out.append(Match(best[1], f.box, best[0]))
    return out


def _redact(img, box, mode):
    x, y, w, h = box
    pad = 0.3
    x0, y0 = max(0, int(x - w * pad)), max(0, int(y - h * pad))
    x1, y1 = min(img.shape[1], int(x + w * (1 + pad))), min(img.shape[0], int(y + h * (1 + pad)))
    if x1 <= x0 or y1 <= y0:
        return
    roi = img[y0:y1, x0:x1]
    if mode == "black":
        roi[:] = 0
        return
    rh, rw = roi.shape[:2]            # blur: mosaic first (not reversible), then smooth
    small = cv2.resize(roi, (max(3, rw // 14), max(3, rh // 14)), interpolation=cv2.INTER_AREA)
    mosaic = cv2.resize(small, (rw, rh), interpolation=cv2.INTER_LINEAR)
    k = (max(rw, rh) // 4) | 1
    roi[:] = cv2.GaussianBlur(mosaic, (k, k), 0)


def protect(img, matches, modes):
    out = img.copy()
    for m in matches:
        _redact(out, m.box, modes.get(m.chat_id, "blur"))
    ok, buf = cv2.imencode(".jpg", out, [cv2.IMWRITE_JPEG_QUALITY, 90])
    return buf.tobytes() if ok else b""


def match_owners(db, data: bytes, engine=None) -> dict:
    """Which registered women appear in this image? -> {chat_id: {"count": n, "best": score}} (empty if none / engine missing)."""
    eng = engine or get_engine()
    if eng is None:
        return {}
    enrolled = [(cid, np.frombuffer(b, np.float32)) for cid, b in db.all_faces()]
    if not enrolled:
        return {}
    img = decode(data)
    if img is None:
        return {}
    owners = {}
    for m in find_matches(eng, eng.detect(img), enrolled):
        o = owners.setdefault(m.chat_id, {"count": 0, "best": 0.0})
        o["count"] += 1
        o["best"] = max(o["best"], m.score)
    return owners


def redact_for_owner(db, data: bytes, owner: int, engine=None) -> bytes:
    """JPEG of the image with ONLY this woman's face(s) hidden (her chosen style). b'' if her face isn't found."""
    eng = engine or get_engine()
    img = decode(data) if eng is not None else None
    if img is None:
        return b""
    mine = [(owner, np.frombuffer(b, np.float32)) for cid, b in db.all_faces() if cid == owner]
    matches = find_matches(eng, eng.detect(img), mine)
    return protect(img, matches, {owner: db.get_mode(owner)}) if matches else b""
