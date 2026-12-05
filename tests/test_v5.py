"""v5: photos are sent to the bot in chat: one step = fingerprint + face template; max 5 per person; add / remove; enrolment rules."""
import io, os, sys, tempfile, unittest
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from core import faces, hashing, policy
from core.db import DB
from core.i18n import T
from tests.test_core import synth
from tests.test_new import FakeEngine, vec


def png(img):
    b = io.BytesIO(); img.save(b, "PNG"); return b.getvalue()


def face(i, w=200):
    return faces.Face((10, 10, w, w), vec(i))


class EnrollTests(unittest.TestCase):
    data = png(synth(5))

    def test_one_clear_face_is_enrolled_as_128_float32(self):
        st, emb = faces.enroll(self.data, FakeEngine([face(3)]))
        self.assertEqual(st, "ok")
        self.assertEqual(np.frombuffer(emb, np.float32).shape, (128,))
        self.assertTrue(np.allclose(np.frombuffer(emb, np.float32), vec(3)))

    def test_no_face_small_face_and_unreadable(self):
        self.assertEqual(faces.enroll(self.data, FakeEngine([]))[0], "none")
        self.assertEqual(faces.enroll(self.data, FakeEngine([face(1, w=30)]))[0], "small")
        self.assertEqual(faces.enroll(b"not an image", FakeEngine([face(1)]))[0], "unreadable")

    def test_two_people_are_refused_but_far_background_faces_are_ignored(self):
        self.assertEqual(faces.enroll(self.data, FakeEngine([face(1), face(2)]))[0], "multi")
        st, emb = faces.enroll(self.data, FakeEngine([face(1, w=220), face(2, w=40)]))      # tiny face far behind her
        self.assertEqual(st, "ok")
        self.assertTrue(np.allclose(np.frombuffer(emb, np.float32), vec(1)))

    def test_engine_missing(self):
        faces.set_engine(None)
        try:
            faces._tried = True
            self.assertEqual(faces.enroll(self.data)[0], "off")
        finally:
            faces._engine, faces._tried = None, False


class PhotoRecordTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False); self.tmp.close()
        self.db = DB(self.tmp.name)
    def tearDown(self): os.unlink(self.tmp.name)

    def h(self, n): return f"{n:016x}"

    def test_add_list_dup_and_limit_of_5(self):
        for i in range(5):
            res, pid = self.db.add_photo(1, self.h(i + 1), vec(i).tobytes() if i % 2 == 0 else None)
            self.assertEqual(res, "ok")
        self.assertEqual(self.db.add_photo(1, self.h(99), vec(9).tobytes()), ("full", None))
        self.assertEqual(self.db.add_photo(1, self.h(3), None)[0], "dup")
        ph = self.db.list_photos(1)
        self.assertEqual([p["has_face"] for p in ph], [True, False, True, False, True])
        self.assertEqual((self.db.count_hashes(1), self.db.count_faces(1)), (5, 3))
        self.assertEqual(self.db.list_photos(2), [])                         # nobody else's photos

    def test_remove_one_frees_a_slot_and_erases_its_face(self):
        ids = [self.db.add_photo(1, self.h(i + 1), vec(i).tobytes())[1] for i in range(5)]
        self.assertTrue(self.db.delete_photo(1, ids[2]))
        self.assertEqual((self.db.count_hashes(1), self.db.count_faces(1)), (4, 4))
        self.assertNotIn(self.h(3), [x for _, x in self.db.all_hashes()])
        self.assertEqual(self.db.add_photo(1, self.h(50), vec(50).tobytes())[0], "ok")        # a slot is free again
        self.assertFalse(self.db.delete_photo(1, ids[2]))                    # already gone

    def test_cannot_remove_someone_elses_photo(self):
        pid = self.db.add_photo(1, self.h(1), vec(1).tobytes())[1]
        self.assertFalse(self.db.delete_photo(2, pid))
        self.assertEqual(self.db.count_hashes(1), 1)

    def test_forget_erases_photos(self):
        self.db.add_photo(1, self.h(1), vec(1).tobytes()); self.db.delete_user_data(1)
        self.assertEqual((self.db.list_photos(1), self.db.count_faces(1)), ([], 0))

    def test_old_database_without_pid_column_is_upgraded(self):
        import sqlite3
        tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False); tmp.close()
        try:
            c = sqlite3.connect(tmp.name)
            c.executescript("CREATE TABLE users(chat_id INTEGER PRIMARY KEY, lang TEXT DEFAULT 'en', created REAL);"
                            "CREATE TABLE hashes(id INTEGER PRIMARY KEY AUTOINCREMENT, chat_id INTEGER, hash TEXT, created REAL);"
                            "CREATE TABLE faces(id INTEGER PRIMARY KEY AUTOINCREMENT, chat_id INTEGER, emb BLOB, created REAL);")
            c.commit(); c.close()
            db = DB(tmp.name)
            self.assertEqual(db.add_photo(1, self.h(1), vec(1).tobytes())[0], "ok")
        finally:
            os.unlink(tmp.name)


class EndToEndMatching(unittest.TestCase):
    """She registers via the chat flow, then a stranger posts a photo of her in a group: the same decision rules apply."""
    def test_registered_photo_is_recognised_later(self):
        tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False); tmp.close()
        try:
            db = DB(tmp.name)
            data = png(synth(8))
            st, emb = faces.enroll(data, FakeEngine([face(4)]))
            self.assertEqual(db.add_photo(1, hashing.dhash_bytes(data), emb)[0], "ok")
            d = policy.decide(db, data, 99, "", None, None)                  # the very same photo posted by someone else
            self.assertEqual((d.action, d.reason), ("delete", "hash"))
            other = png(synth(9))                                            # a different photo that shows her face
            d = policy.decide(db, other, 99, "", FakeEngine([face(4)]), None)
            self.assertEqual((d.action, d.reason), ("ask", "face"))
            d = policy.decide(db, other, 1, "", FakeEngine([face(4)]), None)  # she posts it herself: nothing
            self.assertEqual(d.action, "none")
        finally:
            os.unlink(tmp.name)


class TextsTests(unittest.TestCase):
    def test_new_texts_exist_in_both_languages_and_format(self):
        keys = ["photos_head", "photos_none", "photos_hint", "photos_add", "btn_add_photo", "btn_remove_photo", "photo_line_face",
                "photo_line_noface", "photo_saved_face", "photo_saved_noface", "photo_multi", "photo_unreadable", "photo_dup",
                "photo_full", "photo_removed", "photo_gone"]
        for lang in ("en", "am"):
            for k in keys:
                self.assertIn(k, T[lang])
            T[lang]["photo_saved_face"].format(n=1, max=5); T[lang]["photos_head"].format(n=1, max=5)
            T[lang]["btn_remove_photo"].format(n=2); T[lang]["photo_full"].format(max=5); T[lang]["photos_none"].format(max=5)
        self.assertEqual(set(T["en"]), set(T["am"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
