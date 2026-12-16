"""Unicode-range script detection tests across Indian scripts."""

from backend.core.script_detect import detect_lang, detect_script


def test_script_detection_all_major_scripts():
    samples = [
        ("Hello world", "Latn", "eng"),
        ("नमस्ते दुनिया", "Deva", "hin"),
        ("হ্যালো বিশ্ব", "Beng", "ben"),
        ("ਸਤ ਸ੍ਰੀ ਅਕਾਲ", "Guru", "pan"),
        ("નમસ્તે", "Gujr", "guj"),
        ("ନମସ୍କାର", "Orya", "ory"),
        ("வணக்கம்", "Taml", "tam"),
        ("నమస్కారం", "Telu", "tel"),
        ("ನಮಸ್ಕಾರ", "Knda", "kan"),
        ("നമസ്കാരം", "Mlym", "mal"),
        ("السلام علیکم", "Arab", "urd"),
        ("ᱥᱟᱱᱛᱟᱲᱤ", "Olck", "sat"),
        ("ꯃꯩꯇꯩ ꯃꯌꯦꯛ", "Mtei", "mni"),
    ]
    for text, expected_script, expected_lang in samples:
        assert detect_script(text) == expected_script
        assert detect_lang(text) == expected_lang
