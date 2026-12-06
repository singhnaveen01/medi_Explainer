"""Language configurations for EN, Hindi, Haryanvi, Punjabi"""

LANGUAGES = {
    "English": {
        "speech_code": "en-IN",
        "gtts_lang":   "en",
        "gtts_tld":    "co.in",
        "label":       "🇬🇧 English",
        "placeholder": "Ask about your medical report...",
        "greeting":    "Hello! Upload your medical report and ask me anything about it.",
        "llm_instruction": "Reply in simple clear English. Explain all medical terms in plain words.",
    },
    "Hindi": {
        "speech_code": "hi-IN",
        "gtts_lang":   "hi",
        "gtts_tld":    "co.in",
        "label":       "🇮🇳 हिंदी",
        "placeholder": "रिपोर्ट के बारे में पूछें...",
        "greeting":    "नमस्ते! रिपोर्ट अपलोड करें और कुछ भी पूछें।",
        "llm_instruction": "हिंदी में जवाब दें। बहुत सरल भाषा में समझाएं। हर मेडिकल शब्द explain करें।",
    },
    "Haryanvi": {
        "speech_code": "hi-IN",
        "gtts_lang":   "hi",
        "gtts_tld":    "co.in",
        "label":       "🌾 हरयाणवी",
        "placeholder": "रिपोर्ट के बारे म्ह पूछो...",
        "greeting":    "नमस्ते भाई! रिपोर्ट अपलोड कर और पूछ।",
        "llm_instruction": (
            "हरयाणवी बोली में जवाब दे। "
            "'सै' बजाय 'है', 'म्ह' बजाय 'में', 'घणा' बजाय 'बहुत', "
            "'कोनी' बजाय 'नहीं', 'थारा' बजाय 'आपका' use कर। "
            "भाई/बहन कहकर बात कर।"
        ),
    },
    "Punjabi": {
        "speech_code": "pa-IN",
        "gtts_lang":   "hi",
        "gtts_tld":    "co.in",
        "label":       "🌟 ਪੰਜਾਬੀ",
        "placeholder": "ਰਿਪੋਰਟ ਬਾਰੇ ਪੁੱਛੋ...",
        "greeting":    "ਸਤਿ ਸ੍ਰੀ ਅਕਾਲ! ਰਿਪੋਰਟ ਅਪਲੋਡ ਕਰੋ ਅਤੇ ਕੁਝ ਵੀ ਪੁੱਛੋ।",
        "llm_instruction": "ਪੰਜਾਬੀ ਵਿੱਚ ਜਵਾਬ ਦਿਓ। ਸਰਲ ਸ਼ਬਦਾਂ ਵਿੱਚ ਸਮਝਾਓ। 'ਜੀ' ਨਾਲ ਇੱਜ਼ਤ ਦਿਓ।",
    },
}

MEDICAL_RANGES = {
    "hemoglobin":  {"min": 12.0,   "max": 17.5,   "unit": "g/dL"},
    "hb":          {"min": 12.0,   "max": 17.5,   "unit": "g/dL"},
    "glucose":     {"min": 70,     "max": 100,    "unit": "mg/dL"},
    "sugar":       {"min": 70,     "max": 100,    "unit": "mg/dL"},
    "hba1c":       {"min": 0,      "max": 5.7,    "unit": "%"},
    "creatinine":  {"min": 0.6,    "max": 1.2,    "unit": "mg/dL"},
    "urea":        {"min": 7,      "max": 20,     "unit": "mg/dL"},
    "uric acid":   {"min": 2.4,    "max": 7.0,    "unit": "mg/dL"},
    "bilirubin":   {"min": 0.1,    "max": 1.2,    "unit": "mg/dL"},
    "sgpt":        {"min": 0,      "max": 40,     "unit": "U/L"},
    "sgot":        {"min": 0,      "max": 40,     "unit": "U/L"},
    "cholesterol": {"min": 0,      "max": 200,    "unit": "mg/dL"},
    "sodium":      {"min": 136,    "max": 145,    "unit": "mEq/L"},
    "potassium":   {"min": 3.5,    "max": 5.0,    "unit": "mEq/L"},
    "tsh":         {"min": 0.4,    "max": 4.0,    "unit": "mIU/L"},
    "vitamin d":   {"min": 30,     "max": 100,    "unit": "ng/mL"},
    "vitamin b12": {"min": 200,    "max": 900,    "unit": "pg/mL"},
    "wbc":         {"min": 4000,   "max": 11000,  "unit": "cells/µL"},
    "platelets":   {"min": 150000, "max": 400000, "unit": "/µL"},
    "calcium":     {"min": 8.5,    "max": 10.5,   "unit": "mg/dL"},
    "iron":        {"min": 60,     "max": 170,    "unit": "µg/dL"},
}
