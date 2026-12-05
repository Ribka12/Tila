"""Tila - women's safety bot for Telegram (python-telegram-bot v21+).  Run:  python bot.py"""
import asyncio
import io
import json
import logging
import os
import re
import time

from dotenv import load_dotenv
from telegram import (Update, ReplyKeyboardMarkup, KeyboardButton, WebAppInfo,
                      InlineKeyboardMarkup, InlineKeyboardButton as Btn)
from telegram.ext import (Application, CommandHandler, MessageHandler, ChatMemberHandler,
                          CallbackQueryHandler, ContextTypes, filters)

from core import hashing, kit, evidence, detector, faces, scanner, radar, policy, nsfw, takedown, links, userbot
from core.db import DB, FACE_MODES, MAX_FACES_PER_USER, MAX_HASHES_PER_USER
from core.guard import check_group_text
from core.i18n import T

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN", "")
WEBAPP_URL = os.getenv("WEBAPP_URL", "")
ADMIN_IDS = {int(x) for x in os.getenv("ADMIN_IDS", "").replace(" ", "").split(",") if x.isdigit()}
RADAR_MINUTES = int(os.getenv("RADAR_MINUTES", "30"))
MAX_WATCH = 5
db = DB(os.getenv("DB_PATH", "tila.db"))
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("tila")
logging.getLogger("httpx").setLevel(logging.WARNING)       # httpx logs every request URL, which contains the bot token
logging.getLogger("httpcore").setLevel(logging.WARNING)
PROXY = os.getenv("TG_PROXY", "").strip()                   # optional, e.g. socks5://127.0.0.1:1080 or http://127.0.0.1:8080 (needs: pip install "python-telegram-bot[socks]" for socks)


def L(chat_id):
    return db.get_lang(chat_id)


def tr(chat_id, key, **kw):
    v = T[L(chat_id)][key]
    return v.format(**kw) if kw else v


def both(key, **kw):                       # for messages posted in groups: English + Amharic
    return "\n".join(T[l][key].format(**kw) if kw else T[l][key] for l in ("en", "am"))


def all_labels(key):
    return {T["en"][key], T["am"][key]}


def menu(chat_id):
    t = T[L(chat_id)]
    rows = [[KeyboardButton(t["btn_scan"]), KeyboardButton(t["btn_threat"])],
            [KeyboardButton(t["btn_evidence"]), KeyboardButton(t["btn_takedown"])],
            [KeyboardButton(t["btn_help"]), KeyboardButton(t["btn_safety"])],
            [KeyboardButton(t["btn_settings"])]]
    rows.insert(0, [KeyboardButton(t["btn_protect"])])          # opens "my photos": she sends photos in the chat, the bot reads them in memory and deletes them
    return ReplyKeyboardMarkup(rows, resize_keyboard=True)


def more_places_keyboard():
    return InlineKeyboardMarkup([
        [Btn("🛡 StopNCII (Facebook, Instagram, TikTok…)", url="https://stopncii.org/")],
        [Btn("🔍 Google Lens", url="https://lens.google.com/"), Btn("TinEye", url="https://tineye.com/")],
        [Btn("Yandex Images", url="https://yandex.com/images/")]])


async def dm(ctx, chat_id, text, **kw):
    try:
        return await ctx.bot.send_message(chat_id, text, **kw)
    except Exception:
        log.info("Could not DM %s (blocked the bot, or never started it)", chat_id)


async def download(file_obj) -> bytes:
    return bytes(await file_obj.download_as_bytearray())     # memory only, never written to disk


async def safe_delete(bot, chat_id, message_id) -> bool:
    try:
        await bot.delete_message(chat_id, message_id)
        return True
    except Exception:
        return False


# ================================================================ private chat basics
async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat
    if chat.type != "private":
        return
    if not db.user_exists(chat.id):
        db.ensure_user(chat.id)
        if (update.effective_user.language_code or "").startswith("am"):
            db.set_lang(chat.id, "am")
    await update.message.reply_text(tr(chat.id, "welcome"), reply_markup=menu(chat.id))


async def help_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    cid = update.effective_chat.id
    await update.message.reply_text(tr(cid, "help_text"), reply_markup=menu(cid))


async def lang_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    cid = update.effective_chat.id
    db.set_lang(cid, "am" if L(cid) == "en" else "en")
    await update.message.reply_text(tr(cid, "lang_set"), reply_markup=menu(cid))


def settings_kb(cid):
    t, cur = T[L(cid)], db.get_mode(cid)
    rows = [[Btn(("✅ " if m == cur else "") + t[f"mode_{m}"], callback_data=f"mode:{m}")] for m in FACE_MODES]
    rows += [[Btn(t["btn_lang"], callback_data="lang")], [Btn(t["btn_erase"], callback_data="erase")]]
    return InlineKeyboardMarkup(rows)


