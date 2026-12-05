"""Rule-based Amharic / Finglish / English extortion, threat and abuse detector (prototype).

It flags PATTERNS, it does not understand language. What makes it more tolerant than plain substring search:
 - Ethiopic homophone folding (ሐ/ኀ->ሀ, ሠ->ሰ, ዐ->አ, ፀ->ጸ) so spelling variants match
 - Latin clean-up: repeated letters (sluuut), leetspeak inside words (b1tch, sl@t), spaced letters (s l u t)
 - word-boundary rules so short words don't fire inside other words (ብር vs ብርሃን, "ass" vs "class")
 - scoring by combination: a threat to leak + (money | family | deadline) is high; money alone never is
Admins can extend it live with add_word() / the /addword bot command.
"""
import json
import os
import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).parent
LEX_PATH = HERE / "lexicon.json"
CUSTOM_PATH = Path(os.getenv("LEXICON_CUSTOM", HERE / "lexicon_custom.json"))
CATEGORIES = ["threat_leak", "money", "family", "intimate", "deadline_regex",
              "abuse_strong", "abuse_mild", "violence_threat"]
PHONE_RE = re.compile(r"(?:\+?251|0)[79]\d{8}")

# ---- Ethiopic homophone folding
_FOLD = {}
for _i in range(8):
    _FOLD[0x1210 + _i] = 0x1200 + _i   # ሐ -> ሀ
    _FOLD[0x1280 + _i] = 0x1200 + _i   # ኀ -> ሀ
    _FOLD[0x1220 + _i] = 0x1230 + _i   # ሠ -> ሰ
    _FOLD[0x12D0 + _i] = 0x12A0 + _i   # ዐ -> አ
    _FOLD[0x1340 + _i] = 0x1338 + _i   # ፀ -> ጸ

_LEET = {"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t", "@": "a", "$": "s"}
_LEET_RE = re.compile(r"(?<=[a-z])[0-9@$](?=[a-z])")
_SPACED_RE = re.compile(r"(?<![a-z])(?:[a-z][\s.\-_*]){3,}[a-z](?![a-z])")
_ETHIOPIC = re.compile(r"[\u1200-\u137f]")
# Words that show a sentence is about a photo / video. Used as {MEDIA} inside "_rx" patterns so that
# verbs with a normal meaning too (እለቃለሁ = "I will leak" OR "I will quit") only count next to a media word.
MEDIA = "(?:ፎቶ|ቪዲዮ|ምስል|ራቁት|ሚስጥር|ሚስጢር|photo|pic|video|nude)"
_NOT_MID = r"(?<![\u1200-\u137fa-z0-9])"          # a pattern may not start in the middle of a word


def fold_ethiopic(s: str) -> str:
    return s.translate(_FOLD)


def normalize(text: str) -> str:
    t = unicodedata.normalize("NFKC", text).lower()
    t = re.sub(r"[\u200b\u200c\u200d\ufeff]", "", t)
    for ch in "።፣፤፡፥፦":
        t = t.replace(ch, " ")
    t = fold_ethiopic(t)
    t = _LEET_RE.sub(lambda m: _LEET[m.group(0)], t)
    t = _SPACED_RE.sub(lambda m: re.sub(r"[\s.\-_*]", "", m.group(0)), t)
    t = re.sub(r"([a-z])\1+", r"\1", t)           # sluuut -> slut (lexicon gets the same treatment)
    return re.sub(r"\s+", " ", t).strip()


def _compile(entry: str):
    n = normalize(entry)
    if not n:
        return None
    if _ETHIOPIC.search(n):
        pat = re.escape(n)
        if len(n) <= 2:                                    # short Amharic words: whole word only
            pat = r"(?<![\u1200-\u137f])" + pat + r"(?![\u1200-\u137f])"
    else:
        pat = r"(?<![a-z0-9])" + re.escape(n)
        if len(n) <= 4:
            pat += r"(?![a-z0-9])"
    return re.compile(pat)


_PATTERNS = {}


