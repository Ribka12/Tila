import io, os, sys, tempfile, threading, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from core import detector, faces, scanner, hashing, policy, takedown, links, radar
from core.db import DB
from tests.test_core import synth, jpeg


class AbuseDetectorTests(unittest.TestCase):
    def kind(self, t):
        r = detector.analyze(t); return r.kind, r.level

    def test_english_abuse(self):
        for t in ["you stupid slut", "what a bitch", "go die", "b1tch", "s l u t", "you sluuuut", "sl*t", "ugly and dumb"]:
            self.assertEqual(self.kind(t)[0], "abuse", t)
        self.assertEqual(self.kind("you are stupid"), ("abuse", "medium"))

    def test_amharic_abuse_and_spelling_variants(self):
        for t in ["ሸርሙጣ ነሽ", "ሸርሙጥ", "ሸርሞጣ", "አንቺ ጋለሞታ", "ሴተኛ አዳሪ ነሽ"]:
            self.assertEqual(self.kind(t), ("abuse", "high"), t)
        self.assertEqual(self.kind("ደደብ እና ባለጌ"), ("abuse", "high"))
        # homophone spelling: ሠ vs ሰ, ሐ vs ሀ
        self.assertEqual(self.kind("ዝሙተኛ")[0], "abuse")

    def test_finglish_abuse(self):
        for t in ["sheremuta", "anchi sheremuta nesh", "galemota", "dedeb ena balege"]:
            self.assertEqual(self.kind(t)[0], "abuse", t)

    def test_threats(self):
        for t in ["እገድልሻለሁ", "egedlishalehu", "i will kill you", "I know where you live", "acid on your face"]:
            self.assertEqual(self.kind(t), ("threat", "high"), t)

    def test_no_false_positives(self):
        for t in ["ብር ስንት ነው", "ብርሃን ነው", "my class starts at 5", "assistant manager", "skill test", "hello shoe store",
                  "how many birr is a taxi", "ሰላም እንዴት ነሽ", "selam, ke-hone?", "i like this picture"]:
            self.assertEqual(self.kind(t)[0], "none", t)

    def test_addword_live(self):
        old = detector.CUSTOM_PATH
        tmp = tempfile.NamedTemporaryFile(suffix=".json", delete=False); tmp.close(); os.unlink(tmp.name)
        detector.CUSTOM_PATH = type(old)(tmp.name)
        try:
            self.assertEqual(self.kind("you qwertyzz")[0], "none")
            self.assertTrue(detector.add_word("abuse_mild", "qwertyzz"))
            self.assertEqual(self.kind("you qwertyzz"), ("abuse", "medium"))
            self.assertFalse(detector.add_word("nonsense", "x"))
        finally:
            detector.CUSTOM_PATH = old
            if os.path.exists(tmp.name): os.unlink(tmp.name)
            detector.reload()


class FakeEngine:
    """Stands in for YuNet+SFace (models can't be downloaded in the test sandbox)."""
    def __init__(self, found): self.found = found
    def detect(self, bgr): return self.found
    def similarity(self, a, b):
        a, b = np.asarray(a, np.float32), np.asarray(b, np.float32)
        return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))


def vec(i):
    v = np.zeros(128, np.float32); v[i] = 1; return v


class FacePipelineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False); self.tmp.close()
        self.db = DB(self.tmp.name)
        self.img = np.random.default_rng(0).integers(60, 200, (300, 400, 3), dtype=np.uint8)
        ok, buf = faces.cv2.imencode(".png", self.img); self.data = buf.tobytes()
        self.mine, self.other = vec(0), vec(1)
        self.db.add_face(7, self.mine.tobytes())

    def tearDown(self): os.unlink(self.tmp.name)

    def region(self, jpg, box):
        im = faces.decode(jpg); x, y, w, h = box
        return im[y:y + h, x:x + w].astype(float)

    def test_black_box_only_on_her_face(self):
        self.db.set_mode(7, "black")
        eng = FakeEngine([faces.Face((100, 80, 80, 80), self.mine), faces.Face((280, 100, 60, 60), self.other)])
        out = faces.redact_for_owner(self.db, self.data, 7, eng)
        self.assertLess(self.region(out, (110, 90, 60, 60)).mean(), 12)
        ok, buf = faces.cv2.imencode(".jpg", self.img, [faces.cv2.IMWRITE_JPEG_QUALITY, 90])
        baseline = self.region(buf.tobytes(), (280, 100, 60, 60))
        self.assertEqual(float(abs(self.region(out, (280, 100, 60, 60)) - baseline).max()), 0.0)   # stranger untouched

    def test_blur_destroys_detail(self):
        self.db.set_mode(7, "blur")
        out = faces.redact_for_owner(self.db, self.data, 7, FakeEngine([faces.Face((100, 80, 80, 80), self.mine)]))
        self.assertLess(self.region(out, (110, 90, 60, 60)).std(), self.img[90:150, 110:170].astype(float).std() * 0.35)

    def test_nothing_when_her_face_absent(self):
        self.assertEqual(faces.redact_for_owner(self.db, self.data, 7, FakeEngine([faces.Face((10, 10, 50, 50), self.other)])), b"")
        self.assertEqual(faces.match_owners(self.db, self.data, FakeEngine([])), {})

    def test_match_owners(self):
        eng = FakeEngine([faces.Face((100, 80, 80, 80), self.mine), faces.Face((280, 100, 60, 60), self.other)])
        self.assertEqual(list(faces.match_owners(self.db, self.data, eng)), [7])

    def test_parse_template_from_phone(self):
        import base64
        good = base64.b64encode(np.arange(1, 129, dtype="<f4").tobytes()).decode()
        self.assertEqual(faces.parse_template(good).shape, (128,))
        for bad in ["", "!!!", base64.b64encode(b"x" * 100).decode(), base64.b64encode(np.zeros(128, "<f4").tobytes()).decode(),
                    base64.b64encode(np.full(128, np.nan, "<f4").tobytes()).decode()]:
            self.assertIsNone(faces.parse_template(bad))

    def test_limits_modes_forget(self):
        for i in range(4): self.assertTrue(self.db.add_face(7, self.mine.tobytes()))      # 1 from setUp + 4 = 5 (the limit per person)
        self.assertFalse(self.db.add_face(7, self.mine.tobytes()))
        self.assertTrue(self.db.set_mode(7, "black")); self.assertFalse(self.db.set_mode(7, "delete"))
        self.db.add_source("https://t.me/s/chan", 7); self.db.add_case(7, "u", "i", "match", 1)
        self.db.delete_user_data(7)
        self.assertEqual((self.db.count_faces(7), self.db.sources_of(7), self.db.open_cases(7)), (0, [], []))


class PolicyTests(unittest.TestCase):
    """The rules: poster == her -> nothing; protected photo -> auto delete; her face in a normal photo -> ask; explicit -> delete."""
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False); self.tmp.close()
        self.db = DB(self.tmp.name)
        self.photo = synth(77); b = io.BytesIO(); self.photo.save(b, "PNG"); self.data = b.getvalue()
        self.h = hashing.dhash_image(self.photo)
        self.db.add_face(1, vec(0).tobytes())
        self.face = FakeEngine([faces.Face((50, 50, 100, 100), vec(0))])

    def tearDown(self): os.unlink(self.tmp.name)

    def other_photo(self):
        b = io.BytesIO(); synth(5).save(b, "PNG"); return b.getvalue()

    def test_poster_is_her_does_nothing(self):
        self.db.add_hash(1, self.h)
        self.assertEqual(policy.decide(self.db, self.data, 1, "", self.face, lambda d: True).action, "none")

    def test_protected_photo_by_someone_else_is_deleted(self):
        self.db.add_hash(1, self.h)
        d = policy.decide(self.db, self.data, 99, "", self.face)
        self.assertEqual((d.action, d.reason, list(d.owners)), ("delete", "hash", [1]))

    def test_normal_photo_with_her_face_asks_her(self):
        d = policy.decide(self.db, self.other_photo(), 99, "", self.face, lambda x: False)
        self.assertEqual((d.action, d.reason, list(d.owners)), ("ask", "face", [1]))
        d = policy.decide(self.db, self.other_photo(), 99, "", self.face, None)      # detector off -> still just ask
        self.assertEqual(d.action, "ask")

    def test_explicit_photo_with_her_face_is_deleted(self):
        d = policy.decide(self.db, self.other_photo(), 99, "", self.face, lambda x: True)
        self.assertEqual((d.action, d.reason), ("delete", "explicit_face"))

    def test_abusive_caption_deleted_and_clean_photo_ignored(self):
        e = FakeEngine([])
        self.assertEqual(policy.decide(self.db, self.other_photo(), 99, "you stupid slut", e).reason, "caption")
        self.assertEqual(policy.decide(self.db, self.other_photo(), 99, "nice day", e).action, "none")

    def test_near_match_only_notifies(self):
        flipped = f"{int(self.h, 16) ^ 0xFFF:016x}"               # 12 bits different -> 'possible'
        self.db.add_hash(1, flipped)
        d = policy.decide(self.db, self.data, 99, "", FakeEngine([]))
        self.assertEqual((d.action, d.possible_owner), ("none", 1))

    def test_pending_cases_sources(self):
        pid = self.db.add_pending(1, -100, 5, "fid", "Abebe", "Group")
        self.assertEqual(self.db.get_pending(pid)["status"], "open"); self.db.set_pending(pid, "kept")
        self.assertEqual(self.db.get_pending(pid)["status"], "kept")
        self.assertEqual(self.db.recent_pending(1, -100), 1)
        cid, new = self.db.add_case(1, "https://t.me/x/1", "http://i/1.jpg", "match", 0); self.assertTrue(new)
        self.assertEqual(self.db.add_case(1, "https://t.me/x/1", "http://i/1.jpg", "match", 0), (cid, False))
        self.assertEqual(len(self.db.open_cases(1)), 1); self.db.set_case(cid, "deleted"); self.assertEqual(self.db.open_cases(1), [])
        self.assertTrue(self.db.add_source("https://t.me/s/chan", 0)); self.assertFalse(self.db.add_source("https://t.me/s/chan", 0))
        self.assertEqual(self.db.global_sources(), ["https://t.me/s/chan"])


