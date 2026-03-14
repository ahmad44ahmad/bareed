"""Arabic text normalization — ported from Basira's normalizeArabic()."""

import re

# Tashkeel (diacritics) range: U+064B-U+065F and U+0670
_TASHKEEL = re.compile(r'[\u064B-\u065F\u0670]')

# Alef variants → bare alef
_ALEF = re.compile(r'[إأآٱ]')

# Alef maksura → ya
_YA = re.compile(r'ى')

# Ta marbuta → ha
_TA_MARBUTA = re.compile(r'ة')


def normalize_arabic(text: str) -> str:
    """Normalize Arabic text for search: strip tashkeel, unify alef/ya/ta-marbuta."""
    if not text:
        return ""
    text = _TASHKEEL.sub('', text)
    text = _ALEF.sub('ا', text)
    text = _YA.sub('ي', text)
    text = _TA_MARBUTA.sub('ه', text)
    return text.lower()
