"""v4: mirrored copies, several face 'looks', strict auto-delete, private/public channel scanner (fake Telegram), link kinds."""
import asyncio, io, os, sys, tempfile, unittest
import numpy as np
from PIL import ImageOps
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from core import faces, guard, hashing, links, policy, radar, scanner, userbot, nsfw
from core.db import DB
from tests.test_core import synth
from tests.test_new import FakeEngine, vec


def png(img):
    b = io.BytesIO(); img.save(b, "PNG"); return b.getvalue()


def mixed(angle_deg, i=0):
    """unit vector whose cosine with vec(i) is cos(angle)"""
    a = np.deg2rad(angle_deg); v = np.zeros(128, np.float32); v[i] = np.cos(a); v[(i + 1) % 128] = np.sin(a); return v


class MirrorTests(unittest.TestCase):
    def test_mirrored_copy_of_protected_photo_is_caught(self):
        tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False); tmp.close()
        try:
            db = DB(tmp.name); o = synth(41)
            db.add_hash(5, hashing.dhash_image(o))
            self.assertEqual(guard.check_image(db, png(o)).action, "delete")
            v = guard.check_image(db, png(ImageOps.mirror(o)))
            self.assertEqual((v.action, v.chat_id), ("delete", 5))
            self.assertEqual(guard.check_image(db, png(synth(42))).action, "ignore")
        finally:
            os.unlink(tmp.name)


class LooksAndStrictness(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False); self.tmp.close()
        self.db = DB(self.tmp.name)
        b = io.BytesIO(); synth(3).save(b, "PNG"); self.data = b.getvalue()
    def tearDown(self): os.unlink(self.tmp.name)

    def test_any_of_her_templates_matches(self):
        self.db.add_face(1, vec(0).tobytes())                 # look 1 (e.g. with makeup)
        self.db.add_face(1, vec(7).tobytes())                 # look 2 (e.g. without)
        stranger = FakeEngine([faces.Face((1, 1, 50, 50), vec(40))])
        self.assertEqual(faces.match_owners(self.db, self.data, stranger), {})
        as_look2 = FakeEngine([faces.Face((1, 1, 50, 50), vec(7))])
        self.assertEqual(list(faces.match_owners(self.db, self.data, as_look2)), [1])

    def test_light_or_mirror_variant_can_rescue_a_match(self):
        self.db.add_face(1, vec(0).tobytes())
        f = faces.Face((1, 1, 50, 50), vec(40), variants=[vec(5), vec(0)])      # base render misses, evened-out render hits
        self.assertEqual(list(faces.match_owners(self.db, self.data, FakeEngine([f]))), [1])

    def test_explicit_needs_a_strong_match_to_auto_delete(self):
        self.db.add_face(1, vec(0).tobytes())
        weak = FakeEngine([faces.Face((1, 1, 50, 50), mixed(68))])               # cosine ~0.37: above ask-bar, below delete-bar
        d = policy.decide(self.db, self.data, 99, "", weak, lambda x: True)
        self.assertEqual((d.action, d.reason), ("ask", "face"))                  # explicit but unsure -> she decides, nothing deleted
        strong = FakeEngine([faces.Face((1, 1, 50, 50), mixed(10))])
        d = policy.decide(self.db, self.data, 99, "", strong, lambda x: True)
        self.assertEqual((d.action, d.reason), ("delete", "explicit_face"))
        d = policy.decide(self.db, self.data, 99, "", strong, lambda x: False)   # normal photo, clearly her -> ask
        self.assertEqual(d.action, "ask")

    def test_nsfw_detector_is_none_without_package(self):
        nsfw._det, nsfw._tried = None, False
        try:
            self.assertIsNone(nsfw.detector())
        finally:
            nsfw._det, nsfw._tried = None, True


