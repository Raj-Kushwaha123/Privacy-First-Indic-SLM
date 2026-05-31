"""
Language Detector for Indian Languages

Detects the dominant language in text using Unicode script analysis.
This is a lightweight, offline-only approach that requires no external APIs
or ML models — perfect for privacy-first on-device processing.
"""

import re
from collections import Counter
from typing import Optional

from config.model_config import SUPPORTED_LANGUAGES


# Unicode block ranges for Indian scripts
SCRIPT_RANGES = {
    "Devanagari": (0x0900, 0x097F),     # Hindi, Marathi, Sanskrit, Nepali
    "Bengali":    (0x0980, 0x09FF),      # Bengali, Assamese
    "Gurmukhi":   (0x0A00, 0x0A7F),      # Punjabi
    "Gujarati":   (0x0A80, 0x0AFF),      # Gujarati
    "Odia":       (0x0B00, 0x0B7F),      # Odia
    "Tamil":      (0x0B80, 0x0BFF),      # Tamil
    "Telugu":     (0x0C00, 0x0C7F),      # Telugu
    "Kannada":    (0x0C80, 0x0CFF),      # Kannada
    "Malayalam":  (0x0D00, 0x0D7F),      # Malayalam
    "Arabic":     (0x0600, 0x06FF),      # Urdu (Arabic script)
    "Latin":      (0x0041, 0x007A),      # English
}

# Map scripts to language codes
# Note: Devanagari maps to Hindi by default; Marathi uses the same script
SCRIPT_TO_LANG = {
    "Devanagari": "hi",   # Default to Hindi (Marathi uses same script)
    "Bengali":    "bn",
    "Gurmukhi":   "pa",
    "Gujarati":   "gu",
    "Odia":       "or",
    "Tamil":      "ta",
    "Telugu":     "te",
    "Kannada":    "kn",
    "Malayalam":  "ml",
    "Arabic":     "ur",
    "Latin":      "en",
}

# Common Marathi-specific words to distinguish from Hindi
MARATHI_MARKERS = {
    "आहे", "आहेत", "नाही", "काय", "कसे", "होते", "असे", "तसे",
    "माझे", "तुमचे", "त्याचे", "आमचे", "करायचे", "म्हणजे",
    "पण", "आणि", "किंवा", "मला", "तुला", "त्यांना",
}

# Common Hindi-specific words to distinguish from Marathi  
HINDI_MARKERS = {
    "है", "हैं", "नहीं", "क्या", "कैसे", "था", "ऐसे", "वैसे",
    "मेरा", "तुम्हारा", "उसका", "हमारा", "करना", "मतलब",
    "लेकिन", "और", "या", "मुझे", "तुम्हें", "उन्हें",
}


def _identify_script(char: str) -> Optional[str]:
    """Identify which script a character belongs to."""
    code_point = ord(char)
    for script_name, (start, end) in SCRIPT_RANGES.items():
        if start <= code_point <= end:
            return script_name
    return None


def _count_script_chars(text: str) -> Counter:
    """Count characters belonging to each script in the text."""
    script_counts = Counter()
    for char in text:
        script = _identify_script(char)
        if script:
            script_counts[script] += 1
    return script_counts


def _distinguish_hindi_marathi(text: str) -> str:
    """
    Distinguish between Hindi and Marathi when Devanagari script is detected.
    Uses common word markers specific to each language.
    """
    words = set(re.findall(r'[\u0900-\u097F]+', text))
    
    hindi_score = len(words & HINDI_MARKERS)
    marathi_score = len(words & MARATHI_MARKERS)
    
    if marathi_score > hindi_score:
        return "mr"
    return "hi"  # Default to Hindi


def detect_language(text: str) -> str:
    """
    Detect the dominant Indian language in the given text.
    
    Uses Unicode script analysis for fast, offline-only detection.
    No network calls, no external dependencies.
    
    Args:
        text: Input text to analyze
        
    Returns:
        ISO 639-1 language code (e.g., "hi", "bn", "ta")
        Defaults to "en" if no Indian script is detected.
    """
    if not text or not text.strip():
        return "en"
    
    script_counts = _count_script_chars(text)
    
    if not script_counts:
        return "en"
    
    # Get the dominant script
    dominant_script = script_counts.most_common(1)[0][0]
    
    # Special handling for Devanagari (Hindi vs Marathi)
    if dominant_script == "Devanagari":
        return _distinguish_hindi_marathi(text)
    
    return SCRIPT_TO_LANG.get(dominant_script, "en")


def detect_language_distribution(text: str) -> dict:
    """
    Get the distribution of languages in the text.
    
    Useful for mixed-language chat analysis.
    
    Args:
        text: Input text to analyze
        
    Returns:
        Dictionary mapping language codes to their percentage in the text.
    """
    script_counts = _count_script_chars(text)
    total = sum(script_counts.values())
    
    if total == 0:
        return {"en": 1.0}
    
    distribution = {}
    for script, count in script_counts.most_common():
        lang_code = SCRIPT_TO_LANG.get(script, "unknown")
        if lang_code == "hi" and script == "Devanagari":
            # Check if it might be Marathi
            lang_code = _distinguish_hindi_marathi(text)
        
        if lang_code in distribution:
            distribution[lang_code] += count / total
        else:
            distribution[lang_code] = count / total
    
    return distribution


def get_language_name(lang_code: str) -> str:
    """Get the human-readable name for a language code."""
    if lang_code in SUPPORTED_LANGUAGES:
        return SUPPORTED_LANGUAGES[lang_code]["name"]
    return "Unknown"


def get_native_name(lang_code: str) -> str:
    """Get the native script name for a language code."""
    if lang_code in SUPPORTED_LANGUAGES:
        return SUPPORTED_LANGUAGES[lang_code]["native_name"]
    return "Unknown"


def is_supported_language(lang_code: str) -> bool:
    """Check if a language is supported by the model."""
    return lang_code in SUPPORTED_LANGUAGES
