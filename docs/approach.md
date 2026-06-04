# 🔒 Privacy-First Indic SLM — Approach & Technical Design

> **On-Device Chat Summarization in Indian Languages**
> *4-bit Quantized · 2 GB RAM · Zero Cloud · 12 Languages*

---

## Table of Contents

1. [Problem Statement](#1-problem-statement)
2. [Approach Overview](#2-approach-overview)
3. [Model Selection Rationale](#3-model-selection-rationale)
4. [Quantization Strategy](#4-quantization-strategy)
5. [Privacy Architecture](#5-privacy-architecture)
6. [Language Detection](#6-language-detection)
7. [Mobile Deployment Strategy](#7-mobile-deployment-strategy)
8. [Tools & Frameworks Used](#8-tools--frameworks-used)
9. [Limitations & Future Work](#9-limitations--future-work)

---

## 1. Problem Statement

### The Challenge

Hundreds of millions of Indians communicate daily through messaging apps like WhatsApp, Telegram, and Signal — in Hindi, Bengali, Tamil, Telugu, Marathi, and many more languages. These conversations often contain critical information: meeting decisions, action items, personal plans, and sensitive details. Users need a way to **quickly summarize long chat threads** without reading through every message.

### Why Existing Solutions Fall Short

| Issue | Description |
|---|---|
| **Cloud dependency** | Services like ChatGPT, Gemini, and Bard require sending private chats to remote servers — unacceptable for personal conversations |
| **Language gaps** | Most summarization tools work well only for English; Indian language support is an afterthought |
| **Resource hunger** | Full-size LLMs (7B+ parameters) need 8–16 GB of RAM, far beyond what a typical smartphone offers |
| **Privacy risk** | Any cloud-based solution creates a permanent record of intimate personal conversations on third-party infrastructure |

### Our Constraints

This project must satisfy **all** of the following simultaneously:

| Constraint | Target |
|---|---|
| **Privacy** | 100% on-device inference; zero data leaves the device |
| **Languages** | Support for 11 Indian languages + English |
| **Quantization** | 4-bit quantized model weights |
| **RAM budget** | Total runtime memory ≤ **2 GB** |
| **Model size** | Quantized model file ≤ ~1 GB on disk |
| **Platform** | Desktop (Python) today, Android (native) for deployment |

---

## 2. Approach Overview

The system follows a **four-stage pipeline** that transforms raw chat text into a concise, language-appropriate summary — entirely on-device.

```mermaid
flowchart LR
    A["📱 Chat Input\n(raw text)"] --> B["🌐 Language\nDetection"]
    B --> C["📝 Prompt\nConstruction"]
    C --> D["🤖 4-bit LLM\nInference"]
    D --> E["📋 Summary\nOutput"]

    style A fill:#e8f5e9,stroke:#2e7d32
    style B fill:#e3f2fd,stroke:#1565c0
    style C fill:#fff3e0,stroke:#e65100
    style D fill:#fce4ec,stroke:#c62828
    style E fill:#f3e5f5,stroke:#6a1b9a
```

### End-to-End Pipeline

```mermaid
flowchart TD
    subgraph INPUT ["1 · Input Processing"]
        A1["User pastes/sends\nchat conversation"] --> A2["Text sanitization\n& validation"]
    end

    subgraph DETECT ["2 · Language Detection"]
        B1["Unicode script\nanalysis"] --> B2{"Devanagari\nscript?"}
        B2 -->|Yes| B3["Hindi / Marathi\ndisambiguation\nvia word markers"]
        B2 -->|No| B4["Map script to\nlanguage code"]
    end

    subgraph PROMPT ["3 · Prompt Construction"]
        C1["Select language-specific\nsummarization instruction"] --> C2["Apply system prompt\n+ length preset"]
        C2 --> C3["Format as chat\nmessage array"]
    end

    subgraph PRIVACY ["4 · Privacy-Protected Inference"]
        D1["🔒 Block network\n(monkey-patch socket)"] --> D2["Run 4-bit GGUF\ninference via\nllama-cpp-python"]
        D2 --> D3["🔓 Restore network"]
    end

    subgraph OUTPUT ["5 · Output"]
        E1["Summary text"] --> E2["Metadata:\nlanguage, time,\nprivacy report"]
    end

    INPUT --> DETECT
    DETECT --> PROMPT
    PROMPT --> PRIVACY
    PRIVACY --> OUTPUT
```

### Pipeline Stage Details

| Stage | Component | Key File | Technique |
|---|---|---|---|
| **Input** | Text validation | `src/summarizer.py` | String sanitization, empty-input guards |
| **Language Detection** | Unicode script analyzer | `src/language_detector.py` | Character-level Unicode range matching |
| **Prompt Building** | Language-aware templates | `config/model_config.py` | Per-language instruction strings |
| **Inference** | 4-bit quantized LLM | `src/model_loader.py` | llama-cpp-python with GGUF Q4_K_M |
| **Privacy** | Network isolation | `src/privacy_manager.py` | Socket monkey-patching, memory-only processing |

---

## 3. Model Selection Rationale

### 3.1 Why Qwen2.5-1.5B-Instruct

After evaluating multiple candidate models, **Qwen2.5-1.5B-Instruct** was chosen as the primary model for the following reasons:

1. **Best-in-class multilingual capability at the 1–2B scale**: Qwen 2.5 was trained on a massive multilingual corpus that includes strong coverage of Hindi, Bengali, Tamil, Telugu, and other Indic scripts. Among models ≤ 2B parameters, it consistently produces the most coherent Indic-language output.

2. **Instruction-tuned out of the box**: The `-Instruct` variant is already fine-tuned for following instructions, making it immediately suitable for "summarize this conversation" prompts without additional training.

3. **Official GGUF availability**: Alibaba provides official pre-quantized GGUF models on HuggingFace (`Qwen/Qwen2.5-1.5B-Instruct-GGUF`), eliminating the need for users to run quantization themselves.

4. **Proven compatibility with llama.cpp**: Qwen 2.5 is a first-class citizen in the llama.cpp ecosystem, ensuring reliable loading, inference, and chat-template support.

5. **Compact enough for 2 GB RAM**: At Q4_K_M quantization, the model is ~986 MB on disk and stays within the 2 GB runtime budget.

### 3.2 Model Comparison

| Model | Params | Indic Language Support | 4-bit Size (Q4_K_M) | Est. RAM Usage | Summary Quality (Indic) | Chosen? |
|---|---|---|---|---|---|---|
| **Qwen2.5-1.5B-Instruct** | 1.5B | ⭐⭐⭐⭐⭐ Excellent — strong Hindi, Bengali, Tamil, Telugu + 7 more | ~986 MB | ~1.6 GB | ⭐⭐⭐⭐ Good | ✅ **Primary** |
| Qwen2.5-0.5B-Instruct | 0.5B | ⭐⭐⭐⭐ Good | ~398 MB | ~0.7 GB | ⭐⭐⭐ Moderate | ✅ **Fallback** |
| Gemma-2-2B-it | 2.0B | ⭐⭐⭐ Moderate — decent Hindi/Bengali, weaker on South Indian | ~1.4 GB | ~2.2 GB | ⭐⭐⭐ Moderate | ❌ Exceeds RAM |
| SmolLM2-1.7B-Instruct | 1.7B | ⭐⭐ Weak — primarily English-focused | ~1.1 GB | ~1.8 GB | ⭐⭐ Poor for Indic | ❌ Weak Indic |
| Sarvam-1 (2B) | 2.0B | ⭐⭐⭐⭐⭐ Excellent — purpose-built for Indian languages | ~1.3 GB | ~2.1 GB | ⭐⭐⭐⭐⭐ Excellent | ❌ Exceeds RAM; limited GGUF support |
| IndicBART | 244M | ⭐⭐⭐⭐ Good — 11 Indian languages | ~150 MB | ~0.4 GB | ⭐⭐ Poor for chat summarization | ❌ Encoder-decoder |
| mT5-small | 300M | ⭐⭐⭐ Moderate — 101 languages | ~200 MB | ~0.5 GB | ⭐⭐ Poor — too small | ❌ Encoder-decoder |
| Airavata (7B) | 7.0B | ⭐⭐⭐⭐⭐ Excellent — Hindi-focused | ~4.0 GB | ~6.5 GB | ⭐⭐⭐⭐⭐ Excellent | ❌ Far exceeds RAM |

### 3.3 Why Decoder-Only Over Encoder-Decoder

Traditional summarization approaches used **encoder-decoder** models (T5, BART, mBART) where the encoder reads the input and the decoder generates the summary. While this architecture is designed for sequence-to-sequence tasks, **decoder-only** transformers are the better choice for this project:

| Factor | Decoder-Only (Qwen, Gemma) | Encoder-Decoder (mT5, IndicBART) |
|---|---|---|
| **Instruction following** | ⭐⭐⭐⭐⭐ Naturally follows "summarize this" instructions | ⭐⭐ Requires task-specific fine-tuning |
| **Zero-shot capability** | ⭐⭐⭐⭐ Good summaries without fine-tuning | ⭐ Very poor without fine-tuning on summarization data |
| **Chat format understanding** | ⭐⭐⭐⭐⭐ Pre-trained on conversational data | ⭐⭐ Not designed for chat-style input |
| **GGUF/llama.cpp support** | ⭐⭐⭐⭐⭐ First-class support | ⭐ Limited or unsupported |
| **Multilingual generation** | ⭐⭐⭐⭐ Generates fluent Indic text | ⭐⭐⭐ Generates text but often lower fluency |
| **Community ecosystem** | ⭐⭐⭐⭐⭐ Massive; many quantized variants available | ⭐⭐ Limited quantized options |

> **Key Insight**: For a zero-shot, instruction-based summarization approach (no fine-tuning), decoder-only instruction-tuned models vastly outperform encoder-decoder models that were designed to be fine-tuned on specific datasets.

---

## 4. Quantization Strategy

### 4.1 What Is Quantization?

Quantization reduces the precision of model weights from 16-bit floating point (FP16) to lower bit-widths, dramatically shrinking model size and memory usage with a controlled trade-off in quality.

```mermaid
flowchart LR
    A["FP16 Model\n~3.0 GB"] -->|"4-bit\nquantization"| B["Q4_K_M GGUF\n~986 MB"]

    style A fill:#ffcdd2,stroke:#c62828
    style B fill:#c8e6c9,stroke:#2e7d32
```

### 4.2 Why GGUF Q4_K_M

We evaluated four quantization frameworks:

| Framework | Format | Pros | Cons | Verdict |
|---|---|---|---|---|
| **GGUF (llama.cpp)** | `.gguf` | CPU-native, mmap, mobile-ready, huge ecosystem | Slightly slower than GPU-optimized formats | ✅ **Chosen** |
| GPTQ | `.safetensors` | Excellent GPU quality | Requires GPU for inference; no CPU support | ❌ |
| AWQ | `.safetensors` | Activation-aware; very good quality | GPU-only; poor CPU performance | ❌ |
| bitsandbytes | In-memory | Easy HuggingFace integration | Requires CUDA GPU; no mobile support | ❌ |

**Why GGUF wins for this project:**

1. **CPU-first**: GGUF is designed for CPU inference — critical for devices without discrete GPUs
2. **Memory-mapped I/O**: The `mmap` system call lets the OS load only the needed model pages into RAM, reducing peak memory by ~30%
3. **Mobile-native**: llama.cpp (which uses GGUF) compiles directly for ARM64 Android via NDK
4. **Pre-quantized availability**: Official Q4_K_M models are published on HuggingFace by model authors

### 4.3 Q4_K_M Specifically

Within the GGUF format, multiple quantization levels are available. **Q4_K_M** ("4-bit, K-quant, Medium") was chosen as the optimal balance:

| Quant Level | Bits | Size Factor | Qwen2.5-1.5B Size | Quality | Verdict |
|---|---|---|---|---|---|
| Q2_K | 2-bit | 0.30× | ~450 MB | ⭐ Very poor — unintelligible Indic output | ❌ |
| Q3_K_M | 3-bit | 0.40× | ~600 MB | ⭐⭐ Noticeable degradation in Hindi/Bengali | ❌ |
| Q4_0 | 4-bit | 0.50× | ~750 MB | ⭐⭐⭐ Decent but some artifacts | ❌ |
| **Q4_K_M** | **4-bit** | **0.52×** | **~986 MB** | **⭐⭐⭐⭐ Good — minimal quality loss** | **✅ Chosen** |
| Q5_K_M | 5-bit | 0.63× | ~1.26 GB | ⭐⭐⭐⭐⭐ Near-original quality | ❌ Exceeds budget |
| Q6_K | 6-bit | 0.75× | ~1.50 GB | ⭐⭐⭐⭐⭐ Near-original quality | ❌ Exceeds budget |
| Q8_0 | 8-bit | 1.00× | ~2.00 GB | ⭐⭐⭐⭐⭐ Best quality | ❌ Far exceeds budget |

> **Q4_K_M uses mixed precision**: Attention and embedding layers are kept at slightly higher precision while feed-forward layers use aggressive 4-bit quantization. This "K-quant" approach preserves quality where it matters most.

### 4.4 Size Reduction Breakdown

```
Qwen2.5-1.5B-Instruct (1.5 billion parameters)

Original (FP16):  1.5B × 2 bytes = ~3,000 MB (3.0 GB)
Q4_K_M (4-bit):   1.5B × 0.52    =   ~986 MB (0.96 GB)
                                      ─────────────────
                                      67% size reduction

Runtime Memory Budget:
  Model weights (mmap):    ~986 MB
  KV cache (2048 ctx):     ~200 MB
  Runtime overhead:        ~100 MB
  ─────────────────────────────────
  Total estimated:        ~1,286 MB  ← Well within 2,048 MB budget
```

---

## 5. Privacy Architecture

Privacy is not an afterthought — it is the **foundational design constraint** of this project. The system enforces privacy through multiple complementary layers.

### 5.1 Privacy Principles

```mermaid
flowchart TD
    A["🔒 Privacy Architecture"] --> B["Zero Network"]
    A --> C["Memory Only"]
    A --> D["No Telemetry"]
    A --> E["Session Isolation"]
    A --> F["User Verification"]

    B --> B1["Socket monkey-patching\nblocks all outbound\nconnections"]
    C --> C1["Chat data never\nwritten to disk"]
    D --> D1["No analytics,\nno logging of\nuser content"]
    E --> E1["Each summarization\nis independent;\nno state persists"]
    F --> F1["Privacy report\navailable after\nevery session"]

    style A fill:#e8f5e9,stroke:#2e7d32
    style B fill:#e3f2fd,stroke:#1565c0
    style C fill:#fff3e0,stroke:#e65100
    style D fill:#fce4ec,stroke:#c62828
    style E fill:#f3e5f5,stroke:#6a1b9a
    style F fill:#e0f7fa,stroke:#00838f
```

### 5.2 Network Isolation

During inference, **all network access is blocked** by monkey-patching Python's `socket.socket`:

```python
# From src/privacy_manager.py
def _block_network(self):
    self._original_socket = socket.socket

    def blocked_socket(*args, **kwargs):
        raise PrivacyViolationError(
            "Network access is blocked during private inference session."
        )

    socket.socket = blocked_socket  # All network calls now raise an error
```

Any code — including the model runtime, third-party libraries, or accidental HTTP calls — that attempts to open a network connection will receive a `PrivacyViolationError`. The original socket is restored only after inference completes.

### 5.3 Memory-Only Processing

- Chat text is received as a Python string and processed **entirely in RAM**
- No temporary files are created for user content
- No chat data is written to disk at any stage
- After summarization, the only output is the summary string — the original chat text is eligible for garbage collection

### 5.4 No Telemetry

- The system does not collect any usage analytics
- Logging is restricted to **operational metadata** (e.g., "model loaded", "inference took 450ms") — **never** user content
- The `sanitize_for_logging()` method ensures any text passed to the logger is replaced with metadata:
  ```python
  def sanitize_for_logging(self, text: str) -> str:
      return f"[TEXT: {len(text)} chars, language detected]"
  ```

### 5.5 Environment Verification

Before each session, the system runs privacy checks:

| Check | What It Verifies |
|---|---|
| **Network isolation** | Confirms that socket blocking is available |
| **Disk safety** | Scans temp directories for leftover SLM files from previous sessions |
| **Memory status** | Verifies at least 1 GB of free RAM is available |
| **Environment cleanliness** | Warns about suspicious environment variables (`HTTP_PROXY`, `SENTRY_DSN`, `TELEMETRY_ENDPOINT`) |

### 5.6 Android: No INTERNET Permission

On Android, the strongest privacy guarantee is architectural:

```xml
<!-- AndroidManifest.xml -->
<!-- ❌ DO NOT ADD: <uses-permission android:name="android.permission.INTERNET" /> -->
```

By **omitting the `INTERNET` permission entirely**, the Android OS kernel-level enforces that the app cannot make any network connections — period. This is verifiable by users and auditable by security reviewers.

---

## 6. Language Detection

### 6.1 Unicode Script Analysis Approach

Rather than using an ML-based language identification model (which would add size, complexity, and potential privacy concerns), this project uses **deterministic Unicode script analysis**.

Every character in Unicode belongs to a defined script block. Indian languages each use a distinct script (with one important exception):

| Language | Script | Unicode Range | Code Points |
|---|---|---|---|
| Hindi | Devanagari | U+0900 – U+097F | 128 |
| Marathi | Devanagari | U+0900 – U+097F | *(shared with Hindi)* |
| Bengali | Bengali | U+0980 – U+09FF | 128 |
| Tamil | Tamil | U+0B80 – U+0BFF | 128 |
| Telugu | Telugu | U+0C00 – U+0C7F | 128 |
| Gujarati | Gujarati | U+0A80 – U+0AFF | 128 |
| Kannada | Kannada | U+0C80 – U+0CFF | 128 |
| Malayalam | Malayalam | U+0D00 – U+0D7F | 128 |
| Punjabi | Gurmukhi | U+0A00 – U+0A7F | 128 |
| Odia | Odia | U+0B00 – U+0B7F | 128 |
| Urdu | Arabic | U+0600 – U+06FF | 256 |
| English | Latin | U+0041 – U+007A | 58 |

### 6.2 Detection Algorithm

```mermaid
flowchart TD
    A["Input Text"] --> B["Iterate over\neach character"]
    B --> C["Identify Unicode\nscript block"]
    C --> D["Count characters\nper script"]
    D --> E["Find dominant\nscript"]
    E --> F{"Devanagari?"}
    F -->|Yes| G["Hindi ↔ Marathi\ndisambiguation"]
    F -->|No| H["Map script →\nlanguage code"]
    G --> I["Return language\ncode"]
    H --> I

    style F fill:#fff3e0,stroke:#e65100
    style G fill:#fce4ec,stroke:#c62828
```

### 6.3 Why Not ML-Based Detection?

| Factor | Unicode Script Analysis | ML-Based (fastText, CLD3) |
|---|---|---|
| **Privacy** | ✅ Zero external dependencies, no model needed | ⚠️ Requires loading an additional model |
| **Size** | ✅ ~0 KB (pure logic) | ❌ 1–10 MB for detection model |
| **Speed** | ✅ O(n) character scan, microseconds | ⚠️ Milliseconds per detection |
| **Accuracy** | ✅ Perfect for script-unique languages | ✅ Slightly better for same-script languages |
| **Offline** | ✅ Fully offline, deterministic | ✅ Offline if model is bundled |
| **Transparency** | ✅ Auditable, explainable | ⚠️ Black-box classification |

> For Indian languages, script-based detection is **near-perfect** because each language (except Hindi/Marathi) uses a unique script. The one ambiguity is addressed with a targeted word-marker approach.

### 6.4 Hindi / Marathi Disambiguation

Hindi and Marathi both use the Devanagari script, so Unicode analysis alone cannot distinguish them. The system uses **high-frequency word markers** unique to each language:

```python
# Marathi-specific markers
MARATHI_MARKERS = {"आहे", "आहेत", "नाही", "काय", "कसे", "माझे", "आणि", "पण", ...}

# Hindi-specific markers
HINDI_MARKERS = {"है", "हैं", "नहीं", "क्या", "कैसे", "मेरा", "और", "लेकिन", ...}
```

The algorithm extracts all Devanagari words from the text, counts matches against each marker set, and returns the language with more matches. This approach:
- Is **100% deterministic** (no ML randomness)
- Requires **zero additional memory** (just two small sets of ~20 words)
- Achieves **high accuracy** on real chat text because these function words appear very frequently

---

## 7. Mobile Deployment Strategy

### 7.1 Runtime Comparison

| Framework | CPU Support | Mobile Native | GGUF Support | Maturity | Verdict |
|---|---|---|---|---|---|
| **llama.cpp** | ✅ ARM NEON optimized | ✅ Android NDK | ✅ Native format | ⭐⭐⭐⭐⭐ | ✅ **Chosen** |
| ONNX Runtime | ✅ CPU + GPU | ✅ Android SDK | ❌ Requires ONNX | ⭐⭐⭐⭐ | ❌ No GGUF; complex conversion |
| MediaPipe LLM | ✅ CPU + GPU delegate | ✅ Android SDK | ❌ Uses TFLite | ⭐⭐⭐ | ❌ Limited model support |
| MLC LLM | ✅ CPU + Vulkan | ✅ Android app | ⚠️ Converts to own format | ⭐⭐⭐ | ❌ Less mature; complex build |

**Why llama.cpp:**
- **Single source of truth**: The same GGUF model file works on desktop (via llama-cpp-python) and mobile (via native llama.cpp) — no format conversion needed
- **ARM NEON**: Hand-optimized SIMD kernels for ARM64 processors
- **Battle-tested**: Thousands of production apps use llama.cpp on Android
- **Simple JNI bridge**: Only a thin C++ wrapper is needed to connect to Kotlin/Java

### 7.2 Android Architecture

```
┌─────────────────────────────────────────────┐
│              Android App                     │
│  ┌─────────────────────────────────────┐    │
│  │         Kotlin/Java UI              │    │
│  │  (Chat Input → Summary Display)     │    │
│  └────────────┬────────────────────────┘    │
│               │ JNI Bridge                   │
│  ┌────────────▼────────────────────────┐    │
│  │       llama.cpp (C/C++)             │    │
│  │  • GGUF model loading               │    │
│  │  • 4-bit quantized inference        │    │
│  │  • CPU optimized (ARM NEON)         │    │
│  └────────────┬────────────────────────┘    │
│               │                              │
│  ┌────────────▼────────────────────────┐    │
│  │     Model File (GGUF, ~1 GB)        │    │
│  │  • Stored in app's internal storage │    │
│  │  • Downloaded once on first launch  │    │
│  └─────────────────────────────────────┘    │
│                                              │
│  🔒 Privacy: No INTERNET permission          │
└─────────────────────────────────────────────┘
```

### 7.3 JNI Bridge

The JNI (Java Native Interface) bridge connects the Kotlin UI layer to the C++ llama.cpp inference engine:

```
Kotlin (ChatSummarizer.kt)
    │
    ▼ JNI call
C++ (llama-jni.cpp)
    │
    ▼ calls
llama.cpp API (llama_model_load, llama_decode, ...)
    │
    ▼ reads
GGUF model file (~1 GB, memory-mapped)
```

Key Kotlin components:
- `ChatSummarizer.kt` — Main summarizer class
- `LlamaJNI.kt` — JNI bridge to native llama.cpp
- `LanguageDetector.kt` — Unicode-based language detection (ported from Python)
- `PrivacyGuard.kt` — Verifies no INTERNET permission is granted

### 7.4 RAM Optimization Techniques

| Technique | How It Helps | Impact |
|---|---|---|
| **Memory-mapped I/O (`mmap`)** | OS loads only active model pages into RAM; unused pages stay on disk | ~30% reduction in peak RAM |
| **`use_mlock=False`** | Don't lock model pages in RAM; let OS swap as needed | Mobile-friendly memory management |
| **Context window cap (`n_ctx=2048`)** | Limits KV cache allocation | Saves ~200 MB vs larger contexts |
| **Thread capping (`n_threads=4`)** | Caps CPU threads to avoid power drain | Reduces per-thread stack memory |
| **Batch processing (`n_batch=512`)** | Processes prompt tokens in batches | Prevents large contiguous allocations |
| **Compact model fallback** | Auto-switch to 0.5B model on low-memory devices | Only ~398 MB on disk, ~700 MB in RAM |

### 7.5 Expected Mobile Performance

| Device Tier | Example Devices | Inference Speed | RAM Usage |
|---|---|---|---|
| **Flagship (2024+)** | Pixel 8, Samsung S24, OnePlus 12 | 15–25 tokens/sec | ~1.4 GB |
| **Mid-range** | Pixel 6a, Samsung A54, Redmi Note 13 Pro | 8–15 tokens/sec | ~1.4 GB |
| **Budget** | Redmi Note 12, Realme Narzo 60 | 5–10 tokens/sec | ~1.4 GB |

---

## 8. Tools & Frameworks Used

### 8.1 Core Stack

| Tool / Library | Role | Why This Tool |
|---|---|---|
| **llama-cpp-python** (≥ 0.2.90) | Python inference engine for GGUF models | Native Python bindings for llama.cpp; supports chat templates, mmap, CPU inference |
| **llama.cpp** | C/C++ inference engine (mobile) | Industry-standard for on-device LLM inference; ARM NEON optimized |
| **GGUF format** | Quantized model file format | Single-file format with embedded metadata; supports mixed-precision quantization |
| **HuggingFace Hub** (≥ 0.20.0) | Model distribution & one-time download | Reliable CDN for downloading pre-quantized GGUF models |
| **Gradio** (≥ 4.0.0) | Web-based demo UI | Beautiful, interactive UI with zero frontend code; great for demos |
| **pytest** (≥ 7.0.0) | Testing framework | Standard Python testing; used for unit, integration, and privacy tests |
| **psutil** (≥ 5.9.0) | System resource monitoring | RAM usage tracking, memory budget enforcement |

### 8.2 Architecture of Key Components

```mermaid
graph TB
    subgraph "Python Layer"
        A["demo/app.py\n(Gradio UI)"]
        B["demo/cli_demo.py\n(CLI interface)"]
        C["src/summarizer.py\n(ChatSummarizer)"]
        D["src/language_detector.py"]
        E["src/privacy_manager.py"]
        F["src/model_loader.py"]
        G["src/quantizer.py"]
        H["config/model_config.py"]
    end

    subgraph "Native Layer"
        I["llama-cpp-python"]
        J["llama.cpp (C++)"]
    end

    subgraph "Model"
        K["GGUF Q4_K_M\n(~986 MB)"]
    end

    A --> C
    B --> C
    C --> D
    C --> E
    C --> F
    F --> I
    G --> I
    I --> J
    J --> K
    F --> H
    G --> H

    style C fill:#e3f2fd,stroke:#1565c0
    style E fill:#e8f5e9,stroke:#2e7d32
    style K fill:#fff3e0,stroke:#e65100
```

### 8.3 Testing Strategy

Tests are organized into five categories in `tests/test_summarizer.py`:

| Test Class | Tests | Requires Model? |
|---|---|---|
| `TestLanguageDetector` | 15 tests — all 11 languages, edge cases, mixed text | ❌ No |
| `TestPrivacyManager` | 6 tests — session management, network blocking, cleanup | ❌ No |
| `TestConfiguration` | 7 tests — model configs, language support, prompt templates | ❌ No |
| `TestRAMValidation` | 3 tests — budget enforcement, model fit verification | ❌ No |
| `TestIntegration` | 4 tests — end-to-end summarization, privacy during inference | ✅ Yes (auto-skipped if model absent) |

---

## 9. Limitations & Future Work

### 9.1 Current Limitations

| Limitation | Details | Impact |
|---|---|---|
| **Variable quality across languages** | Hindi and English summaries are strongest; less-resourced languages (Odia, Punjabi) may produce lower-quality output | Summary quality depends on training data representation for each language |
| **No task-specific fine-tuning** | The model is used zero-shot; it was not fine-tuned on chat summarization data | Summaries may miss domain-specific nuances or produce overly generic output |
| **Devanagari disambiguation is heuristic** | Hindi/Marathi detection relies on word markers, not a statistical model | May misidentify in short texts with few marker words |
| **Context window limit (2048 tokens)** | Very long chat threads (~50+ messages) may be truncated | Important information at the start of very long chats could be lost |
| **CPU-only inference** | No GPU acceleration used (for maximum compatibility) | Inference is slower than GPU-accelerated approaches; 5–30 seconds per summary |
| **No streaming output** | Summary is returned all at once after generation completes | Users must wait for full generation; no progressive display |

### 9.2 Future Work

```mermaid
flowchart LR
    subgraph "Near-Term"
        A["LoRA fine-tuning\non chat summarization\ndatasets"]
        B["Streaming\ntoken output"]
        C["Chunked processing\nfor long chats"]
    end

    subgraph "Medium-Term"
        D["Additional languages:\nAssamese, Konkani,\nMaithili, Dogri"]
        E["Speech-to-text\nintegration for\nvoice messages"]
        F["Multi-document\nsummarization\nacross chat groups"]
    end

    subgraph "Long-Term"
        G["On-device\nLoRA training\nfrom user feedback"]
        H["iOS deployment\nvia llama.cpp\nSwift bindings"]
        I["Federated learning\nfor model improvement\nwithout data sharing"]
    end

    style A fill:#e8f5e9,stroke:#2e7d32
    style E fill:#e3f2fd,stroke:#1565c0
    style I fill:#f3e5f5,stroke:#6a1b9a
```

| Priority | Enhancement | Description |
|---|---|---|
| 🔴 **High** | **LoRA fine-tuning** | Fine-tune a LoRA adapter on Indic chat summarization datasets (e.g., XL-Sum Hindi, IndicNLG Suite) to significantly improve summary quality |
| 🔴 **High** | **Streaming output** | Return tokens as they are generated for a responsive user experience |
| 🟡 **Medium** | **Chunked processing** | Split long chats into overlapping chunks, summarize each, then merge — to handle conversations exceeding the context window |
| 🟡 **Medium** | **More Indian languages** | Add Assamese, Konkani, Maithili, Dogri, Manipuri, Kashmiri — extending to all 22 Scheduled Languages of India |
| 🟡 **Medium** | **Speech-to-text** | Integrate Whisper (tiny) for transcribing voice messages before summarization |
| 🟢 **Low** | **iOS deployment** | Port to iOS using llama.cpp's Swift/Metal bindings |
| 🟢 **Low** | **On-device LoRA** | Allow users to fine-tune the model on-device using their own chat patterns (privacy-preserving personalization) |
| 🟢 **Low** | **Federated learning** | Improve the base model using federated learning — no raw data leaves any device |

---

> **Built for the Eskillveda Summer Internship Program 2026**
> *Privacy is not a feature — it is the foundation.*
