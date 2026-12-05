"""Amharic / Finglish detector: verb forms, plurals, and false-positive guards."""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from core import detector
from core.guard import check_group_text


def lv(t):
    r = detector.analyze(t)
    return r.kind, r.level


class Extortion(unittest.TestCase):
    def test_leak_verb_forms(self):
        for t in ["ፎቶሽን እለቃለሁ", "ፎቶሽን እለቀዋለሁ", "ፎቶሽን እለቅቀዋለሁ", "ቪዲዮሽን ልለቀው", "ፎቶሽን ኢንስታግራም ላይ እለጥፋለሁ",
                  "ፎቶሽን አሰራጫለሁ", "ፎቶሽን አሰራጨዋለሁ"]:
            self.assertEqual(lv(t)[0], "extortion", t)

    def test_with_money_is_high(self):
        for t in ["ፎቶዎችሽን ለሁሉም እለቃለሁ ብር ክፈይ",
                  "ብር ካልላክሽ ራቁትሽን ፎቶ ለቤተሰብሽ እልካለሁ",
                  "ብር ካልሰጠሽ ፎቶሽን እለጥፈዋለሁ",
                  "ካልከፈልሽ ፎቶሽን እለጥፋለሁ"]:
            self.assertEqual(lv(t), ("extortion", "high"), t)
            self.assertTrue(check_group_text(t)[0], t)          # groups delete it

    def test_english_still_works(self):
        self.assertEqual(lv("i will leak your nudes pay me"), ("extortion", "high"))


class Threats(unittest.TestCase):
    def test_violence_forms(self):
        for t in ["ልገድልሽ ነው", "እገድልሻለሁ", "እገድልሻለው", "ልደፍርሽ", "ልመታሽ ነው", "አሲድ እደፋብሻለሁ"]:
            self.assertEqual(lv(t), ("threat", "high"), t)


class Insults(unittest.TestCase):
    def test_strong_and_plural(self):
        for t in ["ሸርሙጣ", "አንቺ ሸርሙጣ ነሽ", "ሸርሙጦች", "ሸርሙጣዋ", "ጋለሞቶች", "አንቺ ሴሰኛ"]:
            self.assertEqual(lv(t), ("abuse", "high"), t)

    def test_mild(self):
        self.assertEqual(lv("አንቺ ደደብ ነሽ"), ("abuse", "medium"))
        self.assertEqual(lv("ደደብ ቆሻሻ"), ("abuse", "high"))


class NoFalseAlarm(unittest.TestCase):
    def test_normal_sentences(self):
        for t in ["ከስራ እለቃለሁ", "ብር ካልተከፈለኝ ከስራ እለቃለሁ", "ነገ ብር እልካለሁ", "ብር ላኪልኝ", "ብርሃን",
                  "ደህና አደርሽ እንዴት ነሽ", "ቡና እንጠጣ"]:
            self.assertEqual(lv(t)[1], "none", t)
            self.assertFalse(check_group_text(t)[0], t)

    def test_hits_are_words_not_regex(self):
        r = detector.analyze("ፎቶሽን እለጥፋለሁ")
        self.assertTrue(r.hits and all("[" not in h and "{" not in h for h in r.hits))


class AdminRegex(unittest.TestCase):
    def test_add_regex_rejects_bad_pattern(self):
        self.assertFalse(detector.add_regex("threat_leak", "([unclosed"))
        self.assertFalse(detector.add_regex("nonsense", "abc"))


if __name__ == "__main__":
    unittest.main()
