"""Rule-based verification checks for numbers, dates, and negation words."""

import re
import unicodedata

# Negation tokens across English, major Indian scripts, and romanized Hindi/South Indian
NEGATION_WORDS = {
    # English
    "not", "no", "never", "nobody", "nothing", "neither", "nor", "without", "cannot",
    # Devanagari (Hindi, Marathi, Nepali, etc.)
    "नहीं", "नही", "मत", "नाही", "नको", "ना", "बिना", "कभी नहीं",
    # Bengali / Assamese
    "না", "নয়", "নেই", "নাই", "নহয়",
    # Tamil
    "இல்லை", "அல்ல", "வேண்டாம்",
    # Telugu
    "కాదు", "లేదు", "వద్దు",
    # Kannada
    "ನಹಿ", "ಇಲ್ಲ", "ಅಲ್ಲ", "ಬೇಡ",
    # Malayalam
    "അല്ല", "ഇല്ല", "വേണ്ട",
    # Gujarati
    "નથી", "ના", "નહીં",
    # Punjabi
    "ਨਹੀਂ", "ਨਾ", "ਮਤ",
    # Odia
    "ନୁହେଁ", "ନାହିଁ", "ନା",
    # Urdu / Kashmiri
    "نہیں", "نہ", "مت",
    # Romanized Indian languages
    "nahi", "nahin", "naa", "mat", "illai", "illa", "ledu", "kadu", "kaadu", "nathi", "noy",
}

_SPLIT_RE = re.compile(r"[\s.,!?;:।\"'()\[\]{}]+")
_NUMBER_RE = re.compile(r"\d[\d,]*(?:\.\d+)?")


def normalize_digits(text: str) -> str:
    """Convert Unicode script digits (e.g. Devanagari, Tamil, Bengali) to ASCII digits."""
    return "".join(str(unicodedata.digit(ch)) if ch.isdigit() else ch for ch in text)


def extract_numbers(text: str) -> list[str]:
    """Extract sorted normalized numbers/dates from text."""
    ascii_text = normalize_digits(text)
    return sorted(match.replace(",", "") for match in _NUMBER_RE.findall(ascii_text))


def is_negated(text: str) -> bool:
    """Return True if text contains a negation cue."""
    words = [w for w in _SPLIT_RE.split(text.lower()) if w]
    return any(w in NEGATION_WORDS or w.endswith("n't") for w in words)


def check_warnings(query_text: str, candidate_text: str) -> list[str]:
    """Return rule-based warning flags when numbers/dates or negation diverge."""
    flags: list[str] = []
    if extract_numbers(query_text) != extract_numbers(candidate_text):
        flags.append("Numbers or dates differ")
    if is_negated(query_text) != is_negated(candidate_text):
        flags.append("Possible negation difference")
    return flags


# Backwards-compatible aliases
numbers = extract_numbers
negated = is_negated
warnings = check_warnings
