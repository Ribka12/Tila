"""Radar: scans a WATCH LIST of public sources for survivors' protected photos, on demand and in the background.

 - shared sources (added by admins with /addsource) are checked against every survivor's fingerprints
 - personal sources (/watch) are checked against that survivor's fingerprints only
 - a match is reported only to the owner of the matched fingerprint
Scope: public Telegram channels, private channels/groups reachable by a user-account scanner from an invite link (see userbot.py), and public web pages. It cannot search "the internet" or log in to Instagram /
Facebook / TikTok (no public API, login-walled, against their rules): for those, StopNCII + reverse image search are linked from the bot.
"""
from dataclasses import dataclass, field

from . import links, scanner, userbot


@dataclass
class SweepResult:
    sources: int = 0
    images: int = 0
    hits: list = field(default_factory=list)      # [(chat_id, scanner.Hit)]
    errors: list = field(default_factory=list)


def default_scan(url, hashes, skip=None, **kw):
    """Best way to read one watched place.
    - private invite links / t.me/c/...: only the user-account scanner can open them
    - public Telegram channels: user-account scanner when running (deep history), else the public web preview
    - everything else: normal public web page"""
    kind, ub = links.source_kind(url), userbot.get()
    if kind in ("invite", "private"):
        if ub is None:
            raise scanner.ScanError("private places need the user-account scanner (not running)")
        return ub.scan(url, hashes, skip=skip)
    if kind == "tg" and ub is not None:
        try:
            return ub.scan(url, hashes, skip=skip)
        except scanner.ScanError:
            pass                                             # fall back to the public web preview below
    return scanner.scan(url, hashes, skip=skip, **kw)


def sweep(db, *, only_user=None, use_seen=True, scan_fn=None, **scan_kw) -> SweepResult:
    """use_seen=True (background): skip images already checked, report each hit once.
    use_seen=False (user pressed the button): re-check everything and show all hits (alerts are marked as sent)."""
    scan_fn = scan_fn or default_scan
    hashes = [x for x in db.all_hashes() if only_user is None or x[0] == only_user]
    owners = {c for c, _ in hashes}
    targets = {}
    for url in db.global_sources():
        targets.setdefault(url, set()).update(owners)
    for owner, url in db.user_sources(only_user):
        if owner in owners:
            targets.setdefault(url, set()).add(owner)
    res = SweepResult()
    skip = db.seen_set() if use_seen else None
    for url, who in targets.items():
        hs = [x for x in hashes if x[0] in who]
        try:
            rep = scan_fn(url, hs, skip=skip, **scan_kw)
        except scanner.ScanError as e:
            res.errors.append(f"{url}: {e}")
            continue
        res.sources += 1
        res.images += rep.images
        res.errors += rep.errors
        if use_seen:
            db.mark_seen(rep.checked)
            if skip is not None:
                skip.update(rep.checked)
        for h in rep.hits:
            is_new = db.alert_new(h.chat_id, h.image_url)
            if is_new or not use_seen:
                res.hits.append((h.chat_id, h))
    return res