class TakedownAndLinks(unittest.TestCase):
    def test_parse_links(self):
        self.assertEqual(links.parse_tme_post("https://t.me/testchan/13"), ("@testchan", 13))
        self.assertEqual(links.parse_tme_post("https://t.me/c/1234567/9"), (-1001234567, 9))
        self.assertIsNone(links.parse_tme_post("https://example.com/a/1"))

    def test_report_and_reporter_url(self):
        import base64, json
        subj, body = takedown.build_report("en", ["https://t.me/x/1"])
        self.assertIn("https://t.me/x/1", body)
        url = takedown.reporter_url("https://site.netlify.app/", "abuse@telegram.org", subj, body)
        raw = url.split("#", 1)[1]; raw += "=" * (-len(raw) % 4)
        self.assertEqual(json.loads(base64.urlsafe_b64decode(raw))["t"], "abuse@telegram.org")
        s2, b2 = takedown.build_report("am", ["https://t.me/x/1"]); self.assertIn("https://t.me/x/1", b2)

    def test_send_email_with_pdf_attachment(self):
        import smtplib
        sent = []
        class FakeSMTP:
            def __init__(self, host, port, timeout=0): pass
            def __enter__(self): return self
            def __exit__(self, *a): pass
            def starttls(self): pass
            def login(self, u, p): pass
            def send_message(self, m): sent.append(m)
        old = smtplib.SMTP; smtplib.SMTP = FakeSMTP
        os.environ.update(SMTP_HOST="h", SMTP_USER="tila@example.org", SMTP_PASS="x", SMTP_PORT="587")
        try:
            self.assertTrue(takedown.smtp_configured())
            takedown.send_email("subject", "body", b"%PDF-1.4 test")
        finally:
            smtplib.SMTP = old
            for k in ("SMTP_HOST", "SMTP_USER", "SMTP_PASS", "SMTP_PORT"): os.environ.pop(k)
        m = sent[0]; self.assertEqual(m["To"], takedown.TO_DEFAULT)
        self.assertEqual([p.get_filename() for p in m.iter_attachments()], ["tila-evidence.pdf"])


class FaceMathParity(unittest.TestCase):
    """The phone's alignment (facemath.js) must equal OpenCV's warp, or phone templates won't match server templates."""
    def run_case(self, pts, seed):
        import base64, json, subprocess
        img = np.asarray(synth(seed, (640, 480)).convert("RGB"), dtype=np.uint8)
        h, w = img.shape[:2]
        rgba = np.dstack([img, np.full((h, w), 255, np.uint8)])
        out = subprocess.run(["node", os.path.join(os.path.dirname(__file__), "jsface.js")], check=True, capture_output=True,
                             input=json.dumps({"w": w, "h": h, "rgba": base64.b64encode(rgba.tobytes()).decode(), "pts": pts}).encode()).stdout
        js = np.frombuffer(out, np.float32).reshape(3, 112, 112)
        tpl = np.array([[38.2946, 51.6963], [73.5318, 51.5014], [56.0252, 71.7366], [41.5493, 92.3655], [70.7299, 92.2041]])
        src = np.array(pts, float); ms, md = src.mean(0), tpl.mean(0); s, d = src - ms, tpl - md
        a = (s * d).sum() / (s * s).sum(); b = (s[:, 0] * d[:, 1] - s[:, 1] * d[:, 0]).sum() / (s * s).sum()
        tx, ty = md[0] - (a * ms[0] - b * ms[1]), md[1] - (b * ms[0] + a * ms[1])
        ref = faces.cv2.warpAffine(img, np.array([[a, -b, tx], [b, a, ty]]), (112, 112), flags=faces.cv2.INTER_LINEAR)
        return float(abs(js - ref.transpose(2, 0, 1).astype(np.float32)).mean())

    def test_upright_and_rotated_faces(self):
        upright = [[250, 200], [350, 200], [300, 250], [262, 300], [338, 300]]
        rotated = [[270, 170], [360, 215], [330, 265], [255, 262], [320, 305]]
        self.assertLess(self.run_case(upright, 1), 1.0)
        self.assertLess(self.run_case(rotated, 2), 1.0)


