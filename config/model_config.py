"""
Model Configuration for Privacy-First Indic SLM

Defines model parameters, supported languages, and prompt templates
for on-device multilingual chat summarization.
"""

import os
from pathlib import Path

# ============================================================
# Model Configuration
# ============================================================

# Primary model: Qwen2.5-1.5B-Instruct (excellent multilingual, compact)
# Fallback: Qwen2.5-0.5B-Instruct (ultra-compact for very constrained devices)

MODEL_CONFIG = {
    "primary": {
        "name": "Qwen2.5-1.5B-Instruct",
        "hf_repo": "Qwen/Qwen2.5-1.5B-Instruct-GGUF",
        "hf_filename": "qwen2.5-1.5b-instruct-q4_k_m.gguf",
        "quantization": "Q4_K_M",
        "bits": 4,
        "params_billion": 1.5,
        "estimated_size_mb": 986,
        "context_length": 2048,
        "max_summary_tokens": 512,
    },
    "compact": {
        "name": "Qwen2.5-0.5B-Instruct",
        "hf_repo": "Qwen/Qwen2.5-0.5B-Instruct-GGUF",
        "hf_filename": "qwen2.5-0.5b-instruct-q4_k_m.gguf",
        "quantization": "Q4_K_M",
        "bits": 4,
        "params_billion": 0.5,
        "estimated_size_mb": 398,
        "context_length": 2048,
        "max_summary_tokens": 512,
    },
    "gemma_2b": {
        "name": "Gemma-2-2B-It",
        "hf_repo": "bartowski/gemma-2-2b-it-GGUF",
        "hf_filename": "gemma-2-2b-it-Q4_K_M.gguf",
        "quantization": "Q4_K_M",
        "bits": 4,
        "params_billion": 2.6,
        "estimated_size_mb": 1690,
        "context_length": 2048,
        "max_summary_tokens": 512,
    },
}

# Active model selection (change to "compact" for ultra-low-memory devices)
ACTIVE_MODEL = "gemma_2b"  # Upgraded to Gemma for superior Indic language comprehension

# ============================================================
# Path Configuration
# ============================================================

PROJECT_ROOT = Path(__file__).parent.parent
MODELS_DIR = PROJECT_ROOT / "models"
MODELS_DIR.mkdir(exist_ok=True)

def get_model_path() -> Path:
    """Get the path to the active GGUF model file."""
    config = MODEL_CONFIG[ACTIVE_MODEL]
    return MODELS_DIR / config["hf_filename"]

# ============================================================
# Inference Configuration
# ============================================================

# OPTIMIZED FOR SPEED: Tuned to generate summaries quickly even on 
# low-end CPUs or non-AVX fallback environments.
INFERENCE_CONFIG = {
    "n_ctx": 1024,           # Reduced from 2048 to speed up prompt processing
    "n_threads": max(1, (os.cpu_count() or 4) - 1),  # Use all available physical cores
    "n_gpu_layers": 0,       # CPU-only for maximum compatibility
    "n_batch": 256,          # Smaller batch size to prevent CPU stalling on basic processors
    "temperature": 0.2,      # Lower temperature for faster, deterministic token selection
    "top_p": 0.9,            
    "top_k": 40,             
    "repeat_penalty": 1.1,   
    "max_tokens": 256,       # Reduced maximum output length to force concise summaries quickly
    "seed": -1,              
    "verbose": False,        
}

# RAM budget: ensure total usage stays under this limit
MAX_RAM_MB = 2048  # 2 GB

# ============================================================
# Supported Indian Languages
# ============================================================

