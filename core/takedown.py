"""Takedown reports: text, evidence-attached email, and a link that opens the survivor's OWN email app (hosted report.html)."""
import base64
import json
import os
import smtplib
import time
from email.message import EmailMessage
from urllib.parse import quote

TO_DEFAULT = os.getenv("TAKEDOWN_TO", "abuse@telegram.org")   # VERIFY this address before demo day


def smtp_configured() -> bool:
    return all(os.getenv(k) for k in ("SMTP_HOST", "SMTP_USER", "SMTP_PASS"))


def build_report(lang: str, links: list, note: str = ""):
    when = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())
    lines = "\n".join(f"- {u}" for u in links) or "- [PASTE LINKS]"
    if lang == "am":
        subject = "ያለ ፈቃድ የተሰራጨ የግል ምስል - የማስወገድ ጥያቄ"
        body = (f"ሰላም የቴሌግራም አቡዝ ቡድን፣\n\nያለ ፈቃዴ የግል ምስሌ በሚከተሉት ቦታዎች ተሰራጭቷል (በምስል ላይ የተመሠረተ ጥቃት)፦\n{lines}\n\n"
                f"የተገኘበት ጊዜ፦ {when}\nይህ ይዘት እንዲሰራጭ አልፈቀድኩም። እባክዎ ያስወግዱት እና ተጠያቂውን አካውንት/ቻናል ይገድቡ። እባክዎ ምስሉን አያስተላልፉ።\n{note}\n")
    else:
        subject = "Report: non-consensual intimate image shared on Telegram"
        body = (f"Hello Telegram Abuse team,\n\nA private image of me was shared without my consent at:\n{lines}\n\n"
                f"First detected: {when}\nI did not consent to this content being shared. Please remove it and restrict the responsible account/channel. "
                f"Please do not forward the image.\n{note}\n")
    return subject, body


def reporter_url(base_url: str, to: str, subject: str, body: str) -> str:
    """HTTPS page (webapp/report.html) that opens the survivor's own mail app. Telegram buttons can't use mailto: directly."""
    payload = base64.urlsafe_b64encode(json.dumps({"t": to, "s": subject, "b": body[:1200]}, ensure_ascii=False).encode()).decode()
    return f"{base_url.rstrip('/')}/report.html#{payload}"


def send_email(subject: str, body: str, pdf: bytes = b"", to: str = "", reply_to: str = ""):
    msg = EmailMessage()
    msg["From"] = os.getenv("SMTP_FROM") or os.getenv("SMTP_USER")
    msg["To"] = to or TO_DEFAULT
    msg["Subject"] = subject
    if reply_to:
        msg["Reply-To"] = reply_to
    msg.set_content(body)
    if pdf:
        msg.add_attachment(pdf, maintype="application", subtype="pdf", filename="tila-evidence.pdf")
    host, port = os.environ["SMTP_HOST"], int(os.getenv("SMTP_PORT", "587"))
    cls = smtplib.SMTP_SSL if port == 465 else smtplib.SMTP
    with cls(host, port, timeout=20) as s:
        if port != 465:
            s.starttls()
        s.login(os.environ["SMTP_USER"], os.environ["SMTP_PASS"])
        s.send_message(msg)
