"""Action kit: advice, takedown request text, referral list (en + am)."""
import json
from pathlib import Path

REFERRALS = json.loads((Path(__file__).parent / "referrals.json").read_text(encoding="utf-8"))["items"]

ADVICE = {
    "en": (
        "This looks like blackmail. It is a crime, and it is not your fault.\n\n"
        "1. Do NOT pay. Payment rarely stops it; usually they ask for more.\n"
        "2. Do NOT delete the chat. It is your evidence. Send me links or screenshots' details and I will keep a record.\n"
        "3. Do not reply to threats. Block only AFTER you have saved the evidence.\n"
        "4. Lock your Telegram privacy: Settings > Privacy and Security > Phone Number > Nobody.\n"
        "5. You can report this to the police cybercrime unit and ask for legal aid. Tap 'Get help'.\n\n"
        "You are not alone. Do you feel safe right now? If you are thinking of hurting yourself, please call someone you trust or a local emergency number now."
    ),
    "am": (
        "ይህ ማስፈራራት (ብላክሜይል) ይመስላል። ይህ ወንጀል ነው፤ ጥፋቱ የአንቺ አይደለም።\n\n"
        "1. ገንዘብ አትክፈዪ። ክፍያ ማስፈራሪያውን አያቆመውም፤ ብዙ ጊዜ ተጨማሪ ይጠይቃሉ።\n"
        "2. ንግግሩን አትሰርዢ። ማስረጃሽ ነው። ሊንኮችን ላኪልኝ፤ መዝግቤ አስቀምጣለሁ።\n"
        "3. ለማስፈራሪያው መልስ አትስጪ። ማስረጃ ካስቀመጥሽ በኋላ ብቻ አግጂ (block)።\n"
        "4. የቴሌግራም ግላዊነትሽን ቆልፊ፦ Settings > Privacy and Security > Phone Number > Nobody።\n"
        "5. ለፖሊስ የሳይበር ወንጀል ክፍል ማመልከት እና የሕግ እርዳታ መጠየቅ ትችያለሽ። 'እርዳታ' ን ንኪ።\n\n"
        "ብቻሽን አይደለሽም። አሁን ደህና ነሽ? ራስሽን ለመጉዳት እያሰብሽ ከሆነ፣ ወዲያውኑ የምታምኚውን ሰው ወይም የአደጋ ጊዜ ቁጥር ደውዪ።"
    ),
}

TAKEDOWN = {
    "en": (
        "To: Telegram Abuse (use in-app Report, and abuse@telegram.org - VERIFY)\n\n"
        "Subject: Report of non-consensual intimate content / blackmail\n\n"
        "I am reporting content that shares or threatens to share my private images without my consent. "
        "This is image-based abuse and a violation of Telegram's Terms of Service.\n\n"
        "Link(s) to content/channel: [PASTE LINKS]\n"
        "Date/time first seen: [DATE TIME]\n"
        "I did not consent to this content being shared. Please remove it and restrict the account(s) responsible.\n"
        "Please do not forward the images. I can be reached via: [CONTACT]\n"
    ),
    "am": (
        "ለ፦ ቴሌግራም አቡዝ (በመተግበሪያው ውስጥ Report ይጠቀሙ፣ እና abuse@telegram.org - ያረጋግጡ)\n\n"
        "ርዕስ፦ ያለ ፈቃድ የተሰራጨ የግል ምስል / ማስፈራራት ሪፖርት\n\n"
        "ያለ ፈቃዴ የግል ምስሎቼን የሚያጋራ ወይም ለማጋራት የሚያስፈራራ ይዘት ሪፖርት አደርጋለሁ። "
        "ይህ በምስል ላይ የተመሠረተ ጥቃት ሲሆን የቴሌግራም የአገልግሎት ደንቦችን ይጥሳል።\n\n"
        "የይዘቱ/የቻናሉ ሊንክ፦ [ሊንክ ያስገቡ]\n"
        "መጀመሪያ ያየሁበት ቀን/ሰዓት፦ [ቀን ሰዓት]\n"
        "ይህ ይዘት እንዲሰራጭ አልፈቀድኩም። እባክዎ ያስወግዱት እና ተጠያቂውን አካውንት ይገድቡ።\n"
        "እባክዎ ምስሎቹን አያስተላልፉ። ማግኛዬ፦ [ማግኛ]\n"
    ),
}

POLICE_NOTE = {
    "en": "For the police cybercrime complaint: bring the evidence PDF, your phone with the original chat, and the account usernames/links. Do not delete anything.",
    "am": "ለፖሊስ የሳይበር ወንጀል ቅሬታ፦ የማስረጃውን PDF፣ ኦሪጅናል ውይይቱ ያለበትን ስልክ እና የአካውንቶቹን ስም/ሊንክ ይዘሽ ሂጂ። ምንም አትሰርዢ።",
}


def referral_text(lang="en"):
    lines = []
    for r in REFERRALS:
        name = r["name_am"] if lang == "am" else r["name_en"]
        phone = r["phone"] or "(number to be verified)"
        lines.append(f"- {name} [{r['type']}]: {phone}")
    return "\n".join(lines)
