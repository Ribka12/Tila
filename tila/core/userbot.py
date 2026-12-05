"""Optional USER-ACCOUNT scanner (Telethon / MTProto). A bot cannot read channel history, cannot join channels and cannot open private
invite links. A normal user account can. So Tila can run one dedicated "scanner" account which:

  * reads the history of PUBLIC channels/groups (no joining needed) much deeper than the web preview does,
  * JOINS a PRIVATE channel/group when it is given an invite link (t.me/+...) and reads it,
  * (admins) finds public channels by keyword with Telegram's own search.

What it NEVER does: post, reply, add people, or store images. Photos are downloaded into memory, fingerprinted, compared against the
requesting survivor's OWN fingerprints, and dropped. Private places are joined ONLY from a link that a survivor (/watch) or an admin
(/addsource) supplied; Telegram offers no way to list private channels, so nobody can "scan every private channel".

Setup: python login_userbot.py  (once, interactive)  -> put TG_API_ID, TG_API_HASH, TG_SESSION in .env.  Use a DEDICATED phone number,
not a personal one: Telegram can limit accounts that join many channels. Name it clearly ("Tila safety scanner").
NOT tested against real Telegram in the build sandbox (no internet) - test with a private test channel first.
"""
import asyncio
import logging
import os
import threading
import time
from dataclasses import dataclass

from PIL import Image
import io

from . import hashing, links, scanner

log = logging.getLogger("tila.userbot")
API_ID = int(os.getenv("TG_API_ID", "0") or 0)
API_HASH = os.getenv("TG_API_HASH", "")
SESSION = os.getenv("TG_SESSION", "")
MAX_MESSAGES = int(os.getenv("USERBOT_MAX_MESSAGES", "300"))        # how far back one pass looks in one channel
MAX_JOINS_PER_DAY = int(os.getenv("USERBOT_MAX_JOINS_PER_DAY", "5"))
CAN_JOIN = os.getenv("USERBOT_JOIN", "1") == "1"
MAX_IMAGE_BYTES = 8 * 1024 * 1024
MIN_SIDE = 80
PAUSE = float(os.getenv("USERBOT_PAUSE", "0.35"))                   # polite pause between downloads (flood limits)


def configured() -> bool:
    return bool(API_ID and API_HASH and SESSION)


def message_link(entity, msg_id: int) -> str:
    name = getattr(entity, "username", None)
    return f"https://t.me/{name}/{msg_id}" if name else f"https://t.me/c/{entity.id}/{msg_id}"


def _is_image(msg) -> bool:
    if getattr(msg, "photo", None):
        return True
    doc = getattr(msg, "document", None)
    return bool(doc and (getattr(doc, "mime_type", "") or "").startswith("image/") and getattr(doc, "size", 0) <= MAX_IMAGE_BYTES)


