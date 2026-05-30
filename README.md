# 🔒 Privacy-First Indic SLM

**On-Device Multilingual Chat Summarizer for Indian Languages**

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![4-bit Quantized](https://img.shields.io/badge/Quantization-4--bit%20GGUF-orange.svg)]()
[![RAM: <2GB](https://img.shields.io/badge/RAM-%3C2GB-brightgreen.svg)]()

An on-device Small Language Model (SLM) that summarizes personal chat conversations in **11 Indian languages** — entirely on the device, without sending any data to the cloud. The model is **4-bit quantized** and runs within **2GB of RAM**.

---

## ✨ Key Features

| Feature | Description |
|---|---|
| 🔒 **Privacy-First** | All processing happens on-device. Network is blocked during inference. Zero data leaves your device. |
| 🌐 **11 Indian Languages** | Hindi, Bengali, Tamil, Telugu, Marathi, Gujarati, Kannada, Malayalam, Punjabi, Odia, Urdu + English |
| 🔢 **4-bit Quantized** | Q4_K_M quantization via GGUF — optimal quality/size balance |
| 💾 **< 2GB RAM** | Runs within 2GB RAM budget, suitable for mobile devices |
| 📱 **Mobile-Ready** | Deployable on Android via llama.cpp (JNI bridge) |
| 🤖 **Auto Language Detection** | Automatically detects the language of input chat using Unicode script analysis |
| ⚡ **Fast Inference** | 15-30 tokens/second on modern hardware |

---

## 🏗️ Architecture

```
┌──────────────────────────────────────────────────────────┐
│                    Privacy Boundary                       │
│  ┌────────────┐   ┌──────────────┐   ┌───────────────┐  │
│  │  Chat Input │──▶│   Language   │──▶│    Prompt     │  │
│  │  (User)     │   │  Detector    │   │   Builder     │  │
│  └────────────┘   │ (Unicode)    │   │ (Lang-aware)  │  │
│                    └──────────────┘   └───────┬───────┘  │
│                                               │          │
│                    ┌──────────────────────────▼────────┐ │
│                    │   4-bit Quantized SLM (GGUF)      │ │
│                    │   Qwen2.5-1.5B-Instruct           │ │
│                    │   via llama-cpp-python             │ │
│                    └──────────────┬────────────────────┘ │
│                                   │                      │
│                    ┌──────────────▼────────────────────┐ │
│                    │   Summary Output (same language)   │ │
│                    └──────────────────────────────────┘  │
│                                                          │
│  🛡️ Network blocked • Memory-only • No telemetry        │
└──────────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start

### 1. Clone & Install

```bash
git clone https://github.com/yourusername/privacy-first-indic-slm.git
cd privacy-first-indic-slm

# Create virtual environment (recommended)
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/Mac

# Install dependencies
pip install -r requirements.txt
```

### 2. Download the Model (One-Time)

```bash
# Download the pre-quantized 4-bit model (~986 MB)
python -m src.quantizer download --variant primary

# Or for ultra-compact model (~398 MB)
python -m src.quantizer download --variant compact
```

> **Note**: This is the **only** network operation. After download, everything runs 100% offline.

### 3. Run the Demo

#### Web UI (Gradio)

```bash
python demo/app.py
# Open http://localhost:7860 in your browser
```

#### Command Line

```bash
# Interactive mode
python demo/cli_demo.py

# Summarize a file
python demo/cli_demo.py --file my_chat.txt --language hi

# Use built-in sample
python demo/cli_demo.py --sample hi
python demo/cli_demo.py --sample bn
python demo/cli_demo.py --sample ta
```

---

## 🌐 Supported Languages

| Language | Script | Code | Support Level | Sample Prompt |
|---|---|---|---|---|
| **Hindi** | देवनागरी | `hi` | 🟢 Primary | "सारांश दें..." |
| **Bengali** | বাংলা | `bn` | 🟢 Primary | "সারাংশ দিন..." |
| **Tamil** | தமிழ் | `ta` | 🟢 Primary | "சுருக்கத்தை கொடுங்கள்..." |
| **Telugu** | తెలుగు | `te` | 🟢 Primary | "సారాంశం ఇవ్వండి..." |
| **Marathi** | मराठी | `mr` | 🟢 Primary | "सारांश द्या..." |
| **Gujarati** | ગુજરાતી | `gu` | 🟡 Supported | "સારાંશ આપો..." |
| **Kannada** | ಕನ್ನಡ | `kn` | 🟡 Supported | "ಸಾರಾಂಶವನ್ನು ನೀಡಿ..." |
| **Malayalam** | മലയാളം | `ml` | 🟡 Supported | "സംഗ്രഹം നൽകുക..." |
| **Punjabi** | ਪੰਜਾਬੀ | `pa` | 🟠 Basic | "ਸੰਖੇਪ ਸਾਰ ਦਿਓ..." |
| **Odia** | ଓଡ଼ିଆ | `or` | 🟠 Basic | "ସାରାଂଶ ଦିଅନ୍ତୁ..." |
| **Urdu** | اردو | `ur` | 🟡 Supported | "خلاصہ دیں..." |
| **English** | Latin | `en` | 🟢 Primary | "Summarize..." |

---

## 📦 Model Details

| Property | Value |
|---|---|
| **Base Model** | Qwen2.5-1.5B-Instruct |
| **Parameters** | 1.5 Billion |
| **Quantization** | Q4_K_M (4-bit, GGUF) |
| **File Size** | ~986 MB |
| **Runtime RAM** | ~1.2-1.5 GB |
| **Context Length** | 2048 tokens |
| **Format** | GGUF (llama.cpp compatible) |

### Model Variants

| Variant | Model | Size | RAM | Use Case |
|---|---|---|---|---|
| `primary` | Qwen2.5-1.5B | 986 MB | ~1.5 GB | Best quality, standard devices |
| `compact` | Qwen2.5-0.5B | 398 MB | ~0.7 GB | Ultra-compact, budget devices |

---

## 🔒 Privacy Guarantees

1. **🚫 Zero Network**: Socket-level network blocking during inference
2. **💭 Memory-Only**: Chat data processed in RAM, never written to disk
3. **🔇 No Telemetry**: No usage data, analytics, or content logging
4. **🔐 Session Isolation**: Each summarization is independent, data cleared after use
5. **📱 Android**: No `INTERNET` permission in manifest

```python
# Privacy is enforced at the code level
from src.privacy_manager import PrivacyManager

pm = PrivacyManager()
with pm.private_session():
    # Network is BLOCKED here — any socket call raises PrivacyViolationError
    summary = summarizer.summarize(chat_text)
    # Chat data stays on-device, always
```

---

## 📁 Project Structure

```
SLM/
├── README.md                          # This file
├── requirements.txt                   # Python dependencies
│
├── config/
│   ├── __init__.py
│   └── model_config.py               # Model settings, languages, prompts
│
├── src/
│   ├── __init__.py
│   ├── language_detector.py           # Unicode-based language detection
│   ├── privacy_manager.py            # Privacy enforcement (network blocking)
│   ├── model_loader.py               # GGUF model loading & inference
│   ├── summarizer.py                 # Chat summarization pipeline
│   └── quantizer.py                  # Model quantization tools
│
├── demo/
│   ├── __init__.py
│   ├── app.py                        # Gradio web UI demo
│   └── cli_demo.py                   # Command-line demo
│
├── mobile/
│   ├── README.md                     # Android deployment guide
│   └── android/
│       └── ChatSummarizer.kt         # Kotlin wrapper for Android
│
├── models/                           # Downloaded GGUF models (gitignored)
│   └── *.gguf
│
├── tests/
│   ├── __init__.py
│   └── test_summarizer.py            # Unit & integration tests
│
└── docs/
    ├── approach.md                   # Detailed approach documentation
    ├── architecture.md               # System architecture & diagrams
    └── benchmarks.md                 # Performance benchmarks
```

---

## 🧪 Testing

```bash
# Run all unit tests (no model needed)
python -m pytest tests/ -v

# Run specific test categories
python -m pytest tests/ -v -k "TestLanguageDetector"
python -m pytest tests/ -v -k "TestPrivacyManager"
python -m pytest tests/ -v -k "TestConfiguration"
python -m pytest tests/ -v -k "TestRAMValidation"

# Run integration tests (requires model download)
python -m pytest tests/ -v -k "TestIntegration"
```

---

## 📊 Performance

| Metric | Value |
|---|---|
| **Model Size (4-bit)** | 986 MB |
| **RAM Usage** | 1.2-1.5 GB |
| **Inference Speed (Desktop)** | 20-30 tokens/sec |
| **Inference Speed (Mobile)** | 5-25 tokens/sec |
| **Summarization Time** | 5-30 seconds |
| **Supported Languages** | 12 (11 Indian + English) |

---

## 📱 Mobile Deployment

See [mobile/README.md](mobile/README.md) for the complete Android deployment guide.

**Quick overview:**
1. Build llama.cpp for Android (NDK + CMake)
2. Use the Kotlin wrapper (`ChatSummarizer.kt`)
3. Bundle or sideload the GGUF model
4. No INTERNET permission needed!

---

## 🛠️ Tools & Frameworks

| Tool | Purpose | Why Chosen |
|---|---|---|
| **Qwen2.5-1.5B-Instruct** | Base model | Best Indic language support at this size |
| **GGUF (Q4_K_M)** | Quantization format | Best mobile compatibility, supported by llama.cpp |
| **llama-cpp-python** | Inference engine | Fast CPU inference, memory-mapped loading |
| **llama.cpp** | Mobile runtime | Industry-standard on-device LLM inference |
| **Gradio** | Demo UI | Quick, beautiful web interface |
| **Unicode Script Analysis** | Language detection | Zero-dependency, offline-only, privacy-safe |

---

## 📚 Documentation

- [**Approach & Rationale**](docs/approach.md) — Why we chose this approach
- [**Architecture**](docs/architecture.md) — System design & diagrams
- [**Benchmarks**](docs/benchmarks.md) — Performance measurements
- [**Mobile Guide**](mobile/README.md) — Android deployment

---

## ⚙️ Configuration

Environment variables:

| Variable | Default | Description |
|---|---|---|
| `SLM_MODEL_VARIANT` | `primary` | Model variant (`primary` or `compact`) |
| `LLAMA_CPP_PATH` | `./llama.cpp` | Path to llama.cpp (for custom quantization) |

---

## 📄 License

This project is open source under the MIT License.

---

## 🙏 Acknowledgments

- [Qwen Team](https://github.com/QwenLM) — For the Qwen2.5 model family
- [llama.cpp](https://github.com/ggerganov/llama.cpp) — For efficient on-device inference
- [HuggingFace](https://huggingface.co) — For model hosting and distribution
- [Gradio](https://gradio.app) — For the demo UI framework

---

*Built for the Eskillveda Summer Internship Program 2026 Technical Assessment*
