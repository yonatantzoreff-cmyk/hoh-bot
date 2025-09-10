from __future__ import annotations
import regex as re
from datetime import datetime

HE_NUMS = {
    'אחת': 1, 'שתיים': 2, 'שניים': 2, 'שתים': 2, 'שתיי': 2, 'שלוש': 3, 'ארבע': 4, 'חמש': 5, 'חמישה': 5,
    'שש': 6, 'שבע': 7, 'שמונה': 8, 'תשע': 9, 'עשר': 10, 'אחת עשרה': 11, 'אחת־עשרה': 11, 'אחד עשרה': 11,
    'שניים עשרה': 12, 'שתים עשרה': 12, 'שתים־עשרה': 12, 'שתים עשרה': 12
}

WORDS_HALF = r"(?:וחצי| חצי)"
WORDS_QUARTER = r"(?:רבע| ורבע)"
WORDS_TO = r"(?:רבע ל|חסר רבע ל|בעוד רבע)"
AM_HINTS = r"(?:בבוקר|am|לפנות בוקר)"
PM_HINTS = r"(?:בערב|אחר הצהריים|צהריים|בלילה|pm|בער)"

TIME_DIGIT = re.compile(r"\b(\d{1,2}):(\d{2})\b")
HOUR_ONLY = re.compile(r"\b(\d{1,2})\b")

QUARTER_TO = re.compile(rf"{WORDS_TO} (\d{{1,2}}|{'|'.join(map(re.escape, HE_NUMS))})")
QUARTER_PAST = re.compile(rf"{WORDS_QUARTER} (\d{{1,2}}|{'|'.join(map(re.escape, HE_NUMS))})")
HALF_PAST = re.compile(rf"(\d{{1,2}}|{'|'.join(map(re.escape, HE_NUMS))}) {WORDS_HALF}")

HE_WORD_HOUR = re.compile(rf"\b({'|'.join(map(re.escape, HE_NUMS))})\b")

def he_word_to_hour(tok: str) -> int | None:
    return HE_NUMS.get(tok.strip())

def infer_ampm(base_show_dt: datetime, hour24: int, has_am_hint: bool, has_pm_hint: bool) -> int:
    if has_am_hint and has_pm_hint:
        has_am_hint = False
    if has_am_hint:
        return hour24 if hour24 < 12 else hour24 - 12
    if has_pm_hint:
        return hour24 if hour24 >= 12 else hour24 + 12

    cand = []
    for h in (hour24 if hour24 >= 12 else hour24 + 12,  # PM
               hour24 if hour24 < 12 else hour24 - 12): # AM
        cand_dt = base_show_dt.replace(hour=h % 24, minute=0)
        delta = (base_show_dt - cand_dt).total_seconds() / 3600.0
        if 0 <= delta <= 14:
            cand.append((delta, h))
    if cand:
        return min(cand)[1]
    return hour24 if base_show_dt.hour >= 17 else (hour24 if hour24 < 12 else hour24 - 12)

def parse_best_time(text: str, show_dt: datetime) -> tuple[str | None, float]:
    t = text.strip().lower()
    has_am = bool(re.search(AM_HINTS, t))
    has_pm = bool(re.search(PM_HINTS, t))

    m = TIME_DIGIT.search(t)
    if m:
        hh, mm = int(m.group(1)), int(m.group(2))
        if 0 <= hh <= 23 and 0 <= mm <= 59:
            if hh <= 2 and not (has_am or has_pm):
                cand = infer_ampm(show_dt, hh, has_am, has_pm)
                return f"{cand:02d}:{mm:02d}", 0.75
            return f"{hh:02d}:{mm:02d}", 0.95

    mqto = QUARTER_TO.search(t)
    if mqto:
        h_raw = mqto.group(1)
        h = int(h_raw) if h_raw.isdigit() else he_word_to_hour(h_raw) or 0
        h = (h - 1) % 24
        h = infer_ampm(show_dt, h, has_am, has_pm)
        return f"{h:02d}:45", 0.7

    mqp = QUARTER_PAST.search(t)
    if mqp:
        h_raw = mqp.group(1)
        h = int(h_raw) if h_raw.isdigit() else he_word_to_hour(h_raw) or 0
        h = infer_ampm(show_dt, h, has_am, has_pm)
        return f"{h:02d}:15", 0.7

    mhp = HALF_PAST.search(t)
    if mhp:
        h_raw = mhp.group(1)
        h = int(h_raw) if h_raw.isdigit() else he_word_to_hour(h_raw) or 0
        h = infer_ampm(show_dt, h, has_am, has_pm)
        return f"{h:02d}:30", 0.7

    all_words = list(HE_WORD_HOUR.finditer(t))
    if all_words:
        h = he_word_to_hour(all_words[-1].group(1))
        if h is not None:
            h24 = infer_ampm(show_dt, h % 12, has_am, has_pm)
            return f"{h24:02d}:00", 0.6

    all_digits = [int(x.group(1)) for x in HOUR_ONLY.finditer(t)]
    all_digits = [x for x in all_digits if 0 <= x <= 23]
    if all_digits:
        h = all_digits[-1]
        h24 = infer_ampm(show_dt, h % 24, has_am, has_pm)
        return f"{h24:02d}:00", 0.55

    return None, 0.0
