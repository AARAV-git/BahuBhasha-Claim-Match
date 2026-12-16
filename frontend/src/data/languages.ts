import type { LanguageInfo } from "../api/types";

export const LANGUAGES: LanguageInfo[] = [
  { code: "asm", name: "Assamese", native_name: "অসমীয়া", script: "Beng", script_name: "Bengali-Assamese" },
  { code: "ben", name: "Bengali", native_name: "বাংলা", script: "Beng", script_name: "Bengali-Assamese" },
  { code: "brx", name: "Bodo", native_name: "बर'", script: "Deva", script_name: "Devanagari" },
  { code: "doi", name: "Dogri", native_name: "डोगरी", script: "Deva", script_name: "Devanagari" },
  { code: "eng", name: "English", native_name: "English", script: "Latn", script_name: "Latin" },
  { code: "gom", name: "Konkani", native_name: "कोंकणी", script: "Deva", script_name: "Devanagari" },
  { code: "guj", name: "Gujarati", native_name: "ગુજરાતી", script: "Gujr", script_name: "Gujarati" },
  { code: "hin", name: "Hindi", native_name: "हिन्दी", script: "Deva", script_name: "Devanagari" },
  { code: "kan", name: "Kannada", native_name: "ಕನ್ನಡ", script: "Knda", script_name: "Kannada" },
  { code: "kas", name: "Kashmiri", native_name: "کٲشُر", script: "Arab", script_name: "Arabic" },
  { code: "mai", name: "Maithili", native_name: "मैथिली", script: "Deva", script_name: "Devanagari" },
  { code: "mal", name: "Malayalam", native_name: "മലയാളം", script: "Mlym", script_name: "Malayalam" },
  { code: "mar", name: "Marathi", native_name: "मराठी", script: "Deva", script_name: "Devanagari" },
  { code: "mni", name: "Manipuri", native_name: "ꯃꯩꯇꯩ ꯃꯌꯦꯛ", script: "Mtei", script_name: "Meetei Mayek" },
  { code: "npi", name: "Nepali", native_name: "नेपाली", script: "Deva", script_name: "Devanagari" },
  { code: "ory", name: "Odia", native_name: "ଓଡ଼ିଆ", script: "Orya", script_name: "Odia" },
  { code: "pan", name: "Punjabi", native_name: "ਪੰਜਾਬੀ", script: "Guru", script_name: "Gurmukhi" },
  { code: "san", name: "Sanskrit", native_name: "संस्कृतम्", script: "Deva", script_name: "Devanagari" },
  { code: "sat", name: "Santali", native_name: "ᱥᱟᱱᱛᱟᱲᱤ", script: "Olck", script_name: "Ol Chiki" },
  { code: "snd", name: "Sindhi", native_name: "सिंधी", script: "Deva", script_name: "Devanagari" },
  { code: "tam", name: "Tamil", native_name: "தமிழ்", script: "Taml", script_name: "Tamil" },
  { code: "tel", name: "Telugu", native_name: "తెలుగు", script: "Telu", script_name: "Telugu" },
  { code: "urd", name: "Urdu", native_name: "اردو", script: "Arab", script_name: "Arabic" },
];

export const LANG_MAP: Record<string, LanguageInfo> = Object.fromEntries(
  LANGUAGES.map((l) => [l.code, l])
);
