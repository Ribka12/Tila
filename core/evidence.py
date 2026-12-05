"""Evidence record PDF. Contains NO intimate images - only timestamps, links, hashes, summaries."""
import io
import os
import time
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors

FONT_CANDIDATES = [
    Path(__file__).parent.parent / "fonts" / "NotoSansEthiopic-Regular.ttf",
    Path("C:/Windows/Fonts/nyala.ttf"),
    Path("/usr/share/fonts/truetype/noto/NotoSansEthiopic-Regular.ttf"),
    Path("/Library/Fonts/Abyssinica SIL.ttf"),
]


def _font():
    for p in FONT_CANDIDATES:
        if p.exists():
            try:
                pdfmetrics.registerFont(TTFont("TilaFont", str(p)))
                return "TilaFont", True
            except Exception:
                pass
    return "Helvetica", False


def _safe(text, has_ethiopic):
    text = str(text)
    if has_ethiopic:
        return text
    return "".join(ch if ord(ch) < 0x250 else "?" for ch in text)


def _esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def summarize(ev):
    k, d = ev["kind"], ev["detail"]
    if k == "photo_protected":
        src = {"live": " taken with the live camera", "upload": " uploaded from the phone"}.get(d.get("source"), "")
        return f"Photo fingerprint registered{src} (16-char hash {d.get('hash_prefix','')}...). Photo not stored."
    if k == "threat_analyzed":
        return f"Threat message checked: {d.get('kind')} / {d.get('level')}; signals: {', '.join(d.get('categories', []))}. Excerpt: {d.get('excerpt','')}"
    if k == "link_added":
        return f"Link recorded: {d.get('url')}"
    if k == "image_removed":
        return f"Matching image removed in group '{d.get('group','?')}' (distance {d.get('distance')}/64)."
    if k == "image_possible":
        return f"Possible match flagged in group '{d.get('group','?')}' (distance {d.get('distance')}/64). Not deleted."
    if k == "photo_removed":
        return "A protected photo was removed by her (its fingerprint and face template were erased)."
    if k == "face_enrolled":
        return f"Face protection enabled ({d.get('templates')} template(s) stored; no selfie stored)."
    if k == "face_protected":
        return f"Her face was protected in group '{d.get('group','?')}' (mode: {d.get('mode')}, faces: {d.get('faces')})."
    if k == "scan_done":
        return f"Public scan of {d.get('target')}: {d.get('images')} images checked, {d.get('hits')} possible match(es)."
    if k == "scan_hit":
        return f"Possible copy found at {d.get('url')} ({d.get('kind')}, distance {d.get('distance')}/64)."
    if k == "face_seen":
        return f"A photo that looks like her was posted in '{d.get('group','?')}' by {d.get('poster','?')}; she was asked what to do."
    if k == "photo_choice":
        return f"Her decision about a photo in '{d.get('group','?')}': {d.get('choice')}."
    if k == "explicit_removed":
        return f"A sensitive photo showing her was removed automatically from '{d.get('group','?')}'."
    if k == "case_deleted":
        return f"Copy of her protected photo removed by Tila at {d.get('url')}."
    if k == "case_warned":
        return f"Copy found at {d.get('url')}; Tila could not delete it and posted a warning for the admins."
    if k == "case_report":
        return f"Copy found at {d.get('url')}; Tila could not act there, a takedown report was prepared."
    if k == "takedown_sent":
        return f"Takedown report sent to {d.get('to')} (links: {', '.join(d.get('links', []))})."
    return f"{k}: {d}"


def build_pdf(case_id: str, events: list, chain_ok: bool) -> bytes:
    font, eth = _font()
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=18*mm, rightMargin=18*mm, topMargin=16*mm, bottomMargin=16*mm,
                            title="Tila evidence record")
    h1 = ParagraphStyle("h1", fontName=font, fontSize=18, leading=22, spaceAfter=4)
    p = ParagraphStyle("p", fontName=font, fontSize=9.5, leading=13)
    small = ParagraphStyle("s", fontName=font, fontSize=8, leading=11, textColor=colors.HexColor("#555555"))
    story = [
        Paragraph("Tila - Evidence Record", h1),
        Paragraph(_esc(_safe(f"Case: {case_id}   Generated: {time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime())}", eth)), p),
        Paragraph(f"Log integrity check (hash chain): {'OK' if chain_ok else 'FAILED - entries were altered'}", p),
        Spacer(1, 6*mm),
    ]
    rows = [[Paragraph("Time (UTC)", p), Paragraph("Event", p)]]
    for ev in events:
        t = time.strftime("%Y-%m-%d %H:%M", time.gmtime(ev["ts"]))
        rows.append([Paragraph(t, p), Paragraph(_esc(_safe(summarize(ev), eth)), p)])
    if len(rows) == 1:
        rows.append([Paragraph("-", p), Paragraph("No events recorded yet.", p)])
    tbl = Table(rows, colWidths=[32*mm, 142*mm], repeatRows=1)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eadfe9")),
        ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#bbbbbb")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story += [tbl, Spacer(1, 8*mm), Paragraph(
        "This record was generated by Tila, a prototype evidence-preservation aid. It stores timestamps, links and summaries only - "
        "no intimate images. It is intended to help you report to the police and to platforms. It is not a certified or court-ready document; "
        "whether it is admissible depends on Ethiopian law and the court. Keep your original chats and screenshots too.", small)]
    doc.build(story)
    return buf.getvalue()