SUPPORTED_LANGUAGES = {
    "hi": {
        "name": "Hindi",
        "native_name": "हिन्दी",
        "script": "Devanagari",
        "unicode_range": (0x0900, 0x097F),
        "support_level": "primary",
    },
    "bn": {
        "name": "Bengali",
        "native_name": "বাংলা",
        "script": "Bengali",
        "unicode_range": (0x0980, 0x09FF),
        "support_level": "primary",
    },
    "ta": {
        "name": "Tamil",
        "native_name": "தமிழ்",
        "script": "Tamil",
        "unicode_range": (0x0B80, 0x0BFF),
        "support_level": "primary",
    },
    "te": {
        "name": "Telugu",
        "native_name": "తెలుగు",
        "script": "Telugu",
        "unicode_range": (0x0C00, 0x0C7F),
        "support_level": "primary",
    },
    "mr": {
        "name": "Marathi",
        "native_name": "मराठी",
        "script": "Devanagari",
        "unicode_range": (0x0900, 0x097F),  # Shares Devanagari with Hindi
        "support_level": "primary",
    },
    "gu": {
        "name": "Gujarati",
        "native_name": "ગુજરાતી",
        "script": "Gujarati",
        "unicode_range": (0x0A80, 0x0AFF),
        "support_level": "supported",
    },
    "kn": {
        "name": "Kannada",
        "native_name": "ಕನ್ನಡ",
        "script": "Kannada",
        "unicode_range": (0x0C80, 0x0CFF),
        "support_level": "supported",
    },
    "ml": {
        "name": "Malayalam",
        "native_name": "മലയാളം",
        "script": "Malayalam",
        "unicode_range": (0x0D00, 0x0D7F),
        "support_level": "supported",
    },
    "pa": {
        "name": "Punjabi",
        "native_name": "ਪੰਜਾਬੀ",
        "script": "Gurmukhi",
        "unicode_range": (0x0A00, 0x0A7F),
        "support_level": "basic",
    },
    "or": {
        "name": "Odia",
        "native_name": "ଓଡ଼ିଆ",
        "script": "Odia",
        "unicode_range": (0x0B00, 0x0B7F),
        "support_level": "basic",
    },
    "ur": {
        "name": "Urdu",
        "native_name": "اردو",
        "script": "Arabic",
        "unicode_range": (0x0600, 0x06FF),
        "support_level": "supported",
    },
    "en": {
        "name": "English",
        "native_name": "English",
        "script": "Latin",
        "unicode_range": (0x0041, 0x007A),
        "support_level": "primary",
    },
}

# System prompt for the model
SYSTEM_PROMPT = (
    "You are a privacy-focused multilingual assistant that summarizes chat conversations. "
    "You run entirely on-device and never send data to any server. "
    "Provide concise, accurate summaries in the same language as the input chat. "
    "Preserve key information: who said what, decisions made, action items, and important details. "
    "If the chat is in a mix of languages, summarize in the dominant language."
)

# Language-specific summarization instructions
SUMMARIZATION_PROMPTS = {
    "hi": "निम्नलिखित चैट वार्तालाप का संक्षिप्त सारांश दें। मुख्य बिंदु, निर्णय और कार्य योजना शामिल करें:",
    "bn": "নিচের চ্যাট কথোপকথনের সংক্ষিপ্ত সারাংশ দিন। প্রধান বিষয়, সিদ্ধান্ত এবং কর্মপরিকল্পনা অন্তর্ভুক্ত করুন:",
    "ta": "கீழே உள்ள அரட்டை உரையாடலின் சுருக்கமான சுருக்கத்தை கொடுங்கள். முக்கிய குறிப்புகள், முடிவுகள் மற்றும் செயல் திட்டங்களை சேர்க்கவும்:",
    "te": "కింది చాట్ సంభాషణ యొక్క సంక్షిప్త సారాంశం ఇవ్వండి. ముఖ్య అంశాలు, నిర్ణయాలు మరియు కార్యాచరణ ప్రణాళికలను చేర్చండి:",
    "mr": "खालील चॅट संभाषणाचा संक्षिप्त सारांश द्या. मुख्य मुद्दे, निर्णय आणि कृती योजना समाविष्ट करा:",
    "gu": "નીચેની ચેટ વાર્તાલાપનો સંક્ષિપ્ત સારાંશ આપો. મુખ્ય મુદ્દાઓ, નિર્ણયો અને કાર્ય યોજના સામેલ કરો:",
    "kn": "ಕೆಳಗಿನ ಚಾಟ್ ಸಂಭಾಷಣೆಯ ಸಂಕ್ಷಿಪ್ತ ಸಾರಾಂಶವನ್ನು ನೀಡಿ. ಪ್ರಮುಖ ಅಂಶಗಳು, ನಿರ್ಧಾರಗಳು ಮತ್ತು ಕ್ರಿಯಾ ಯೋಜನೆಗಳನ್ನು ಸೇರಿಸಿ:",
    "ml": "താഴെയുള്ള ചാറ്റ് സംഭാഷണത്തിന്റെ ചുരുക്കമായ സംഗ്രഹം നൽകുക. പ്രധാന കാര്യങ്ങൾ, തീരുമാനങ്ങൾ, പ്രവർത്തന പദ്ധതികൾ ഉൾപ്പെടുത്തുക:",
    "pa": "ਹੇਠਾਂ ਦਿੱਤੀ ਚੈਟ ਗੱਲਬਾਤ ਦਾ ਸੰਖੇਪ ਸਾਰ ਦਿਓ। ਮੁੱਖ ਨੁਕਤੇ, ਫੈਸਲੇ ਅਤੇ ਕਾਰਜ ਯੋਜਨਾ ਸ਼ਾਮਲ ਕਰੋ:",
    "or": "ତଳେ ଦିଆଯାଇଥିବା ଚାଟ୍ ବାର୍ତ୍ତାଳାପର ସଂକ୍ଷିପ୍ତ ସାରାଂଶ ଦିଅନ୍ତୁ। ମୁଖ୍ୟ ବିଷୟ, ନିର୍ଣ୍ଣୟ ଏବଂ କାର୍ଯ୍ୟ ଯୋଜନା ଅନ୍ତର୍ଭୁକ୍ତ କରନ୍ତୁ:",
    "ur": "نیچے دی گئی چیٹ گفتگو کا مختصر خلاصہ دیں۔ اہم نکات، فیصلے اور عمل کا منصوبہ شامل کریں:",
    "en": "Provide a concise summary of the following chat conversation. Include key points, decisions made, and action items:",
}