class Handler(BaseHTTPRequestHandler):
    pages, images = {}, {}
    def log_message(self, *a): pass
    def do_GET(self):
        if self.path in self.pages:
            body, ctype = self.pages[self.path].encode(), "text/html"
        elif self.path in self.images:
            body, ctype = self.images[self.path], "image/jpeg"
        else:
            self.send_response(404); self.end_headers(); return
        self.send_response(200); self.send_header("Content-Type", ctype); self.end_headers(); self.wfile.write(body)


def jpg_bytes(img):
    b = io.BytesIO(); img.convert("RGB").save(b, "JPEG", quality=85); return b.getvalue()


class ScannerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.leak = synth(321)
        Handler.images = {"/i/1.jpg": jpg_bytes(synth(1)), "/i/2.jpg": jpg_bytes(synth(2)),
                          "/i/leak.jpg": jpg_bytes(cls.leak.resize((500, 389))), "/i/4.jpg": jpg_bytes(synth(4))}
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        base = f"http://127.0.0.1:{cls.srv.server_port}"
        def post(i, img): return (f'<div class="tgme_widget_message_wrap"><a class="tgme_widget_message_photo_wrap" '
                                  f'href="https://t.me/testchan/{i}" style="width:800px;background-image:url(\'{base}/i/{img}\')"></a></div>')
        Handler.pages = {
            "/s/testchan": "<html>" + post(12, "1.jpg") + post(13, "leak.jpg") + f'<a class="tme_messages_more" href="/s/testchan?before=12"></a></html>',
            "/s/testchan?before=12": "<html>" + post(10, "2.jpg") + post(9, "4.jpg") + "</html>",
            "/page": f'<html><head><meta property="og:image" content="{base}/i/leak.jpg"></head><body><img src="/i/1.jpg"></body></html>',
        }
        cls.base = base
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls): cls.srv.shutdown()

    def test_finds_leak_in_channel_and_follows_pagination(self):
        rep = scanner.scan(self.base + "/s/testchan", [hashing.dhash_image(self.leak)], allow_private=True, delay=0)
        self.assertEqual(rep.pages, 2); self.assertEqual(rep.images, 4)
        self.assertEqual([(h.kind, h.source) for h in rep.hits], [("match", "https://t.me/testchan/13")])

    def test_generic_web_page(self):
        rep = scanner.scan(self.base + "/page", [hashing.dhash_image(self.leak)], allow_private=True, delay=0)
        self.assertEqual(len(rep.hits), 1)

    def test_no_hit_for_other_photo(self):
        rep = scanner.scan(self.base + "/s/testchan", [hashing.dhash_image(synth(999))], allow_private=True, delay=0)
        self.assertEqual(rep.hits, [])

    def test_ssrf_guard_blocks_local_addresses(self):
        rep = scanner.scan(self.base + "/s/testchan", [hashing.dhash_image(self.leak)], delay=0)
        self.assertEqual(rep.images, 0); self.assertTrue(any("blocked" in e for e in rep.errors))

    def test_radar_sweep_notifies_only_owner_once(self):
        tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False); tmp.close()
        try:
            db = DB(tmp.name)
            db.add_hash(1, hashing.dhash_image(self.leak)); db.add_hash(2, hashing.dhash_image(synth(999)))
            db.add_source(self.base + "/s/testchan", 0)
            kw = dict(allow_private=True, delay=0)
            r1 = radar.sweep(db, **kw)
            self.assertEqual([(c, h.source) for c, h in r1.hits], [(1, "https://t.me/testchan/13")])
            self.assertEqual(radar.sweep(db, **kw).hits, [])                         # seen cache + alert dedupe: no repeat
            r3 = radar.sweep(db, only_user=1, use_seen=False, **kw)                  # her button: re-checks, shows hit again
            self.assertEqual(len(r3.hits), 1)
            self.assertEqual(radar.sweep(db, only_user=2, use_seen=False, **kw).hits, [])
        finally:
            os.unlink(tmp.name)

    def test_personal_source_only_for_that_user(self):
        tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False); tmp.close()
        try:
            db = DB(tmp.name)
            db.add_hash(1, hashing.dhash_image(self.leak)); db.add_hash(2, hashing.dhash_image(self.leak))
            db.add_source(self.base + "/s/testchan", 2)                              # only user 2 watches it
            hits = radar.sweep(db, allow_private=True, delay=0).hits
            self.assertEqual([c for c, _ in hits], [2])
        finally:
            os.unlink(tmp.name)

    def test_private_invites_refused(self):
        with self.assertRaises(scanner.ScanError): scanner.normalize_target("https://t.me/+AbCdEfGh")


if __name__ == "__main__":
    unittest.main(verbosity=2)
