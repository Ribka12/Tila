"""SQLite storage. Stores ONLY hashes, metadata and text excerpts - never images."""
import hashlib
import json
import sqlite3
import time
from contextlib import closing

MAX_HASHES_PER_USER = 5
MAX_FACES_PER_USER = 5      # a photo = 1 fingerprint + (if a face is found) 1 face template, so the same limit of 5 photos per person
FACE_MODES = ("blur", "black")      # how "hide my face" looks; delete is a per-photo decision now

SCHEMA = """
CREATE TABLE IF NOT EXISTS users(
  chat_id INTEGER PRIMARY KEY, lang TEXT DEFAULT 'en', created REAL);
CREATE TABLE IF NOT EXISTS hashes(
  id INTEGER PRIMARY KEY AUTOINCREMENT, chat_id INTEGER, hash TEXT, created REAL);
CREATE TABLE IF NOT EXISTS faces(
  id INTEGER PRIMARY KEY AUTOINCREMENT, chat_id INTEGER, emb BLOB, created REAL);
CREATE TABLE IF NOT EXISTS sources(
  id INTEGER PRIMARY KEY AUTOINCREMENT, url TEXT, owner INTEGER DEFAULT 0, created REAL, UNIQUE(url, owner));
CREATE TABLE IF NOT EXISTS pending(
  id INTEGER PRIMARY KEY AUTOINCREMENT, owner INTEGER, chat_id INTEGER, message_id INTEGER, file_id TEXT,
  poster TEXT, group_title TEXT, created REAL, status TEXT DEFAULT 'open');
CREATE TABLE IF NOT EXISTS cases(
  id INTEGER PRIMARY KEY AUTOINCREMENT, owner INTEGER, url TEXT, image_url TEXT, kind TEXT, distance INTEGER,
  created REAL, status TEXT DEFAULT 'open', UNIQUE(owner, image_url));
CREATE TABLE IF NOT EXISTS seen_images(url TEXT PRIMARY KEY);
CREATE TABLE IF NOT EXISTS alerts_sent(chat_id INTEGER, url TEXT, PRIMARY KEY(chat_id, url));
CREATE TABLE IF NOT EXISTS events(
  id INTEGER PRIMARY KEY AUTOINCREMENT, case_key TEXT, ts REAL, kind TEXT,
  detail TEXT, prev_hash TEXT, hash TEXT);
"""


