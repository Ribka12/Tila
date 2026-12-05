"""Public link scanner: finds a survivor's registered photo on PUBLIC pages, no admin rights needed.

Works on:
 - public Telegram channels that have the web preview (t.me/s/<channel>) - reads recent posts' photos
 - any ordinary public web page - reads its <img>/og:image pictures
It compares ONLY against the requesting user's own photo fingerprints (never the whole registry), downloads images in memory,
and keeps nothing but the link + distance. Limits: private groups/channels, login-walled sites (Instagram, Facebook, TikTok),
channels with preview disabled and anything JavaScript-rendered cannot be scanned. No face search here on purpose
(see README: a face search over public pages is a stalking tool unless identity is verified).
"""
import io
import ipaddress
import re
import socket
import time
from dataclasses import dataclass, field
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup
from PIL import Image

from . import hashing

HEADERS = {"User-Agent": "TilaScanner/0.1 (+hackathon prototype; protects survivors)"}
MAX_IMAGE_BYTES = 8 * 1024 * 1024
MAX_PAGE_BYTES = 3 * 1024 * 1024
MIN_SIDE = 80
BG_RE = re.compile(r"url\(['\"]?(.*?)['\"]?\)")


class ScanError(Exception):
    pass


@dataclass
class Hit:
    source: str
    image_url: str
    distance: int
    kind: str          # "match" | "possible"
    chat_id: object = None   # owner of the matched fingerprint (None for ad-hoc scans)


@dataclass
class Report:
    target: str
    pages: int = 0
    images: int = 0
    hits: list = field(default_factory=list)
    errors: list = field(default_factory=list)
    checked: list = field(default_factory=list)    # image URLs examined this run (for the "already seen" cache)


def normalize_target(text: str):
    """User input -> URL to fetch. t.me/chan, @chan, https://t.me/chan[/123] -> public preview page."""
    t = text.strip()
    m = re.match(r"^(?:https?://)?(?:t\.me|telegram\.me)/(?:s/)?([A-Za-z0-9_]{4,})(?:/(\d+))?/?(?:\?.*)?$", t)
    if m and not m.group(1).lower().startswith(("joinchat", "addstickers")):
        url = f"https://t.me/s/{m.group(1)}"
        if m.group(2):
            url += f"?before={int(m.group(2)) + 1}"
        return url
    if re.match(r"^@[A-Za-z0-9_]{4,}$", t):
        return f"https://t.me/s/{t[1:]}"
    if re.match(r"^https?://", t, re.I) and not re.search(r"t\.me/(\+|joinchat)", t):
        return t
    raise ScanError("unsupported")


def _check_safe(url, allow_private):
    p = urlparse(url)
    if p.scheme not in ("http", "https") or not p.hostname:
        raise ScanError("bad url")
    if allow_private:
        return
    try:
        infos = socket.getaddrinfo(p.hostname, p.port or (443 if p.scheme == "https" else 80))
    except socket.gaierror:
        raise ScanError("host not found")
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast or ip.is_unspecified:
            raise ScanError("blocked address")      # SSRF guard (prototype: DNS rebinding not handled)


def _get(session, url, limit, allow_private):
    for _ in range(4):
        _check_safe(url, allow_private)
        r = session.get(url, headers=HEADERS, timeout=12, stream=True, allow_redirects=False)
        if r.status_code in (301, 302, 303, 307, 308) and r.headers.get("Location"):
            url = urljoin(url, r.headers["Location"]); r.close(); continue
        if r.status_code != 200:
            r.close(); raise ScanError(f"http {r.status_code}")
        buf = io.BytesIO()
        for chunk in r.iter_content(65536):
            buf.write(chunk)
            if buf.tell() > limit:
                r.close(); raise ScanError("too large")
        return buf.getvalue(), r.headers.get("Content-Type", ""), url
    raise ScanError("too many redirects")


def extract_images(html: str, base_url: str):
    """-> (list of (image_url, source_link), next_page_url | None)"""
    soup = BeautifulSoup(html, "html.parser")
    found, seen = [], set()

    def add(img, src):
        if img and img not in seen and not img.startswith("data:"):
            seen.add(img); found.append((img, src))

    for a in soup.select("a.tgme_widget_message_photo_wrap"):           # Telegram channel posts
        m = BG_RE.search(a.get("style", ""))
        if m:
            add(urljoin(base_url, m.group(1)), urljoin(base_url, a.get("href", base_url)))
    for tag in soup.select("meta[property='og:image'], meta[name='twitter:image']"):
        add(urljoin(base_url, tag.get("content", "")), base_url)
    for img in soup.find_all("img"):
        add(urljoin(base_url, img.get("src") or img.get("data-src") or ""), base_url)
    more = soup.select_one("a.tme_messages_more")
    nxt = urljoin(base_url, more["href"]) if more and more.get("href") else None
    return found, nxt


def scan(target: str, hashes: list, *, max_pages=3, max_images=40, allow_private=False, delay=0.4, skip=None) -> Report:
    """hashes: list of hex strings, or list of (chat_id, hex) so hits know whose photo matched. skip: image URLs to ignore."""
    owners = [(None, h) if isinstance(h, str) else (h[0], h[1]) for h in hashes]
    url = normalize_target(target)
    rep = Report(target=url)
    session = requests.Session()
    done = set()
    while url and rep.pages < max_pages and rep.images < max_images:
        try:
            body, _, final = _get(session, url, MAX_PAGE_BYTES, allow_private)
        except ScanError as e:
            rep.errors.append(f"{url}: {e}"); break
        except requests.RequestException as e:
            rep.errors.append(f"{url}: {type(e).__name__}"); break
        rep.pages += 1
        images, nxt = extract_images(body.decode("utf-8", "replace"), final)
        for img_url, source in images:
            if rep.images >= max_images or img_url in done or (skip is not None and img_url in skip):
                continue
            done.add(img_url)
            time.sleep(delay)
            try:
                data, ctype, _ = _get(session, img_url, MAX_IMAGE_BYTES, allow_private)
                with Image.open(io.BytesIO(data)) as im:
                    im.load()
                    if min(im.size) < MIN_SIDE:
                        continue
                    hv = hashing.dhash_variants(im)
            except Exception:
                continue
            rep.images += 1
            rep.checked.append(img_url)
            best = {}
            for owner, x in owners:
                best[owner] = min(best.get(owner, 99), hashing.best_distance(hv, x))
            for owner, d in best.items():
                if d <= hashing.MATCH_DISTANCE:
                    rep.hits.append(Hit(source, img_url, d, "match", owner))
                elif d <= hashing.REVIEW_DISTANCE:
                    rep.hits.append(Hit(source, img_url, d, "possible", owner))
        url = nxt if nxt and nxt != url else None
    return rep
