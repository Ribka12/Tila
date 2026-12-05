"""Helpers for Telegram post links."""
import re

POST_RE = re.compile(r"^https?://t\.me/(?:s/)?(c/)?([A-Za-z0-9_]+)/(\d+)/?(?:\?.*)?$")


def parse_tme_post(url: str):
    """https://t.me/channel/123 -> ("@channel", 123); https://t.me/c/1234567/9 -> (-1001234567, 9); anything else -> None."""
    m = POST_RE.match(url or "")
    if not m:
        return None
    private, name, mid = m.groups()
    if private:
        return int("-100" + name), int(mid)
    if len(name) < 4:
        return None
    return "@" + name, int(mid)


# ---------------------------------------------------------------- what the survivor pastes into /watch
INVITE_RE = re.compile(r"^(?:https?://)?(?:t\.me|telegram\.me)/(?:\+|joinchat/)([A-Za-z0-9_-]{8,})/?(?:\?.*)?$", re.I)
PRIVATE_RE = re.compile(r"^(?:https?://)?(?:t\.me|telegram\.me)/c/(\d+)(?:/\d+)?/?(?:\?.*)?$", re.I)
PUBLIC_RE = re.compile(r"^(?:https?://)?(?:t\.me|telegram\.me)/(?:s/)?([A-Za-z0-9_]{4,})(?:/(\d+))?/?(?:\?.*)?$", re.I)
_RESERVED = ("joinchat", "addstickers", "addemoji", "share", "proxy", "socks", "c", "s", "login", "iv")


def source_kind(url: str) -> str:
    """'invite' (private channel/group invite link) | 'private' (t.me/c/ID) | 'tg' (public channel) | 'web'."""
    u = (url or "").strip()
    if INVITE_RE.match(u):
        return "invite"
    if PRIVATE_RE.match(u):
        return "private"
    m = PUBLIC_RE.match(u)
    if m and m.group(1).lower() not in _RESERVED:
        return "tg"
    if re.match(r"^@[A-Za-z0-9_]{4,}$", u):
        return "tg"
    return "web"


def normalize_source(text: str):
    """User text -> (kind, canonical url). Raises ValueError when it is nothing we can watch.
    invite -> https://t.me/+HASH ; private -> https://t.me/c/ID ; public channel -> https://t.me/s/name (works with and without a user account)."""
    t = (text or "").strip()
    m = INVITE_RE.match(t)
    if m:
        return "invite", f"https://t.me/+{m.group(1)}"
    m = PRIVATE_RE.match(t)
    if m:
        return "private", f"https://t.me/c/{m.group(1)}"
    if re.match(r"^@[A-Za-z0-9_]{4,}$", t):
        return "tg", f"https://t.me/s/{t[1:]}"
    m = PUBLIC_RE.match(t)
    if m and m.group(1).lower() not in _RESERVED:
        return "tg", f"https://t.me/s/{m.group(1)}" + (f"?before={int(m.group(2)) + 1}" if m.group(2) else "")
    if re.match(r"^https?://", t, re.I) and not re.search(r"t\.me/(\+|joinchat)", t, re.I):
        return "web", t
    raise ValueError("unsupported")


def public_name(url: str):
    m = PUBLIC_RE.match(url or "")
    return m.group(1) if m and m.group(1).lower() not in _RESERVED else None


def invite_hash(url: str):
    m = INVITE_RE.match(url or "")
    return m.group(1) if m else None


def private_id(url: str):
    m = PRIVATE_RE.match(url or "")
    return int(m.group(1)) if m else None
