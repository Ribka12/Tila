# Tila (ጥላ, "shelter") - women's safety on Telegram

**Hackathon Track 3: protecting women online.** Tila helps women in Ethiopia (Amharic / English) against image-based abuse:
private photos leaked or threatened, sextortion/blackmail, and harassment. It is built around one rule: **the woman decides**.

## What a woman can do
| Button | What happens |
|---|---|
| 🛡 **Protect my photos & face** | She sends a photo in the chat (up to **5 per person**). In one step Tila reads it **in memory**, saves a 16-character fingerprint **and** a face template (128 numbers) when exactly one clear face is found, then **deletes her photo from the chat**; the photo itself is never stored. More than one person in the photo -> not saved, she is asked for another. No face (e.g. a private photo without a face) -> the fingerprint is still saved. The same screen (`/photos`) lists her photos and lets her **remove** any of them or **add** more (different looks: with / without makeup, glasses, headscarf, other light). |
| 🔎 **Search for my photos** | Tila sweeps the places on her watch-list (public channels, **private channels via invite link**, web pages) and keeps watching (`RADAR_MINUTES`). On a match: **delete it if Tila is admin there -> else warn the admins + give her a ready "please add the bot as admin" message -> else a takedown report she confirms**. Also links StopNCII + reverse image search. Mirrored copies are caught too. |
| 🆘 **I'm being threatened** | Paste the message: Amharic/Finglish/English blackmail, abuse and violence detection, calm step-by-step advice. |
| 📄 **My evidence** / 📨 **Report & takedown** | Hash-chained, timestamped PDF (no images) + ready reports. |
| 🧰 **Safety tips**, ☎️ **Get help**, ⚙️ **Settings** | Telegram lock-down, organisations, language / face style / erase everything. |

## How Tila tells "normal" from "not normal" (groups AND channels where Tila is admin)
| What is posted | Tila's action |
|---|---|
| **She herself** posts anything | nothing |
| A copy of a photo she **protected** (also mirrored) | **deletes it**, tells her, logs evidence |
| A photo with her face that is **explicit** and the face match is **strong** (`FACE_STRICT`) | **deletes it automatically**, tells her |
| Explicit but only a **weak** face match | deletes nothing; **asks her** |
| A **normal** photo that looks like her | **touches nothing**; sends her the photo (only if she is a member) with 🗑 Delete / 🙈 Hide my face / 👍 Let it go |
| Abusive / blackmail / threatening message or caption | deletes it |
| A near-match photo (11-14 bits off) | tells her, never deletes |
Explicit detection needs `pip install nudenet` (on by default once installed). Without it Tila asks her about every face match instead.
**Recognising her in different conditions:** every face found in a group photo is compared in 3 renderings (as is, lighting evened out, mirrored) against **all** of her saved looks; the best score counts. Registering 2-3 looks (with / without makeup, etc.) is the biggest gain. It is not magic: tune `FACE_THRESHOLD` with real teammates.

## Where Tila can look (and what it cannot)
1. **Public Telegram channels/groups**: always (web preview), and much deeper with the user-account scanner.
2. **Private channels/groups**: only with the **user-account scanner** and an **invite link** that the survivor (`/watch t.me/+...`) or an admin (`/addsource`) supplies. The scanner account joins and only **reads** (never posts); a channel with "approve new members" needs an admin to approve it first. Telegram offers **no way to list private channels**, so "all private channels" is impossible by design.
3. **Channels/groups where an admin adds Tila as ADMIN with "Delete messages"**: new posts are checked live and bad ones deleted; leaked old posts found by the scanner are deleted by the bot. When Tila can't delete, it gives the survivor a ready message to forward to the admins.
4. `/discover <keyword>` (admins): Telegram's own search for public channels by name; adds up to 5 to the shared watch-list.
5. Instagram / Facebook / TikTok: not reachable (login-walled). StopNCII + reverse image search are linked.

## Setup
```bash
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
python download_models.py                             # 2 face models -> models/ AND webapp/models/ (~37 MB)
cp .env.example .env                                  # fill BOT_TOKEN, WEBAPP_URL, ADMIN_IDS (send /whoami to get your id)
python -m unittest discover -s tests -t . -v         # 55 tests (needs node for the JS parity tests)
python bot.py
```
1. The Mini App is **no longer used for protecting photos** (face detection now runs on the server, which is far more reliable). Keep `webapp/report.html` on Netlify only if you want the "open my email app" takedown button (`WEBAPP_URL`).
2. BotFather `/setcommands`:
```
start - Open Tila
photos - My protected photos (add / remove)
help - What I can do
watch - Watch a channel (public or private invite link) or page
unwatch - Stop watching
sources - Places I watch
scan - Search now
settings - Language, face style, erase data
evidence - My evidence PDF
lang - English / አማርኛ
forget - Erase my data
```
3. Groups/channels: add the bot as admin with "Delete messages"; in groups type `/check`.
4. **Private-channel scanner (optional):** `pip install telethon`, get `api_id/api_hash` at my.telegram.org with a **dedicated** phone number, run `python login_userbot.py`, paste the 3 lines into `.env`, restart. Name the account clearly ("Tila safety scanner").

