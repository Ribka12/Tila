"""One-time login for the optional user-account scanner.   pip install telethon   then   python login_userbot.py
Get api_id / api_hash at https://my.telegram.org (API development tools) with the DEDICATED scanner phone number.
Prints TG_API_ID / TG_API_HASH / TG_SESSION lines to paste into .env. KEEP THE SESSION SECRET: it is a full login to that account."""
from telethon.sync import TelegramClient
from telethon.sessions import StringSession

api_id = int(input("api_id: ").strip())
api_hash = input("api_hash: ").strip()
with TelegramClient(StringSession(), api_id, api_hash) as client:       # asks for phone, code, 2FA password
    print("\n--- paste into .env (never share, never commit) ---")
    print(f"TG_API_ID={api_id}\nTG_API_HASH={api_hash}\nTG_SESSION={client.session.save()}")