class UserbotScanner:
    """Runs a Telethon client on its own thread/event loop so the (synchronous) radar can call it."""

    def __init__(self, client=None):
        self.client = client                       # tests inject a fake
        self._loop = None
        self._joins = []                           # timestamps of private joins (daily cap)
        self.error = ""

    # ---------------------------------------------------------------- lifecycle
    def start(self, timeout=40) -> bool:
        if self.client is not None and self._loop is None:
            self._loop = asyncio.new_event_loop()
            threading.Thread(target=self._loop.run_forever, daemon=True).start()
            return True
        ready = threading.Event()

        def run():
            self._loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self._loop)
            self._loop.create_task(self._connect(ready))
            self._loop.run_forever()
        threading.Thread(target=run, daemon=True, name="tila-userbot").start()
        ready.wait(timeout)
        return not self.error and self.client is not None

    async def _connect(self, ready):
        try:
            from telethon import TelegramClient
            from telethon.sessions import StringSession
            self.client = TelegramClient(StringSession(SESSION), API_ID, API_HASH, loop=self._loop)
            await self.client.connect()
            if not await self.client.is_user_authorized():
                self.error = "TG_SESSION is not logged in - run login_userbot.py again"
                self.client = None
            else:
                me = await self.client.get_me()
                log.info("user-account scanner ready as %s", getattr(me, "username", None) or getattr(me, "first_name", "?"))
        except Exception as e:                     # telethon missing, bad credentials, no network...
            self.error = f"{type(e).__name__}: {e}"
            self.client = None
            log.warning("user-account scanner unavailable: %s", self.error)
        finally:
            ready.set()

    def _call(self, coro, timeout):
        return asyncio.run_coroutine_threadsafe(coro, self._loop).result(timeout)

    # ---------------------------------------------------------------- public (sync) API used by radar / bot
    def scan(self, source: str, hashes: list, *, skip=None, max_images=None, **_ignored) -> scanner.Report:
        """Same contract as scanner.scan: returns a scanner.Report. Raises scanner.ScanError when the place can't be read."""
        try:
            return self._call(self._scan(source, hashes, skip, max_images or MAX_MESSAGES), timeout=60 + (max_images or MAX_MESSAGES) * 3)
        except scanner.ScanError:
            raise
        except Exception as e:
            raise scanner.ScanError(f"{type(e).__name__}: {e}")

    def discover(self, keyword: str, limit=10) -> list:
        """Public channels/groups whose name matches the keyword -> ['https://t.me/s/name', ...] (admins only, see bot.py)."""
        return self._call(self._discover(keyword, limit), timeout=60)

    # ---------------------------------------------------------------- async internals
    async def _resolve(self, source: str):
        kind = links.source_kind(source)
        if kind == "invite":
            return await self._join(links.invite_hash(source))
        if kind == "private":
            try:
                return await self.client.get_entity(int("-100" + str(links.private_id(source))))
            except Exception:
                raise scanner.ScanError("private place: the scanner account is not a member (send the invite link instead)")
        name = links.public_name(source)
        if not name:
            raise scanner.ScanError("not a Telegram place")
        try:
            return await self.client.get_entity(name)
        except Exception as e:
            raise scanner.ScanError(f"cannot open @{name} ({type(e).__name__})")

    async def _join(self, h: str):
        from telethon.tl.functions.messages import CheckChatInviteRequest, ImportChatInviteRequest
        from telethon.tl.types import ChatInviteAlready
        from telethon import errors
        try:
            info = await self.client(CheckChatInviteRequest(h))
        except (errors.InviteHashExpiredError, errors.InviteHashInvalidError):
            raise scanner.ScanError("this invite link is expired or invalid")
        if isinstance(info, ChatInviteAlready):
            return info.chat                       # already a member: no join needed
        if not CAN_JOIN:
            raise scanner.ScanError("joining private places is switched off (USERBOT_JOIN=0)")
        now = time.time()
        self._joins = [t for t in self._joins if now - t < 86400]
        if len(self._joins) >= MAX_JOINS_PER_DAY:
            raise scanner.ScanError("daily limit of private joins reached, try tomorrow")
        try:
            upd = await self.client(ImportChatInviteRequest(h))
            self._joins.append(now)
            return upd.chats[0]
        except errors.UserAlreadyParticipantError:
            info = await self.client(CheckChatInviteRequest(h))
            return info.chat
        except errors.InviteRequestSentError:
            self._joins.append(now)
            raise scanner.ScanError("join request sent - an admin of that place must approve the scanner account first")
        except (errors.InviteHashExpiredError, errors.InviteHashInvalidError):
            raise scanner.ScanError("this invite link is expired or invalid")

    async def _scan(self, source, hashes, skip, limit) -> scanner.Report:
        if self.client is None:
            raise scanner.ScanError("user-account scanner is not running")
        owners = [(None, h) if isinstance(h, str) else (h[0], h[1]) for h in hashes]
        entity = await self._resolve(source)
        rep = scanner.Report(target=source)
        rep.pages = 1
        try:
            from telethon.errors import FloodWaitError
        except Exception:
            class FloodWaitError(Exception):
                seconds = 0
        try:
            async for msg in self.client.iter_messages(entity, limit=limit):
                if not _is_image(msg):
                    continue
                link = message_link(entity, msg.id)
                if skip is not None and link in skip:
                    continue
                await asyncio.sleep(PAUSE)
                try:
                    data = await self.client.download_media(msg, file=bytes)      # in memory only
                    with Image.open(io.BytesIO(data)) as im:
                        im.load()
                        if min(im.size) < MIN_SIDE:
                            continue
                        hv = hashing.dhash_variants(im)
                except FloodWaitError as e:
                    if getattr(e, "seconds", 0) > 90:
                        rep.errors.append(f"{source}: Telegram asked to wait {e.seconds}s, stopped early")
                        break
                    await asyncio.sleep(e.seconds + 1)
                    continue
                except Exception:
                    continue
                rep.images += 1
                rep.checked.append(link)
                best = {}
                for owner, x in owners:
                    best[owner] = min(best.get(owner, 99), hashing.best_distance(hv, x))
                for owner, d in best.items():
                    if d <= hashing.MATCH_DISTANCE:
                        rep.hits.append(scanner.Hit(link, link, d, "match", owner))
                    elif d <= hashing.REVIEW_DISTANCE:
                        rep.hits.append(scanner.Hit(link, link, d, "possible", owner))
        except FloodWaitError as e:
            rep.errors.append(f"{source}: Telegram asked to wait {getattr(e, 'seconds', '?')}s")
        except Exception as e:
            if rep.images == 0:
                raise scanner.ScanError(f"cannot read history ({type(e).__name__})")
            rep.errors.append(f"{source}: stopped early ({type(e).__name__})")
        return rep

    async def _discover(self, keyword, limit):
        from telethon.tl.functions.contacts import SearchRequest
        res = await self.client(SearchRequest(q=keyword[:60], limit=min(limit, 20)))
        out = []
        for c in getattr(res, "chats", []):
            if getattr(c, "username", None) and not getattr(c, "bot", False):
                out.append(f"https://t.me/s/{c.username}")
        return out[:limit]


_instance = None


def start_if_configured():
    """Called once from bot.main(). Returns the running scanner or None (feature simply stays off)."""
    global _instance
    if _instance is None and configured():
        ub = UserbotScanner()
        _instance = ub if ub.start() else None
        if _instance is None:
            log.warning("user-account scanner NOT running: %s", ub.error or "unknown error")
    return _instance


def get():
    return _instance


def set_instance(ub):       # tests
    global _instance
    _instance = ub
