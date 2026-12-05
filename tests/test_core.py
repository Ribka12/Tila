import io, os, subprocess, sys, tempfile, unittest
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from core import hashing, detector, evidence
from core.db import DB
from core.guard import check_image, check_group_text


def synth(seed, size=(900, 700)):
    """A structured pseudo-photo: smooth random field + shapes."""
    rng = np.random.default_rng(seed)
    low = rng.integers(0, 255, (6, 8, 3), dtype=np.uint8)
    img = Image.fromarray(low).resize(size, Image.BICUBIC)
    from PIL import ImageDraw
    d = ImageDraw.Draw(img)
    for _ in range(6):
        x, y = rng.integers(0, size[0] - 200), rng.integers(0, size[1] - 200)
        d.ellipse([x, y, x + rng.integers(80, 250), y + rng.integers(80, 250)],
                  fill=tuple(int(v) for v in rng.integers(0, 255, 3)))
    return img


def jpeg(img, q):
    b = io.BytesIO(); img.save(b, "JPEG", quality=q); return Image.open(io.BytesIO(b.getvalue()))


class HashTests(unittest.TestCase):
    def test_robust_to_light_edits(self):
        for seed in range(5):
            o = synth(seed); h = hashing.dhash_image(o)
            edits = {
                "resize": o.resize((300, 233)),
                "jpeg30": jpeg(o, 30),
                "blur": o.filter(ImageFilter.GaussianBlur(2)),
                "bright": ImageEnhance.Brightness(o).enhance(1.2),
            }
            for name, e in edits.items():
                self.assertLessEqual(hashing.distance(h, hashing.dhash_image(e)), hashing.MATCH_DISTANCE, f"{name} seed{seed}")

    def test_unrelated_images_far_apart(self):
        hs = [hashing.dhash_image(synth(s)) for s in range(10)]
        ds = [hashing.distance(hs[i], hs[j]) for i in range(10) for j in range(i + 1, 10)]
        self.assertGreater(min(ds), hashing.REVIEW_DISTANCE, f"min distance {min(ds)}")

    def test_known_limits_documented(self):
        o = synth(1); h = hashing.dhash_image(o)
        from PIL import ImageOps
        self.assertGreater(hashing.distance(h, hashing.dhash_image(ImageOps.mirror(o))), hashing.MATCH_DISTANCE)

    def test_js_python_parity(self):
        for seed in range(6):
            img = _flat = hashing._flatten(synth(seed)).resize((hashing.W, hashing.H), Image.BOX)
            rgb = np.asarray(img, dtype=np.uint8)
            rgba = np.dstack([rgb, np.full(rgb.shape[:2], 255, np.uint8)])
            out = subprocess.run(["node", os.path.join(os.path.dirname(__file__), "jshash.js")],
                                 input=rgba.tobytes(), capture_output=True, check=True).stdout.decode().strip()
            self.assertEqual(out, hashing.hash_from_pixels(rgb))


class DetectorTests(unittest.TestCase):
    def test_extortion_en(self):
        r = detector.analyze("Send 5000 birr tonight or I will leak your photos to your family")
        self.assertEqual((r.kind, r.level), ("extortion", "high"))

    def test_extortion_amharic(self):
        r = detector.analyze("ገንዘብ ካልላክሽ ፎቶሽን እለቀዋለሁ ለቤተሰብሽ")
        self.assertEqual((r.kind, r.level), ("extortion", "high"))

    def test_extortion_finglish(self):
        r = detector.analyze("kefi yelelesh bemehonu asarachewalehu lebetesebish")
        self.assertEqual(r.kind, "extortion")

    def test_phone_doxxing(self):
        r = detector.analyze("I will leak it, her number is 0911 234 567")
        self.assertIn("doxxing", r.categories); self.assertEqual(r.level, "high")

    def test_money_word_alone_is_not_flagged(self):
        self.assertEqual(detector.analyze("ብር ስንት ነው?").kind, "none")
        self.assertEqual(detector.analyze("how many birr is the taxi").kind, "none")

    def test_abuse(self):
        self.assertEqual(detector.analyze("you slut whore").kind, "abuse")
        self.assertEqual(detector.analyze("selam, ke-hone?").kind, "none")


class FlowTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False); self.tmp.close()
        self.db = DB(self.tmp.name)

    def tearDown(self):
        os.unlink(self.tmp.name)

    def png(self, img, fmt="PNG"):
        b = io.BytesIO(); img.save(b, fmt); return b.getvalue()

    def test_guard_deletes_match_ignores_other(self):
        photo = synth(42)
        self.db.add_hash(111, hashing.dhash_image(photo))
        v = check_image(self.db, self.png(jpeg(photo.resize((500, 389)), 40), "JPEG"))
        self.assertEqual((v.action, v.chat_id), ("delete", 111))
        self.assertEqual(check_image(self.db, self.png(synth(7))).action, "ignore")
        self.assertEqual(check_image(self.db, b"not an image").action, "ignore")

    def test_hash_limit_and_forget(self):
        for i in range(5): self.assertTrue(self.db.add_hash(1, f"{i:016x}"))
        self.assertFalse(self.db.add_hash(1, "f" * 16))
        self.db.log_event("user:1", "photo_protected", {"hash_prefix": "000000"})
        self.db.delete_user_data(1)
        self.assertEqual(self.db.count_hashes(1), 0); self.assertEqual(self.db.events("user:1"), [])

    def test_group_text_rules(self):
        self.assertTrue(check_group_text("pay me 3000 birr or I will leak your nudes")[0])
        self.assertFalse(check_group_text("how much is 50 birr in dollars")[0])

    def test_evidence_chain_and_pdf(self):
        k = "user:9"
        self.db.log_event(k, "photo_protected", {"hash_prefix": "abc123"})
        self.db.log_event(k, "threat_analyzed", {"kind": "extortion", "level": "high", "categories": ["threat_leak"], "excerpt": "ገንዘብ እለቀዋለሁ"})
        self.db.log_event(k, "link_added", {"url": "https://t.me/test"})
        self.assertTrue(self.db.verify_chain(k))
        import sqlite3
        c = sqlite3.connect(self.tmp.name); c.execute("UPDATE events SET detail='{}' WHERE id=2"); c.commit(); c.close()
        self.assertFalse(self.db.verify_chain(k))     # tampering detected
        pdf = evidence.build_pdf("T-000009", self.db.events(k), self.db.verify_chain(k))
        self.assertTrue(pdf.startswith(b"%PDF")); self.assertGreater(len(pdf), 1500)


if __name__ == "__main__":
    unittest.main(verbosity=2)
