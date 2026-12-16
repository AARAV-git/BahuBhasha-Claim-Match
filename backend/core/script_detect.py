"""Unicode-range script detection and IN22-Gen language metadata (no AI model)."""

from typing import TypedDict


class LanguageInfo(TypedDict):
    code: str
    name: str
    native_name: str
    script: str
    script_name: str


# All 23 languages in IN22-Gen (22 scheduled Indian languages + English)
LANGUAGES: list[LanguageInfo] = [
    {"code": "asm", "name": "Assamese", "native_name": "অসমীয়া", "script": "Beng", "script_name": "Bengali-Assamese"},
    {"code": "ben", "name": "Bengali", "native_name": "বাংলা", "script": "Beng", "script_name": "Bengali-Assamese"},
    {"code": "brx", "name": "Bodo", "native_name": "बर'", "script": "Deva", "script_name": "Devanagari"},
    {"code": "doi", "name": "Dogri", "native_name": "डोगरी", "script": "Deva", "script_name": "Devanagari"},
    {"code": "eng", "name": "English", "native_name": "English", "script": "Latn", "script_name": "Latin"},
    {"code": "gom", "name": "Konkani", "native_name": "कोंकणी", "script": "Deva", "script_name": "Devanagari"},
    {"code": "guj", "name": "Gujarati", "native_name": "ગુજરાતી", "script": "Gujr", "script_name": "Gujarati"},
    {"code": "hin", "name": "Hindi", "native_name": "हिन्दी", "script": "Deva", "script_name": "Devanagari"},
    {"code": "kan", "name": "Kannada", "native_name": "ಕನ್ನಡ", "script": "Knda", "script_name": "Kannada"},
    {"code": "kas", "name": "Kashmiri", "native_name": "کٲشُر", "script": "Arab", "script_name": "Arabic"},
    {"code": "mai", "name": "Maithili", "native_name": "मैथिली", "script": "Deva", "script_name": "Devanagari"},
    {"code": "mal", "name": "Malayalam", "native_name": "മലയാളം", "script": "Mlym", "script_name": "Malayalam"},
    {"code": "mar", "name": "Marathi", "native_name": "मराठी", "script": "Deva", "script_name": "Devanagari"},
    {"code": "mni", "name": "Manipuri", "native_name": "ꯃꯩꯇꯩ ꯃꯌꯦꯛ", "script": "Mtei", "script_name": "Meetei Mayek"},
    {"code": "npi", "name": "Nepali", "native_name": "नेपाली", "script": "Deva", "script_name": "Devanagari"},
    {"code": "ory", "name": "Odia", "native_name": "ଓଡ଼ିଆ", "script": "Orya", "script_name": "Odia"},
    {"code": "pan", "name": "Punjabi", "native_name": "ਪੰਜਾਬੀ", "script": "Guru", "script_name": "Gurmukhi"},
    {"code": "san", "name": "Sanskrit", "native_name": "संस्कृतम्", "script": "Deva", "script_name": "Devanagari"},
    {"code": "sat", "name": "Santali", "native_name": "ᱥᱟᱱᱛᱟᱲᱤ", "script": "Olck", "script_name": "Ol Chiki"},
    {"code": "snd", "name": "Sindhi", "native_name": "सिंधी", "script": "Deva", "script_name": "Devanagari"},
    {"code": "tam", "name": "Tamil", "native_name": "தமிழ்", "script": "Taml", "script_name": "Tamil"},
    {"code": "tel", "name": "Telugu", "native_name": "తెలుగు", "script": "Telu", "script_name": "Telugu"},
    {"code": "urd", "name": "Urdu", "native_name": "اردو", "script": "Arab", "script_name": "Arabic"},
]

LANG_BY_CODE: dict[str, LanguageInfo] = {item["code"]: item for item in LANGUAGES}

# Unicode codepoint ranges -> ISO 15924 script code
SCRIPT_RANGES: list[tuple[int, int, str]] = [
    (0x0900, 0x097F, "Deva"),
    (0x0980, 0x09FF, "Beng"),
    (0x0A00, 0x0A7F, "Guru"),
    (0x0A80, 0x0AFF, "Gujr"),
    (0x0B00, 0x0B7F, "Orya"),
    (0x0B80, 0x0BFF, "Taml"),
    (0x0C00, 0x0C7F, "Telu"),
    (0x0C80, 0x0CFF, "Knda"),
    (0x0D00, 0x0D7F, "Mlym"),
    (0x0600, 0x06FF, "Arab"),
    (0x0750, 0x077F, "Arab"),
    (0x1C50, 0x1C7F, "Olck"),
    (0xABC0, 0xABFF, "Mtei"),
    (0x0041, 0x007A, "Latn"),
]

SCRIPT_DEFAULT_LANG: dict[str, str] = {
    "Deva": "hin",
    "Beng": "ben",
    "Guru": "pan",
    "Gujr": "guj",
    "Orya": "ory",
    "Taml": "tam",
    "Telu": "tel",
    "Knda": "kan",
    "Mlym": "mal",
    "Arab": "urd",
    "Olck": "sat",
    "Mtei": "mni",
    "Latn": "eng",
}

SCRIPT_NAMES: dict[str, str] = {
    "Deva": "Devanagari",
    "Beng": "Bengali-Assamese",
    "Guru": "Gurmukhi",
    "Gujr": "Gujarati",
    "Orya": "Odia",
    "Taml": "Tamil",
    "Telu": "Telugu",
    "Knda": "Kannada",
    "Mlym": "Malayalam",
    "Arab": "Arabic",
    "Olck": "Ol Chiki",
    "Mtei": "Meetei Mayek",
    "Latn": "Latin",
}


def detect_script(text: str) -> str:
    """Detect the dominant Unicode script (ISO 15924 code) in text."""
    counts: dict[str, int] = {}
    for ch in text:
        cp = ord(ch)
        for lo, hi, script in SCRIPT_RANGES:
            if lo <= cp <= hi:
                counts[script] = counts.get(script, 0) + 1
                break
    return max(counts, key=counts.get) if counts else "Latn"


def detect_lang(text: str) -> str:
    """Guess a default 3-letter language code from detected Unicode script."""
    return SCRIPT_DEFAULT_LANG.get(detect_script(text), "eng")


def lang_for_column(col_name: str) -> tuple[str, str]:
    """Parse IN22 column header like 'hin_Deva' into (lang_code, script)."""
    parts = col_name.split("_", 1)
    if len(parts) == 2:
        return parts[0], parts[1]
    info = LANG_BY_CODE.get(col_name[:3])
    return col_name[:3], info["script"] if info else "Latn"