## Demo (4 minutes, fictional / consenting teammates only)
1. **Story** (30 s): "Selam" is being blackmailed over a private photo. She has minutes, not days.
2. Mini App: **upload** a test photo of a teammate (only her in it), then show the **live camera** too. Try a photo with two people: it asks again. Say: *nothing was uploaded.*
3. Make a public test channel, post the test photo from a teammate's account, `/watch t.me/yourchannel`, press 🔎:
   a) bot not admin there -> it can't delete or warn -> **takedown report appears, she confirms / opens email**;
   b) make the bot admin of the channel, post again -> **it deletes**.
4. Test group: teammate posts a normal photo with her face -> **she gets asked** -> "Hide my face". She posts herself -> nothing happens. Teammate posts the protected photo -> **deleted automatically**.
5. Paste an Amharic threat -> advice + detected words. Open the evidence PDF.
6. Close with the honest limits below.

## User-side audit: problems found and fixed
Photos sent into the bot chat are deleted and explained (they must never leave the phone) - face protection was merged into "Protect" with an explicit tick-box (no selfie flow) - default language follows her Telegram language, toggle in Settings - erase now asks for confirmation - short greetings no longer get "no clear patterns" - voice notes/videos get instructions instead of silence - forwarded threats record who the message came from - photo counter (n/5) and clear face-limit message - burst limiter and non-member protection (above) - `/check` + a clear welcome for group admins, so a bot that isn't admin is noticed - takedown is never sent without her pressing Confirm; Telegram buttons can't open `mailto:`, so a hosted page opens her mail app - unreadable images (HEIC) get a clear message; the Mini App has a debug mode in a normal browser - the radar re-checks old images when she protects a new photo and never alerts twice for the same image - safety tips include "someone else uses my phone".
**Still open:** she must press Start once before Tila can message her (the Mini App button needs it anyway); if she blocks the bot nothing can reach her; first face protection downloads ~50 MB (Wi-Fi); the first sweep needs a watch-list (Tila ships none: add yours with `/watch` / `/addsource`).

## Honest limits - say these to the judges
**v5 change:** photos are sent to the bot in the private chat and processed in memory by the server's YuNet + SFace (the browser-side MediaPipe/ONNX pipeline kept failing on phones). Trade-off to say honestly: the photo passes through Telegram and the bot's memory for a moment before it is deleted from the chat; only the fingerprint and 128 face numbers are kept. Tested with the real models: same person in a different light/crop/mirror scored 0.91 against a 0.363 threshold, a different person 0.19.
**Tested here:** hashing and the phone/server hash parity, the detector (EN/AM/Finglish incl. spelling variants), the decision rules, radar de-duplication, the scanner against a fake Telegram channel, takedown email (fake SMTP), the phone's face alignment against OpenCV, all bot handlers against a stand-in Telegram. 44 tests.
**NOT tested (no internet/real accounts in the build sandbox) - test these first:**
- the **user-account scanner against real Telegram** (joining a private test channel from its invite link, reading history, flood limits); the **channel-post handler** (bot as channel admin); the **live camera** inside Telegram on real phones (it falls back to the phone's camera app if refused); face matching with/without makeup;
- the real face models (server YuNet/SFace) and the in-browser pipeline (MediaPipe + onnxruntime-web from jsDelivr); phone templates and server templates come from different landmark detectors, so **tune `FACE_THRESHOLD` with real teammates**;
- NudeNet explicit detection (AGPL licence - check; `pip install nudenet`); real Telegram behaviour: `copy_message`, delete rights, posting a warning in a channel;
- SMTP sending; Telegram support's real address (`TAKEDOWN_TO`, verify it) and whether they act on emailed reports.
**Scanner account:** automated user accounts can be limited by Telegram (joining many places is the usual trigger); use a dedicated number, keep joins few. It only joins links a survivor/admin supplied. Reading a private place you were invited into still touches third parties' content: it is compared in memory against the requester's own fingerprints only and nothing is kept; say this to the judges.
**By design:** Tila **cannot crawl "the internet"** or log in to Instagram/Facebook/TikTok (no public search API, login-walled, against their rules); it watches public Telegram channels (`t.me/s/...`) and public web pages you list, and points to **StopNCII** (free, 18+, partners include Facebook, Instagram, TikTok, Reddit, Snap, Bing; not Telegram) and reverse image search. Private chats can't be read. Private groups/channels only via invite link + scanner account, or when the bot is admin there. Under-18s should use NCMEC's Take It Down instead of StopNCII.
- A bot can only delete/post where it is admin/member; otherwise it falls back to the report. Telegram has no API for reports: email is the only route.
- Exact/near-exact copies (see hash table in the previous README: resize/JPEG/5% crop yes; heavy crop, mirror, deepfake no). Face matching is less reliable in bad light and can be less accurate for some skin tones.
- **Nobody verifies that the person registering a photo/face is that woman.** Roadmap: liveness/ID check. Face matching across the open web is **deliberately not built** (stalking risk).
- Amharic text/lexicon written without a native speaker: **needs review**. `core/referrals.json` has no phone numbers: verify and add.
- Biometric data (face templates) is stored: get consent wording and Ethiopian data-protection rules checked; `/forget` erases it.

## Layout
`bot.py` | `core/policy.py` group rules | `core/faces.py` | `core/nsfw.py` | `core/radar.py` + `scanner.py` | `core/takedown.py` + `links.py` |
`core/detector.py` + `lexicon.json` | `core/db.py` | `core/i18n.py` | `core/evidence.py` | `core/kit.py` + `referrals.json` |
`webapp/index.html` Mini App, `facemath.js`, `report.html` | `tests/`