def reload():
    lex = json.loads(LEX_PATH.read_text(encoding="utf-8"))
    if CUSTOM_PATH.exists():
        try:
            for k, v in json.loads(CUSTOM_PATH.read_text(encoding="utf-8")).items():
                lex.setdefault(k, []).extend(v)
        except Exception:
            pass
    _PATTERNS.clear()
    for cat in CATEGORIES:
        items = []
        for raw in lex.get(cat, []):
            if cat == "deadline_regex":
                items.append((raw, re.compile(fold_ethiopic(raw)), False))
            else:
                p = _compile(raw)
                if p:
                    items.append((raw, p, False))
        # "<category>_rx": regex entries. They catch verb forms / plurals that a fixed word list cannot.
        # Write them in normal Amharic; they are folded like the text. {MEDIA} is replaced by MEDIA above.
        if cat != "deadline_regex":
            for raw in lex.get(cat + "_rx", []):
                try:
                    pat = fold_ethiopic(raw.replace("{MEDIA}", MEDIA)).lower()
                    items.append((raw, re.compile(_NOT_MID + "(?:" + pat + ")"), True))
                except re.error:
                    pass                                   # a bad custom regex must never crash the bot
        _PATTERNS[cat] = items


def add_word(category: str, word: str) -> bool:
    if category not in CATEGORIES or category == "deadline_regex" or not word.strip():
        return False
    data = {}
    if CUSTOM_PATH.exists():
        data = json.loads(CUSTOM_PATH.read_text(encoding="utf-8"))
    data.setdefault(category, [])
    if word not in data[category]:
        data[category].append(word)
    CUSTOM_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    reload()
    return True


def add_regex(category: str, pattern: str) -> bool:
    """Admins: add a regex entry (e.g. a verb stem). Returns False if the category or regex is invalid."""
    if category not in CATEGORIES or category == "deadline_regex" or not pattern.strip():
        return False
    try:
        re.compile(pattern.replace("{MEDIA}", MEDIA))
    except re.error:
        return False
    data = {}
    if CUSTOM_PATH.exists():
        data = json.loads(CUSTOM_PATH.read_text(encoding="utf-8"))
    data.setdefault(category + "_rx", [])
    if pattern not in data[category + "_rx"]:
        data[category + "_rx"].append(pattern)
    CUSTOM_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    reload()
    return True


reload()


@dataclass
class Result:
    kind: str = "none"          # none | extortion | threat | abuse
    level: str = "none"         # none | medium | high
    categories: list = field(default_factory=list)
    hits: list = field(default_factory=list)
    phone_numbers: list = field(default_factory=list)


def _matches(t: str, cat: str) -> list:
    out = []
    for raw, p, is_rx in _PATTERNS[cat]:
        m = p.search(t)
        if m:
            out.append(m.group(0).strip()[:40] if is_rx else raw)   # show the user the words found, not the regex
    return out


def analyze(text: str) -> Result:
    t = normalize(text)
    compact = re.sub(r"[\s\-().]", "", t)
    cats = {c: _matches(t, c) for c in CATEGORIES}
    cats["deadline"] = cats.pop("deadline_regex")
    phones = [m.group(0) for m in PHONE_RE.finditer(compact)]
    if phones:
        cats["doxxing"] = phones
    r = Result(phone_numbers=phones)
    r.categories = [c for c, v in cats.items() if v]
    hits = []
    for c in r.categories:
        if c != "doxxing":
            for h in cats[c]:
                if h not in hits:
                    hits.append(h)
    r.hits = [h for h in hits if not any(h != o and h in o for o in hits)]     # no duplicates / no fragments of a longer hit

    leak = bool(cats["threat_leak"])
    support = sum(bool(cats[c]) for c in ("money", "family", "deadline"))
    if leak and (support >= 1 or cats.get("doxxing")):
        r.kind, r.level = "extortion", "high"
    elif leak:
        r.kind, r.level = "extortion", "medium"
    elif cats["violence_threat"]:
        r.kind, r.level = "threat", "high"
    elif support == 3 or (cats["intimate"] and cats["money"]):
        r.kind, r.level = "extortion", "medium"
    elif cats["abuse_strong"]:
        r.kind, r.level = "abuse", "high"
    elif cats["abuse_mild"]:
        r.kind = "abuse"
        r.level = "high" if len(cats["abuse_mild"]) >= 2 else "medium"
    elif cats.get("doxxing") and (cats["money"] or cats["deadline"]):
        r.kind, r.level = "extortion", "medium"
    return r