class LinkKinds(unittest.TestCase):
    def test_normalize(self):
        self.assertEqual(links.normalize_source("https://t.me/+AbCdEfGhIj"), ("invite", "https://t.me/+AbCdEfGhIj"))
        self.assertEqual(links.normalize_source("t.me/joinchat/AbCdEfGhIj")[0], "invite")
        self.assertEqual(links.normalize_source("https://t.me/c/1234567/9"), ("private", "https://t.me/c/1234567"))
        self.assertEqual(links.normalize_source("@leakchannel"), ("tg", "https://t.me/s/leakchannel"))
        self.assertEqual(links.normalize_source("https://t.me/leakchannel/55"), ("tg", "https://t.me/s/leakchannel?before=56"))
        self.assertEqual(links.normalize_source("https://example.com/page")[0], "web")
        for bad in ["", "hello", "t.me/addstickers/pack", "ftp://x"]:
            with self.assertRaises(ValueError): links.normalize_source(bad)
        self.assertEqual(links.invite_hash("https://t.me/+AbCdEfGhIj"), "AbCdEfGhIj")


# ------------------------------------------------------------------ user-account scanner against a fake Telegram
class Ent:
    def __init__(self, id, username=None): self.id, self.username = id, username


class Msg:
    def __init__(self, id, img=None, photo=True):
        self.id, self.photo, self.document, self._data = id, photo if img is not None else None, None, (png(img) if img is not None else b"")


class FakeClient:
    def __init__(self, entity, msgs): self.entity, self.msgs, self.opened = entity, msgs, []
    async def get_entity(self, ref): self.opened.append(ref); return self.entity
    async def iter_messages(self, entity, limit=None):
        for m in self.msgs[:limit]: yield m
    async def download_media(self, msg, file=None): return msg._data


class UserbotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        userbot.PAUSE = 0
        cls.leak = synth(321)

    def make(self, entity):
        msgs = [Msg(5, synth(1)), Msg(6, None), Msg(7, ImageOps.mirror(self.leak)), Msg(8, synth(2))]
        ub = userbot.UserbotScanner(client=FakeClient(entity, msgs)); ub.start(); return ub

    def test_public_channel_finds_even_a_mirrored_leak(self):
        ub = self.make(Ent(111, "leakchan"))
        rep = ub.scan("https://t.me/s/leakchan", [(1, hashing.dhash_image(self.leak))])
        self.assertEqual(rep.images, 3)                                         # the text-only message is skipped
        self.assertEqual([(h.kind, h.source, h.chat_id) for h in rep.hits], [("match", "https://t.me/leakchan/7", 1)])
        self.assertEqual(ub.client.opened, ["leakchan"])

    def test_private_place_links_use_c_form_that_the_bot_can_delete(self):
        ub = self.make(Ent(1234567))
        rep = ub.scan("https://t.me/c/1234567", [(1, hashing.dhash_image(self.leak))])
        self.assertEqual(rep.hits[0].source, "https://t.me/c/1234567/7")
        self.assertEqual(links.parse_tme_post(rep.hits[0].source), (-1001234567, 7))
        self.assertEqual(ub.client.opened, [-1001234567])

    def test_seen_cache_skips_old_messages_and_other_owner_not_matched(self):
        ub = self.make(Ent(111, "leakchan"))
        rep = ub.scan("https://t.me/s/leakchan", [(1, hashing.dhash_image(self.leak))], skip={"https://t.me/leakchan/5", "https://t.me/leakchan/7"})
        self.assertEqual((rep.images, rep.hits), (1, []))
        rep = ub.scan("https://t.me/s/leakchan", [(2, hashing.dhash_image(synth(999)))])
        self.assertEqual(rep.hits, [])

    def test_radar_routes_private_links_and_needs_scanner(self):
        userbot.set_instance(None)
        with self.assertRaises(scanner.ScanError): radar.default_scan("https://t.me/+AbCdEfGhIj", [(1, "0" * 16)])
        ub = self.make(Ent(111, "leakchan")); userbot.set_instance(ub)
        try:
            tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False); tmp.close()
            db = DB(tmp.name); db.add_hash(1, hashing.dhash_image(self.leak)); db.add_source("https://t.me/s/leakchan", 0)
            res = radar.sweep(db)
            self.assertEqual([(c, h.source) for c, h in res.hits], [(1, "https://t.me/leakchan/7")])
            self.assertEqual(radar.sweep(db).hits, [])                          # already alerted: no repeat
            os.unlink(tmp.name)
        finally:
            userbot.set_instance(None)

    def test_scanner_off_by_default(self):
        self.assertFalse(userbot.configured())


if __name__ == "__main__":
    unittest.main(verbosity=2)