class DB:
    def __init__(self, path="tila.db"):
        self.path = path
        with closing(self._c()) as c:
            c.executescript(SCHEMA)
            for stmt in ("ALTER TABLE users ADD COLUMN face_mode TEXT DEFAULT 'blur'",
                         "ALTER TABLE faces ADD COLUMN pid INTEGER"):        # pid = id of the photo (hashes.id) this face template came from
                try:
                    c.execute(stmt)
                    c.commit()
                except sqlite3.OperationalError:
                    pass     # column already exists

    def _c(self):
        c = sqlite3.connect(self.path)
        c.row_factory = sqlite3.Row
        return c

    # ---- users / language
    def ensure_user(self, chat_id):
        with closing(self._c()) as c, c:
            c.execute("INSERT OR IGNORE INTO users(chat_id,created) VALUES(?,?)", (chat_id, time.time()))

    def user_exists(self, chat_id) -> bool:
        with closing(self._c()) as c:
            return c.execute("SELECT 1 FROM users WHERE chat_id=?", (chat_id,)).fetchone() is not None

    def get_lang(self, chat_id):
        with closing(self._c()) as c:
            r = c.execute("SELECT lang FROM users WHERE chat_id=?", (chat_id,)).fetchone()
        return r["lang"] if r else "en"

    def set_lang(self, chat_id, lang):
        self.ensure_user(chat_id)
        with closing(self._c()) as c, c:
            c.execute("UPDATE users SET lang=? WHERE chat_id=?", (lang, chat_id))

    # ---- hash registry
    def add_hash(self, chat_id, h) -> bool:
        h = h.lower()
        self.ensure_user(chat_id)
        with closing(self._c()) as c, c:
            n = c.execute("SELECT COUNT(*) FROM hashes WHERE chat_id=?", (chat_id,)).fetchone()[0]
            if n >= MAX_HASHES_PER_USER:
                return False
            if c.execute("SELECT 1 FROM hashes WHERE chat_id=? AND hash=?", (chat_id, h)).fetchone():
                return True
            c.execute("INSERT INTO hashes(chat_id,hash,created) VALUES(?,?,?)", (chat_id, h, time.time()))
        return True

    # ---- "my photos": one photo = one fingerprint (+ one face template when a face was found); max 5, she can add / remove
    def add_photo(self, chat_id, h, emb=None):
        """-> ("ok", photo_id) | ("dup", photo_id) | ("full", None)"""
        h = h.lower()
        self.ensure_user(chat_id)
        with closing(self._c()) as c, c:
            r = c.execute("SELECT id FROM hashes WHERE chat_id=? AND hash=?", (chat_id, h)).fetchone()
            if r:
                return "dup", r["id"]
            if c.execute("SELECT COUNT(*) FROM hashes WHERE chat_id=?", (chat_id,)).fetchone()[0] >= MAX_HASHES_PER_USER:
                return "full", None
            pid = c.execute("INSERT INTO hashes(chat_id,hash,created) VALUES(?,?,?)", (chat_id, h, time.time())).lastrowid
            if emb:
                c.execute("INSERT INTO faces(chat_id,emb,created,pid) VALUES(?,?,?,?)", (chat_id, emb, time.time(), pid))
        return "ok", pid

    def list_photos(self, chat_id):
        with closing(self._c()) as c:
            rows = c.execute("SELECT id,hash,created FROM hashes WHERE chat_id=? ORDER BY id", (chat_id,)).fetchall()
            face_pids = {r["pid"] for r in c.execute("SELECT pid FROM faces WHERE chat_id=? AND pid IS NOT NULL", (chat_id,))}
        return [{"id": r["id"], "hash": r["hash"], "created": r["created"], "has_face": r["id"] in face_pids} for r in rows]

    def delete_photo(self, chat_id, pid) -> bool:
        with closing(self._c()) as c, c:
            n = c.execute("DELETE FROM hashes WHERE id=? AND chat_id=?", (pid, chat_id)).rowcount
            c.execute("DELETE FROM faces WHERE pid=? AND chat_id=?", (pid, chat_id))
        return n > 0

    def all_hashes(self):
        with closing(self._c()) as c:
            return [(r["chat_id"], r["hash"]) for r in c.execute("SELECT chat_id,hash FROM hashes")]

    def count_hashes(self, chat_id):
        with closing(self._c()) as c:
            return c.execute("SELECT COUNT(*) FROM hashes WHERE chat_id=?", (chat_id,)).fetchone()[0]

    # ---- watch list for the radar (owner 0 = shared source added by an admin)
    def add_source(self, url, owner=0) -> bool:
        with closing(self._c()) as c, c:
            cur = c.execute("INSERT OR IGNORE INTO sources(url,owner,created) VALUES(?,?,?)", (url, owner, time.time()))
            return cur.rowcount > 0

    def remove_source(self, url, owner=0) -> bool:
        with closing(self._c()) as c, c:
            return c.execute("DELETE FROM sources WHERE url=? AND owner=?", (url, owner)).rowcount > 0

    def global_sources(self):
        with closing(self._c()) as c:
            return [r["url"] for r in c.execute("SELECT url FROM sources WHERE owner=0 ORDER BY id")]

    def sources_of(self, owner):
        with closing(self._c()) as c:
            return [r["url"] for r in c.execute("SELECT url FROM sources WHERE owner=? ORDER BY id", (owner,))]

    def count_sources_of(self, owner):
        with closing(self._c()) as c:
            return c.execute("SELECT COUNT(*) FROM sources WHERE owner=?", (owner,)).fetchone()[0]

    def user_sources(self, owner=None):
        """[(owner, url)] for personal sources: one user's, or everyone's when owner is None."""
        q, a = ("SELECT owner,url FROM sources WHERE owner=?", (owner,)) if owner is not None else ("SELECT owner,url FROM sources WHERE owner!=0", ())
        with closing(self._c()) as c:
            return [(r["owner"], r["url"]) for r in c.execute(q + " ORDER BY id", a)]

    def seen_set(self):
        with closing(self._c()) as c:
            return {r["url"] for r in c.execute("SELECT url FROM seen_images")}

    def mark_seen(self, urls):
        with closing(self._c()) as c, c:
            c.executemany("INSERT OR IGNORE INTO seen_images(url) VALUES(?)", [(u,) for u in urls])

    def clear_seen(self):
        with closing(self._c()) as c, c:
            c.execute("DELETE FROM seen_images")

    def alert_new(self, chat_id, url) -> bool:
        with closing(self._c()) as c, c:
            return c.execute("INSERT OR IGNORE INTO alerts_sent(chat_id,url) VALUES(?,?)", (chat_id, url)).rowcount > 0

    # ---- decisions waiting for the survivor ("someone posted a photo that looks like you")
    def add_pending(self, owner, chat_id, message_id, file_id, poster, group_title) -> int:
        with closing(self._c()) as c, c:
            return c.execute("INSERT INTO pending(owner,chat_id,message_id,file_id,poster,group_title,created) VALUES(?,?,?,?,?,?,?)",
                             (owner, chat_id, message_id, file_id, poster, group_title, time.time())).lastrowid

    def get_pending(self, pid):
        with closing(self._c()) as c:
            r = c.execute("SELECT * FROM pending WHERE id=?", (pid,)).fetchone()
        return dict(r) if r else None

    def set_pending(self, pid, status):
        with closing(self._c()) as c, c:
            c.execute("UPDATE pending SET status=? WHERE id=?", (status, pid))

    def recent_pending(self, owner, chat_id, seconds=600) -> int:
        with closing(self._c()) as c:
            return c.execute("SELECT COUNT(*) FROM pending WHERE owner=? AND chat_id=? AND created>?",
                             (owner, chat_id, time.time() - seconds)).fetchone()[0]

    # ---- cases: copies of her protected photos found by the radar / scans
    def add_case(self, owner, url, image_url, kind, distance):
        """Returns (case_id, is_new)."""
        with closing(self._c()) as c, c:
            cur = c.execute("INSERT OR IGNORE INTO cases(owner,url,image_url,kind,distance,created) VALUES(?,?,?,?,?,?)",
                            (owner, url, image_url, kind, distance, time.time()))
            if cur.rowcount:
                return cur.lastrowid, True
            r = c.execute("SELECT id FROM cases WHERE owner=? AND image_url=?", (owner, image_url)).fetchone()
            return r["id"], False

    def get_case(self, cid):
        with closing(self._c()) as c:
            r = c.execute("SELECT * FROM cases WHERE id=?", (cid,)).fetchone()
        return dict(r) if r else None

    def set_case(self, cid, status):
        with closing(self._c()) as c, c:
            c.execute("UPDATE cases SET status=? WHERE id=?", (status, cid))

    def open_cases(self, owner):
        with closing(self._c()) as c:
            return [dict(r) for r in c.execute(
                "SELECT * FROM cases WHERE owner=? AND status IN ('open','warned','report_ready') ORDER BY id", (owner,))]

    # ---- face templates (biometric: stored only with consent, erased by /forget)
    def add_face(self, chat_id, emb: bytes) -> bool:
        self.ensure_user(chat_id)
        with closing(self._c()) as c, c:
            n = c.execute("SELECT COUNT(*) FROM faces WHERE chat_id=?", (chat_id,)).fetchone()[0]
            if n >= MAX_FACES_PER_USER:
                return False
            c.execute("INSERT INTO faces(chat_id,emb,created) VALUES(?,?,?)", (chat_id, emb, time.time()))
        return True

    def all_faces(self):
        with closing(self._c()) as c:
            return [(r["chat_id"], bytes(r["emb"])) for r in c.execute("SELECT chat_id,emb FROM faces")]

    def count_faces(self, chat_id):
        with closing(self._c()) as c:
            return c.execute("SELECT COUNT(*) FROM faces WHERE chat_id=?", (chat_id,)).fetchone()[0]

    def get_mode(self, chat_id):
        with closing(self._c()) as c:
            r = c.execute("SELECT face_mode FROM users WHERE chat_id=?", (chat_id,)).fetchone()
        return (r["face_mode"] if r and r["face_mode"] in FACE_MODES else "blur")

    def set_mode(self, chat_id, mode):
        if mode not in FACE_MODES:
            return False
        self.ensure_user(chat_id)
        with closing(self._c()) as c, c:
            c.execute("UPDATE users SET face_mode=? WHERE chat_id=?", (mode, chat_id))
        return True

    def delete_user_data(self, chat_id):
        """Survivor-controlled erase: hashes + face templates + her evidence log."""
        with closing(self._c()) as c, c:
            c.execute("DELETE FROM faces WHERE chat_id=?", (chat_id,))
            c.execute("DELETE FROM hashes WHERE chat_id=?", (chat_id,))
            c.execute("DELETE FROM sources WHERE owner=?", (chat_id,))
            c.execute("DELETE FROM alerts_sent WHERE chat_id=?", (chat_id,))
            c.execute("DELETE FROM cases WHERE owner=?", (chat_id,))
            c.execute("DELETE FROM pending WHERE owner=?", (chat_id,))
            c.execute("DELETE FROM events WHERE case_key=?", (f"user:{chat_id}",))

    # ---- tamper-evident event log (hash chain per case)
    @staticmethod
    def _link(prev, ts, kind, detail):
        return hashlib.sha256(f"{prev}|{ts!r}|{kind}|{detail}".encode("utf-8")).hexdigest()

    def log_event(self, case_key, kind, detail: dict):
        ts = time.time()
        d = json.dumps(detail, ensure_ascii=False, sort_keys=True)
        with closing(self._c()) as c, c:
            last = c.execute("SELECT hash FROM events WHERE case_key=? ORDER BY id DESC LIMIT 1", (case_key,)).fetchone()
            prev = last["hash"] if last else "GENESIS"
            c.execute("INSERT INTO events(case_key,ts,kind,detail,prev_hash,hash) VALUES(?,?,?,?,?,?)",
                      (case_key, ts, kind, d, prev, self._link(prev, ts, kind, d)))

    def events(self, case_key):
        with closing(self._c()) as c:
            rows = c.execute("SELECT * FROM events WHERE case_key=? ORDER BY id", (case_key,)).fetchall()
        return [dict(r, detail=json.loads(r["detail"])) for r in rows]

    def verify_chain(self, case_key) -> bool:
        prev = "GENESIS"
        with closing(self._c()) as c:
            for r in c.execute("SELECT * FROM events WHERE case_key=? ORDER BY id", (case_key,)):
                if r["prev_hash"] != prev or r["hash"] != self._link(prev, r["ts"], r["kind"], r["detail"]):
                    return False
                prev = r["hash"]
        return True