async def settings_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    cid = update.effective_chat.id
    await update.effective_message.reply_text(tr(cid, "settings_head"), reply_markup=settings_kb(cid))


async def forget_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    cid = update.effective_chat.id
    kb = InlineKeyboardMarkup([[Btn(tr(cid, "yes_erase"), callback_data="fg:yes")], [Btn(tr(cid, "cancel"), callback_data="fg:no")]])
    await update.effective_message.reply_text(tr(cid, "forget_ask"), reply_markup=kb)


async def whoami(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"Your Telegram id: {update.effective_user.id}")


async def addword(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid, cid = update.effective_user.id, update.effective_chat.id
    if uid not in ADMIN_IDS:
        return await update.message.reply_text(tr(cid, "not_admin", i=uid))
    cats = [c for c in detector.CATEGORIES if c != "deadline_regex"]
    if len(ctx.args) < 2 or not detector.add_word(ctx.args[0], " ".join(ctx.args[1:])):
        return await update.message.reply_text(tr(cid, "addword_usage", cats=", ".join(cats)))
    await update.message.reply_text(tr(cid, "addword_ok", w=" ".join(ctx.args[1:]), c=ctx.args[0]))


# ================================================================ protect (Mini App)
async def got_webapp_data(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    cid = update.effective_chat.id
    try:
        data = json.loads(update.effective_message.web_app_data.data)
        h, f = str(data["h"]).lower(), data.get("f")
        src = data.get("src") if data.get("src") in ("live", "upload") else ""
    except Exception:
        h, f, src = "", None, ""
    if not hashing.valid_hash(h):
        return await update.message.reply_text(tr(cid, "bad_hash"))
    if not db.add_hash(cid, h):
        return await update.message.reply_text(tr(cid, "protect_full"))
    db.clear_seen()                                   # new fingerprint: the radar must re-check old images
    db.log_event(f"user:{cid}", "photo_protected", {"hash_prefix": h[:6], "source": src})
    await update.message.reply_text(tr(cid, "protected", n=db.count_hashes(cid)), reply_markup=menu(cid))
    if f:
        emb = faces.parse_template(f)
        if emb is None:
            await update.message.reply_text(tr(cid, "protected_face_bad"))
        elif db.add_face(cid, emb.tobytes()):
            db.log_event(f"user:{cid}", "face_enrolled", {"templates": db.count_faces(cid)})
            await update.message.reply_text(tr(cid, "protected_face_on", mode=T[L(cid)]["mode_names"][db.get_mode(cid)], n=db.count_faces(cid), max=MAX_FACES_PER_USER))
        else:
            await update.message.reply_text(tr(cid, "face_limit", n=MAX_FACES_PER_USER))
    elif not db.count_faces(cid):
        await update.message.reply_text(tr(cid, "protected_face_off"))


MAX_PHOTOS = MAX_HASHES_PER_USER


def photos_view(cid):
    """-> (text, inline keyboard | None): her protected photos with a remove button for each (max 5)."""
    ph = db.list_photos(cid)
    if not ph:
        return tr(cid, "photos_none", max=MAX_PHOTOS), None
    t = T[L(cid)]
    lines = [tr(cid, "photos_head", n=len(ph), max=MAX_PHOTOS)]
    for i, p in enumerate(ph, 1):
        lines.append(f"{i}. 🔖 {p['hash'][:6]} · {t['photo_line_face'] if p['has_face'] else t['photo_line_noface']} · {time.strftime('%d %b', time.localtime(p['created']))}")
    lines += ["", tr(cid, "photos_hint", max=MAX_PHOTOS)]
    rows = [[Btn(tr(cid, "btn_remove_photo", n=i), callback_data=f"ph:del:{p['id']}")] for i, p in enumerate(ph, 1)]
    rows.append([Btn(tr(cid, "btn_add_photo"), callback_data="ph:add")])
    return "\n".join(lines), InlineKeyboardMarkup(rows)


async def photos_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    cid = update.effective_chat.id
    text, kb = photos_view(cid)
    await ctx.bot.send_message(cid, text, reply_markup=kb or menu(cid))


async def private_photo(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """She sends a photo of herself (or a private photo she wants protected). One step does everything:
    the photo is read in memory -> fingerprint + (if one clear face) face template are saved -> her photo is deleted from the chat.
    Max 5 photos per person; she can add / remove them from the photos screen."""
    cid, msg = update.effective_chat.id, update.effective_message
    db.ensure_user(cid)
    try:
        tg_file = await (msg.photo[-1].get_file() if msg.photo else msg.document.get_file())
        data = await download(tg_file)
    except Exception:
        return await dm(ctx, cid, tr(cid, "photo_unreadable"), reply_markup=menu(cid))
    await safe_delete(ctx.bot, cid, msg.message_id)                       # her photo never stays in the chat
    try:
        h = await asyncio.to_thread(hashing.dhash_bytes, data)
    except Exception:
        return await dm(ctx, cid, tr(cid, "photo_unreadable"), reply_markup=menu(cid))
    status, emb = await asyncio.to_thread(faces.enroll, data)
    del data
    if status == "multi":
        return await dm(ctx, cid, tr(cid, "photo_multi"), reply_markup=menu(cid))
    res, _pid = db.add_photo(cid, h, emb)
    if res == "full":
        text, kb = photos_view(cid)
        await dm(ctx, cid, tr(cid, "photo_full", max=MAX_PHOTOS), reply_markup=kb or menu(cid))
        return
    if res == "dup":
        return await dm(ctx, cid, tr(cid, "photo_dup"), reply_markup=menu(cid))
    db.clear_seen()                                                       # new fingerprint: the radar must re-check old images
    db.log_event(f"user:{cid}", "photo_protected", {"hash_prefix": h[:6], "source": "chat"})
    if emb:
        db.log_event(f"user:{cid}", "face_enrolled", {"templates": db.count_faces(cid)})
    n = db.count_hashes(cid)
    await dm(ctx, cid, tr(cid, "photo_saved_face" if emb else "photo_saved_noface", n=n, max=MAX_PHOTOS), reply_markup=menu(cid))
    text, kb = photos_view(cid)
    await dm(ctx, cid, text, reply_markup=kb)


async def ph_callback(q, ctx, parts):
    uid, act = q.from_user.id, parts[1]
    if act == "add":
        await q.answer()
        return await ctx.bot.send_message(uid, tr(uid, "photos_add"))
    if act == "del":
        ok = db.delete_photo(uid, int(parts[2]))
        if ok:
            db.log_event(f"user:{uid}", "photo_removed", {})
        await q.answer(tr(uid, "photo_removed" if ok else "photo_gone"))
        text, kb = photos_view(uid)
        try:
            return await q.edit_message_text(text, reply_markup=kb)
        except Exception:
            return await ctx.bot.send_message(uid, text, reply_markup=kb)
    await q.answer()


async def private_media(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(tr(update.effective_chat.id, "voice_in_chat"))


# ================================================================ search (radar)
def origin_name(msg):
    o = getattr(msg, "forward_origin", None)
    if not o:
        return ""
    u = getattr(o, "sender_user", None)
    if u:
        return f"@{u.username}" if getattr(u, "username", None) else u.full_name
    return getattr(o, "sender_user_name", "") or getattr(getattr(o, "chat", None), "title", "") or ""


async def sweep_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    cid = update.effective_chat.id
    msg = update.effective_message
    if not any(c == cid for c, _ in db.all_hashes()):
        return await msg.reply_text(tr(cid, "scan_need_photo"))
    if not (db.global_sources() or db.sources_of(cid)):
        return await msg.reply_text(tr(cid, "sweep_no_sources"), reply_markup=more_places_keyboard())
    await msg.reply_text(tr(cid, "sweep_start"))
    res = await asyncio.to_thread(radar.sweep, db, only_user=cid, use_seen=False)
    db.log_event(f"user:{cid}", "scan_done", {"target": f"{res.sources} watched source(s)", "images": res.images, "hits": len(res.hits)})
    hits = [h for c, h in res.hits if c == cid][:5]
    text = tr(cid, "sweep_done", s=res.sources, n=res.images, h="" if hits else tr(cid, "sweep_nohit"))
    if hits:
        text += "\n\n" + tr(cid, "sweep_hits") + "\n" + "\n".join(f"- {h.source} ({h.kind}, {h.distance}/64)" for h in hits)
    text += "\n\n" + tr(cid, "sweep_next", m=RADAR_MINUTES or "-")
    await msg.reply_text(text, disable_web_page_preview=True)
    for h in hits:
        await handle_hit(ctx, cid, h)
    await msg.reply_text(tr(cid, "sweep_more"), reply_markup=more_places_keyboard())


async def handle_hit(ctx, owner, hit):
    """A copy of her protected photo was found. Exact match -> act now. Near match -> ask her first."""
    case_id, _ = db.add_case(owner, hit.source, hit.image_url, hit.kind, hit.distance)
    db.log_event(f"user:{owner}", "scan_hit", {"url": hit.source, "distance": hit.distance, "kind": hit.kind})
    if hit.kind == "possible":
        kb = InlineKeyboardMarkup([[Btn(tr(owner, "case_act"), callback_data=f"case:{case_id}:act"),
                                    Btn(tr(owner, "case_notmine"), callback_data=f"case:{case_id}:no")]])
        return await dm(ctx, owner, tr(owner, "case_possible", d=hit.distance, u=hit.source), reply_markup=kb, disable_web_page_preview=True)
    await act_on_case(ctx, case_id)


async def act_on_case(ctx, case_id):
    """Ladder: 1) delete it  2) warn the admins in the place  3) prepare a takedown report for her to confirm."""
    c = db.get_case(case_id)
    if not c or c["status"] in ("deleted", "dismissed", "sent"):
        return
    owner, url, key = c["owner"], c["url"], f"user:{c['owner']}"
    target = links.parse_tme_post(url)
    if target:
        chat, mid = target
        if await safe_delete(ctx.bot, chat, mid):
            db.set_case(case_id, "deleted")
            db.log_event(key, "case_deleted", {"url": url})
            return await dm(ctx, owner, tr(owner, "case_deleted", u=url), disable_web_page_preview=True)
        try:
            await ctx.bot.send_message(chat, both("case_warning_post"), reply_to_message_id=mid)
            db.set_case(case_id, "warned")
            db.log_event(key, "case_warned", {"url": url})
            await dm(ctx, owner, tr(owner, "case_warned", u=url), disable_web_page_preview=True)
            await send_admin_tip(ctx, owner)
            return await send_takedown_card(ctx, owner, [case_id])
        except Exception:
            pass
    db.set_case(case_id, "report_ready")
    db.log_event(key, "case_report", {"url": url})
    await dm(ctx, owner, tr(owner, "case_report", u=url), disable_web_page_preview=True)
    if target:                                           # a Telegram place: admins there can add the bot and let it delete
        await send_admin_tip(ctx, owner)
    await send_takedown_card(ctx, owner, [case_id])


async def send_admin_tip(ctx, owner):
    """She can't delete it herself: give her a ready message for the admins of that place (add the bot as admin -> it removes copies)."""
    bot = ctx.bot.username or "TilaBot"
    await dm(ctx, owner, tr(owner, "admin_tip", bot=bot))
    await dm(ctx, owner, both("admin_invite", bot=bot))


async def first_scan(ctx, cid, url):
    """Right after /watch: read the place once (joins a private one from its invite link) and tell her how it went."""
    mine = [(cid, h) for c, h in db.all_hashes() if c == cid]
    try:
        rep = await asyncio.to_thread(radar.default_scan, url, mine) if mine else None
    except scanner.ScanError as e:
        return await dm(ctx, cid, tr(cid, "watch_probe_err", u=url, e=str(e)))
    if rep is None:
        return
    db.mark_seen(rep.checked)
    for h in rep.hits[:5]:
        if db.alert_new(h.chat_id, h.image_url):
            await handle_hit(ctx, cid, h)
    await dm(ctx, cid, tr(cid, "watch_probe_ok", u=url, n=rep.images), disable_web_page_preview=True)


async def send_takedown_card(ctx, owner, case_ids):
    lang = L(owner)
    urls = [c["url"] for i in case_ids if (c := db.get_case(i))]
    subject, body = takedown.build_report(lang, urls)
    text = f"{T[lang]['tk_head']}\n\n{subject}\n\n{body}\n{T[lang]['tk_inapp']}"
    rows, first = [], case_ids[0]
    if takedown.smtp_configured():
        rows.append([Btn(T[lang]["tk_confirm"], callback_data=f"tk:{first}:send")])
    else:
        text += "\n\n" + T[lang]["tk_smtp_off"]
    if WEBAPP_URL:
        rows.append([Btn(T[lang]["tk_email"], url=takedown.reporter_url(WEBAPP_URL, takedown.TO_DEFAULT, subject, body))])
    rows.append([Btn(T[lang]["tk_skip"], callback_data=f"tk:{first}:skip")])
    await dm(ctx, owner, text, reply_markup=InlineKeyboardMarkup(rows), disable_web_page_preview=True)


async def takedown_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    cid, lang = update.effective_chat.id, L(update.effective_chat.id)
    cases = db.open_cases(cid)
    if cases:
        return await send_takedown_card(ctx, cid, [c["id"] for c in cases])
    await update.effective_message.reply_text(tr(cid, "tk_generic") + "\n\n" + kit.TAKEDOWN[lang] + "\n" + kit.POLICE_NOTE[lang])


async def radar_loop(app):
    await asyncio.sleep(60)
    while True:
        try:
            res = await asyncio.to_thread(radar.sweep, db)
            for owner, hit in res.hits[:20]:
                await handle_hit(app, owner, hit)
        except Exception:
            log.exception("radar sweep failed")
        await asyncio.sleep(max(RADAR_MINUTES, 1) * 60)


async def post_init(app):
    if RADAR_MINUTES > 0:
        app.bot_data["radar"] = asyncio.create_task(radar_loop(app))
        log.info("radar running every %d min", RADAR_MINUTES)


async def watch_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    cid = update.effective_chat.id
    if not ctx.args:
        return await update.message.reply_text(tr(cid, "watch_need_link"))
    try:
        kind, url = links.normalize_source(ctx.args[0])
    except ValueError:
        return await update.message.reply_text(tr(cid, "scan_unsupported"))
    if kind in ("invite", "private") and userbot.get() is None:
        return await update.message.reply_text(tr(cid, "watch_need_userbot", bot=ctx.bot.username or "TilaBot"))
    if db.count_sources_of(cid) >= MAX_WATCH:
        return await update.message.reply_text(tr(cid, "watch_limit"))
    db.add_source(url, cid)
    key = "watch_added_private" if kind in ("invite", "private") else "watch_added"
    await update.message.reply_text(tr(cid, key, u=url if kind != "invite" else "(private)", m=RADAR_MINUTES or "-"))
    if kind != "web" and any(c == cid for c, _ in db.all_hashes()):
        asyncio.create_task(first_scan(ctx, cid, url))


async def unwatch_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    cid = update.effective_chat.id
    try:
        _, url = links.normalize_source(ctx.args[0])
    except Exception:
        return await update.message.reply_text(tr(cid, "watch_need_link"))
    db.remove_source(url, cid)
    await update.message.reply_text(tr(cid, "watch_removed"))


async def sources_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    cid = update.effective_chat.id
    mine, shared = db.sources_of(cid), len(db.global_sources())
    text = tr(cid, "sources_head") + "\n" + ("\n".join(f"- {u}" for u in mine) if mine else tr(cid, "sources_none"))
    if shared:
        text += "\n" + tr(cid, "sources_shared", n=shared)
    await update.message.reply_text(text, disable_web_page_preview=True)


async def addsource_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid, cid = update.effective_user.id, update.effective_chat.id
    if uid not in ADMIN_IDS:
        return await update.message.reply_text(tr(cid, "not_admin", i=uid))
    try:
        kind, url = links.normalize_source(ctx.args[0])
    except Exception:
        return await update.message.reply_text(tr(cid, "scan_unsupported"))
    if kind in ("invite", "private") and userbot.get() is None:
        return await update.message.reply_text(tr(cid, "watch_need_userbot", bot=ctx.bot.username or "TilaBot"))
    db.add_source(url, 0)
    await update.message.reply_text(tr(cid, "source_global_added", u=url if kind != "invite" else "(private)"))


async def discover_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Admins: find PUBLIC channels/groups by keyword with Telegram's own search and add the best few to the shared watch list."""
    uid, cid = update.effective_user.id, update.effective_chat.id
    if uid not in ADMIN_IDS:
        return await update.message.reply_text(tr(cid, "not_admin", i=uid))
    if not ctx.args:
        return await update.message.reply_text(tr(cid, "discover_usage"))
    ub = userbot.get()
    if ub is None:
        return await update.message.reply_text(tr(cid, "discover_off"))
    try:
        found = await asyncio.to_thread(ub.discover, " ".join(ctx.args), 10)
    except Exception as e:
        return await update.message.reply_text(tr(cid, "scan_err", e=type(e).__name__))
    added = [u for u in found[:5] if db.add_source(u, 0)]
    await update.message.reply_text(tr(cid, "discover_done", n=len(found), a=len(added), lst="\n".join(f"- {u}" for u in found) or "-"),
                                    disable_web_page_preview=True)


async def scan_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """/scan -> sweep all watched places; /scan <link> -> check just that one link now."""
    cid = update.effective_chat.id
    if not ctx.args:
        return await sweep_cmd(update, ctx)
    mine = [h for c, h in db.all_hashes() if c == cid]
    if not mine:
        return await update.message.reply_text(tr(cid, "scan_need_photo"))
    try:
        kind, url = links.normalize_source(ctx.args[0])
    except ValueError:
        return await update.message.reply_text(tr(cid, "scan_unsupported"))
    if kind in ("invite", "private") and userbot.get() is None:
        return await update.message.reply_text(tr(cid, "watch_need_userbot", bot=ctx.bot.username or "TilaBot"))
    await update.message.reply_text(tr(cid, "scan_start"))
    try:
        rep = await asyncio.to_thread(radar.default_scan, url, [(cid, h) for h in mine])
    except scanner.ScanError as e:
        return await update.message.reply_text(tr(cid, "scan_err", e=str(e)))
    if rep.errors and rep.images == 0:
        return await update.message.reply_text(tr(cid, "scan_err", e=rep.errors[0].split(": ", 1)[-1]))
    db.log_event(f"user:{cid}", "scan_done", {"target": rep.target, "images": rep.images, "hits": len(rep.hits)})
    await update.message.reply_text(tr(cid, "scan_done", n=rep.images, p=rep.pages, h="" if rep.hits else tr(cid, "scan_nohit")))
    for h in rep.hits[:5]:
        await handle_hit(ctx, cid, h)


# ================================================================ threats / evidence
URL_RE = re.compile(r"^(https?://\S+|t\.me/\S+|@\w{4,})$", re.I)


async def private_text(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    cid, msg = update.effective_chat.id, update.message
    text, lang = (msg.text or "").strip(), L(cid)
    routes = [("btn_protect", lambda: photos_cmd(update, ctx)), ("btn_threat", lambda: msg.reply_text(tr(cid, "threat_prompt"))), ("btn_evidence", lambda: send_evidence(update, ctx)),
              ("btn_takedown", lambda: takedown_cmd(update, ctx)), ("btn_scan", lambda: sweep_cmd(update, ctx)),
              ("btn_help", lambda: msg.reply_text(tr(cid, "help_head") + "\n" + kit.referral_text(lang))),
              ("btn_safety", lambda: msg.reply_text(tr(cid, "safety"))), ("btn_settings", lambda: settings_cmd(update, ctx))]
    for key, fn in routes:
        if text in all_labels(key):
            return await fn()

    who = origin_name(msg)
    if URL_RE.match(text):
        db.log_event(f"user:{cid}", "link_added", {"url": text})
        return await msg.reply_text(tr(cid, "link_saved"))

    r = detector.analyze(text)
    if r.kind == "none":
        return await msg.reply_text(tr(cid, "short_hint") if len(text) <= 12 else tr(cid, "no_signal"), reply_markup=menu(cid))
    detail = {"kind": r.kind, "level": r.level, "categories": r.categories, "excerpt": text[:300]}
    if who:
        detail["forwarded_from"] = who
    db.log_event(f"user:{cid}", "threat_analyzed", detail)
    advice = {"extortion": kit.ADVICE[lang], "threat": T[lang]["advice_threat"], "abuse": T[lang]["advice_abuse"]}[r.kind]
    await msg.reply_text(tr(cid, "detected", kind=r.kind, level=r.level, hits=", ".join(r.hits[:5])) + "\n\n" + advice)


async def send_evidence(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    cid = update.effective_chat.id
    key = f"user:{cid}"
    pdf = evidence.build_pdf(f"T-{abs(cid) % 10**6:06d}", db.events(key), db.verify_chain(key))
    f = io.BytesIO(pdf)
    f.name = "tila-evidence.pdf"
    await update.effective_message.reply_document(f, caption=tr(cid, "evidence_caption"))


# ================================================================ buttons
async def on_callback(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    uid = q.from_user.id
    parts = q.data.split(":")
    kind = parts[0]
    if kind == "mode" and db.set_mode(uid, parts[1]):
        await q.answer(tr(uid, "mode_set", mode=T[L(uid)]["mode_names"][parts[1]]))
        return await q.edit_message_reply_markup(settings_kb(uid))
    if kind == "lang":
        db.set_lang(uid, "am" if L(uid) == "en" else "en")
        await q.answer()
        return await ctx.bot.send_message(uid, tr(uid, "lang_set"), reply_markup=menu(uid))
    if kind == "erase":
        await q.answer()
        return await forget_cmd(update, ctx)
    if kind == "fg":
        await q.answer()
        if parts[1] == "yes":
            db.delete_user_data(uid)
            return await ctx.bot.send_message(uid, tr(uid, "forgot"))
        return await ctx.bot.send_message(uid, tr(uid, "cancelled"))
    if kind == "ph":
        return await ph_callback(q, ctx, parts)
    if kind == "pf":
        return await pf_callback(q, ctx, int(parts[1]), parts[2])
    if kind == "case":
        return await case_callback(q, ctx, int(parts[1]), parts[2])
    if kind == "tk":
        return await tk_callback(q, ctx, int(parts[1]), parts[2])
    await q.answer()


async def pf_callback(q, ctx, pid, act):
    uid, p = q.from_user.id, db.get_pending(pid)
    if not p:
        return await q.answer()
    if uid != p["owner"]:
        return await q.answer(tr(uid, "pf_not_yours"))
    if p["status"] != "open":
        return await q.answer(tr(uid, "pf_gone"))
    await q.answer()
    g, key = p["group_title"], f"user:{uid}"
    try:
        await q.edit_message_reply_markup(None)
    except Exception:
        pass
    if act == "k":
        db.set_pending(pid, "kept")
        db.log_event(key, "photo_choice", {"group": g, "choice": "let it go"})
        return await ctx.bot.send_message(uid, tr(uid, "pf_done_keep"))
    if act == "d":
        if await safe_delete(ctx.bot, p["chat_id"], p["message_id"]):
            db.set_pending(pid, "deleted")
            db.log_event(key, "photo_choice", {"group": g, "choice": "deleted"})
            return await ctx.bot.send_message(uid, tr(uid, "pf_done_delete"))
        return await ctx.bot.send_message(uid, tr(uid, "pf_cant", g=g))
    try:                                                      # act == "h": hide only her face, repost
        data = await download(await ctx.bot.get_file(p["file_id"]))
        out = await asyncio.to_thread(faces.redact_for_owner, db, data, uid)
        if not out or not await safe_delete(ctx.bot, p["chat_id"], p["message_id"]):
            raise RuntimeError("cannot replace")
        buf = io.BytesIO(out)
        buf.name = "protected.jpg"
        await ctx.bot.send_photo(p["chat_id"], buf, caption=both("group_face_caption", name=p["poster"]))
        db.set_pending(pid, "hidden")
        db.log_event(key, "photo_choice", {"group": g, "choice": "face hidden"})
        await ctx.bot.send_message(uid, tr(uid, "pf_done_hide"))
    except Exception:
        await ctx.bot.send_message(uid, tr(uid, "pf_cant", g=g))


async def case_callback(q, ctx, case_id, act):
    uid, c = q.from_user.id, db.get_case(case_id)
    if not c or c["owner"] != uid:
        return await q.answer(tr(uid, "pf_not_yours"))
    await q.answer()
    try:
        await q.edit_message_reply_markup(None)
    except Exception:
        pass
    if act == "no":
        db.set_case(case_id, "dismissed")
        return await ctx.bot.send_message(uid, tr(uid, "case_dismissed"))
    await act_on_case(ctx, case_id)


async def tk_callback(q, ctx, case_id, act):
    uid, lang = q.from_user.id, L(q.from_user.id)
    c = db.get_case(case_id)
    if not c or c["owner"] != uid:
        return await q.answer(tr(uid, "pf_not_yours"))
    await q.answer()
    try:
        await q.edit_message_reply_markup(None)
    except Exception:
        pass
    if act == "skip":
        return await ctx.bot.send_message(uid, tr(uid, "tk_skipped"))
    cases = db.open_cases(uid) or [c]
    urls = [x["url"] for x in cases]
    subject, body = takedown.build_report(lang, urls)
    key = f"user:{uid}"
    try:
        pdf = evidence.build_pdf(f"T-{abs(uid) % 10**6:06d}", db.events(key), db.verify_chain(key))
        await asyncio.to_thread(takedown.send_email, subject, body, pdf)
    except Exception as e:
        return await ctx.bot.send_message(uid, tr(uid, "tk_fail", e=type(e).__name__))
    for x in cases:
        db.set_case(x["id"], "sent")
    db.log_event(key, "takedown_sent", {"to": takedown.TO_DEFAULT, "links": urls})
    await ctx.bot.send_message(uid, tr(uid, "tk_sent", to=takedown.TO_DEFAULT))


# ================================================================ groups
async def is_member(ctx, chat_id, user_id) -> bool:
    try:
        m = await ctx.bot.get_chat_member(chat_id, user_id)
        return m.status in ("member", "administrator", "creator", "owner")
    except Exception:
        return False


async def group_photo(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    msg, chat = update.effective_message, update.effective_chat
    if msg.photo:
        tg_file, file_id = await msg.photo[-1].get_file(), msg.photo[-1].file_id
    elif msg.document and (msg.document.mime_type or "").startswith("image/"):
        tg_file, file_id = await msg.document.get_file(), msg.document.file_id
    else:
        return
    data = await download(tg_file)
    user = msg.from_user
    poster_id = user.id if user else 0
    poster = user.full_name if user else (msg.sender_chat.title if msg.sender_chat else "a member")
    group = chat.title or str(chat.id)

    d = await asyncio.to_thread(policy.decide, db, data, poster_id, msg.caption or "", None, nsfw.detector())
    del data
    if d.possible_owner and d.action != "delete":
        db.log_event(f"user:{d.possible_owner}", "image_possible", {"group": group, "distance": d.distance})
        await dm(ctx, d.possible_owner, tr(d.possible_owner, "alert_possible", g=group))

    if d.action == "delete":
        if not await safe_delete(ctx.bot, chat.id, msg.message_id):
            return log.warning("Cannot delete - is the bot admin with 'Delete messages'?")
        await ctx.bot.send_message(chat.id, both("group_text_removed" if d.reason == "caption" else "group_removed"))
        for owner in d.owners:
            if d.reason == "hash":
                db.log_event(f"user:{owner}", "image_removed", {"group": group, "distance": d.owners[owner].get("distance")})
                await dm(ctx, owner, tr(owner, "alert_removed", g=group))
            else:
                db.log_event(f"user:{owner}", "explicit_removed", {"group": group, "poster": poster})
                await dm(ctx, owner, tr(owner, "alert_removed_explicit", g=group, poster=poster))
    elif d.action == "ask":
        for owner in d.owners:
            await ask_owner(ctx, owner, chat, msg, file_id, poster, group)


async def ask_owner(ctx, owner, chat, msg, file_id, poster, group):
    """A normal photo that looks like her, posted by someone else: she decides. Nothing is touched meanwhile."""
    if db.recent_pending(owner, chat.id) >= 3:           # a burst of photos must not flood her
        return
    pid = db.add_pending(owner, chat.id, msg.message_id, file_id, poster, group)
    member = await is_member(ctx, chat.id, owner)
    db.log_event(f"user:{owner}", "face_seen", {"group": group, "poster": poster, "member": member})
    kb = InlineKeyboardMarkup([[Btn(tr(owner, "pf_delete"), callback_data=f"pf:{pid}:d")],
                               [Btn(tr(owner, "pf_hide"), callback_data=f"pf:{pid}:h")],
                               [Btn(tr(owner, "pf_keep"), callback_data=f"pf:{pid}:k")]])
    if member:
        try:
            await ctx.bot.copy_message(owner, chat.id, msg.message_id, caption=tr(owner, "ask_member", poster=poster, g=group), reply_markup=kb)
            return
        except Exception:
            log.info("copy_message to %s failed", owner)
    db.set_pending(pid, "nonmember")                     # she isn't in that group: never show her its content
    await dm(ctx, owner, tr(owner, "ask_nonmember", g=group))


async def group_text(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    msg, chat = update.effective_message, update.effective_chat
    delete, r = check_group_text(msg.text or "")
    if not delete:
        return
    if not await safe_delete(ctx.bot, chat.id, msg.message_id):
        return log.warning("Cannot delete text - is the bot admin with 'Delete messages'?")
    db.log_event(f"group:{chat.id}", "group_text_removed", {"kind": r.kind, "level": r.level, "categories": r.categories})
    await ctx.bot.send_message(chat.id, both("group_text_removed"))


async def check_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    chat, user = update.effective_chat, update.effective_user
    try:
        if (await ctx.bot.get_chat_member(chat.id, user.id)).status not in ("administrator", "creator", "owner"):
            return await update.message.reply_text(both("check_admins"))
        me = await ctx.bot.get_chat_member(chat.id, ctx.bot.id)
        ok = me.status == "administrator" and getattr(me, "can_delete_messages", False)
    except Exception:
        ok = False
    await update.message.reply_text(both("check_ok" if ok else "check_no"))


async def joined(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    ev = update.my_chat_member
    if ev.chat.type in ("group", "supergroup") and ev.new_chat_member.status in ("member", "administrator"):
        await ctx.bot.send_message(ev.chat.id, both("group_joined"))


def main():
    if not TOKEN:
        raise SystemExit("Set BOT_TOKEN in .env (get it from @BotFather).")
    faces.get_engine()      # logs whether face protection is available on the server
    userbot.start_if_configured()     # optional user-account scanner (private channels, deep history)
    nsfw.detector()         # logs whether the explicit-image detector is on
    b = (Application.builder().token(TOKEN).post_init(post_init)
         .connect_timeout(30).read_timeout(30).write_timeout(30).pool_timeout(30)                      # slow / filtered networks: wait longer than the 5 s default
         .get_updates_connect_timeout(30).get_updates_read_timeout(40).get_updates_write_timeout(30).get_updates_pool_timeout(30))
    if PROXY:
        b = b.proxy(PROXY).get_updates_proxy(PROXY)
        log.info("using proxy for Telegram")
    app = b.build()
    private = filters.ChatType.PRIVATE
    groups = filters.ChatType.GROUPS | filters.ChatType.CHANNEL      # channel posts too: a channel admin can add Tila as admin
    app.add_handler(CommandHandler("start", start))
    for name, fn in [("help", help_cmd), ("photos", photos_cmd), ("lang", lang_cmd), ("forget", forget_cmd), ("evidence", send_evidence), ("settings", settings_cmd),
                     ("mode", settings_cmd), ("scan", scan_cmd), ("watch", watch_cmd), ("unwatch", unwatch_cmd), ("sources", sources_cmd),
                     ("addsource", addsource_cmd), ("discover", discover_cmd), ("whoami", whoami), ("addword", addword)]:
        app.add_handler(CommandHandler(name, fn, filters=private))
    app.add_handler(CommandHandler("check", check_cmd, filters=filters.ChatType.GROUPS))
    app.add_handler(CallbackQueryHandler(on_callback))
    app.add_handler(MessageHandler(filters.StatusUpdate.WEB_APP_DATA & private, got_webapp_data))
    app.add_handler(MessageHandler((filters.PHOTO | filters.Document.IMAGE) & private, private_photo))
    app.add_handler(MessageHandler((filters.VOICE | filters.VIDEO | filters.VIDEO_NOTE | filters.AUDIO | filters.ANIMATION) & private, private_media))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND & private, private_text))
    app.add_handler(MessageHandler((filters.PHOTO | filters.Document.IMAGE) & groups, group_photo))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND & groups, group_text))
    app.add_handler(ChatMemberHandler(joined, ChatMemberHandler.MY_CHAT_MEMBER))
    log.info("Tila is running...")
    app.run_polling(allowed_updates=Update.ALL_TYPES, bootstrap_retries=-1)      # keep retrying if Telegram is unreachable at start


if __name__ == "__main__":
    main()