MULTILINGUAL_INDIC_PROMPT = """You are a multilingual chat summarizer.

IMPORTANT RULES:
* Generate the summary in the same language as the conversation.
* Never translate the summary into English.
* Preserve names exactly.
* Preserve dates, times, deadlines, meetings, and action items.
* Do not invent facts.
* Do not invent appointments.
* Do not invent agenda items.
* Do not invent projects or job opportunities.
* Summarize only information explicitly present in the chat.

Process:
1. Identify the main topic.
2. Identify actions and decisions.
3. Identify deadlines or meetings.
4. Generate a concise summary in the SAME LANGUAGE as the input.

Conversation:
{chat_text}

Summary:"""

NATIVE_INDIC_PROMPTS = {
    "hi": """आप एक बहुभाषी चैट सारांशकर्ता हैं।

महत्वपूर्ण नियम:
* सारांश को बातचीत की उसी भाषा में जनरेट करें।
* कभी भी अंग्रेजी में अनुवाद न करें।
* नाम और तिथियों को ठीक वैसे ही रखें।
* कोई भी नई जानकारी न जोड़ें।

प्रक्रिया:
1. मुख्य विषय पहचानें।
2. निर्णय और कार्य बिंदु निकालें।
3. समय-सीमा निकालें।
4. संक्षिप्त सारांश दें।

Conversation:
{chat_text}

Summary:""",
    "bn": """আপনি একজন চ্যাট সারসংক্ষেপকারী।
নিয়ম: নাম এবং তারিখ সংরক্ষণ করুন। নতুন তথ্য যোগ করবেন না। ইংরেজিতে অনুবাদ করবেন না।
প্রক্রিয়া: 1. প্রধান বিষয় চিহ্নিত করুন। 2. সিদ্ধান্তগুলি বের করুন। 3. সময়সীমা বের করুন। 4. বাংলা ভাষায় একটি সংক্ষিপ্ত সারাংশ প্রদান করুন।
Conversation:
{chat_text}
Summary:""",
    "ta": """நீங்கள் ஒரு அரட்டை சுருக்காளர்.
விதிகள்: பெயர்கள் மற்றும் தேதிகளை பாதுகாக்கவும். புதிய தகவல்களை சேர்க்க வேண்டாம். ஆங்கிலத்தில் மொழிபெயர்க்க வேண்டாம்.
செயல்முறை: 1. முக்கிய தலைப்பை அடையாளம் காணவும். 2. முடிவுகளை பிரித்தெடுக்கவும். 3. காலக்கெடுவை பிரித்தெடுக்கவும். 4. தமிழில் சுருக்கத்தை வழங்கவும்.
Conversation:
{chat_text}
Summary:""",
    "te": """మీరు చాట్ సారాంశకర్త.
నియమాలు: పేర్లు మరియు తేదీలను భద్రపరచండి. కొత్త సమాచారాన్ని జోడించవద్దు. ఆంగ్లంలోకి అనువదించవద్దు.
ప్రక్రియ: 1. ప్రధాన అంశాన్ని గుర్తించండి. 2. నిర్ణయాలను సంగ్రహించండి. 3. గడువులను సంగ్రహించండి. 4. తెలుగులో సారాంశాన్ని అందించండి.
Conversation:
{chat_text}
Summary:"""
}

# Summary length presets (Optimized for speed)
SUMMARY_LENGTH = {
    "short": {"max_tokens": 150, "instruction": "Keep the summary very brief (2-3 sentences)."},
    "medium": {"max_tokens": 300, "instruction": "Provide a moderate-length summary covering all key points."},
    "detailed": {"max_tokens": 512, "instruction": "Provide a detailed summary with all important information."},
}
