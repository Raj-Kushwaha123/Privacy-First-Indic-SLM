# 🏗️ Architecture Documentation

## Privacy-First Indic SLM — On-Device Chat Summarization

> **Version:** 1.0  
> **Last Updated:** June 2026  
> **Status:** Production-Ready Architecture

---

## Table of Contents

1. [System Architecture Overview](#1-system-architecture-overview)
2. [Component Architecture](#2-component-architecture)
3. [Data Flow](#3-data-flow)
4. [Module Descriptions](#4-module-descriptions)
5. [Privacy Model](#5-privacy-model)
6. [Mobile Architecture](#6-mobile-architecture)
7. [File Structure](#7-file-structure)

---

## 1. System Architecture Overview

The system implements a **fully on-device** chat summarization pipeline that supports 12 languages (11 Indian languages + English). All inference runs locally using a 4-bit quantized Small Language Model (SLM) with zero cloud dependency.

### 1.1 High-Level Pipeline

```mermaid
flowchart LR
    subgraph INPUT ["📥 Input Layer"]
        A["Chat Text\n(Multi-language)"]
    end

    subgraph DETECTION ["🌐 Language Detection"]
        B["Unicode Script\nAnalysis"]
        C["Script-to-Language\nMapping"]
        D["Hindi/Marathi\nDisambiguation"]
    end

    subgraph PROMPT ["📝 Prompt Construction"]
        E["Language-Specific\nInstruction Selection"]
        F["Summary Length\nConfiguration"]
        G["Chat Message\nFormatting"]
    end

    subgraph PRIVACY ["🔒 Privacy Boundary"]
        direction TB
        style PRIVACY fill:#1a1a2e,stroke:#e94560,stroke-width:3px,color:#fff
        H["Network Blocked\n(socket monkey-patch)"]
        subgraph INFERENCE ["🧠 Model Inference"]
            I["Qwen2.5-1.5B\nQ4_K_M GGUF"]
            J["llama-cpp-python\nCPU Inference"]
        end
        K["Memory-Only\nProcessing"]
    end

    subgraph OUTPUT ["📤 Output Layer"]
        L["Summary Text\n(Same Language)"]
        M["Metadata\n& Privacy Report"]
    end

    A --> B --> C --> D
    D --> E --> F --> G
    G --> H --> I --> J --> K
    K --> L
    K --> M
```

### 1.2 Architecture Principles

| Principle | Implementation |
|---|---|
| **Privacy by Design** | Network blocked during inference; no disk writes of user data |
| **On-Device First** | All processing via local GGUF model; no cloud API calls |
| **Multilingual Native** | Unicode-based detection; language-specific prompt templates |
| **Resource Constrained** | 4-bit quantization; 2 GB RAM budget; CPU-only inference |
| **Mobile Ready** | GGUF format + llama.cpp enables direct Android deployment |

---

## 2. Component Architecture

### 2.1 Class Diagram

```mermaid
classDiagram
    class ChatSummarizer {
        -ModelLoader model_loader
        -PrivacyManager privacy_manager
        -bool _ready
        +setup() dict
        +summarize(chat_text, language, summary_length, enforce_privacy) dict
        +summarize_messages(messages, language, summary_length) dict
        +get_status() dict
        +cleanup() void
        -_build_prompt(chat_text, language, summary_length) list
    }

    class ModelLoader {
        -str variant
        -dict config
        -Path model_path
        -Llama _model
        -bool _loaded
        +is_model_downloaded() bool
        +get_model_size_mb() float
        +download_model(force) Path
        +load_model() Llama
        +generate(prompt) str
        +generate_chat(messages) str
        +unload_model() void
        +get_model_info() dict
        -_check_ram_budget() void
        -_log_memory_usage() void
    }

    class LanguageDetector {
        +detect_language(text) str
        +detect_language_distribution(text) dict
        +get_language_name(lang_code) str
        +get_native_name(lang_code) str
        +is_supported_language(lang_code) bool
        -_identify_script(char) str
        -_count_script_chars(text) Counter
        -_distinguish_hindi_marathi(text) str
    }

    class PrivacyManager {
        -bool _network_blocked
        -bool _session_active
        -socket _original_socket
        -list _privacy_log
        +verify_environment() dict
        +private_session() ContextManager
        +get_privacy_report() dict
        +sanitize_for_logging(text) str
        +is_network_blocked bool
        +is_session_active bool
        -_block_network() void
        -_unblock_network() void
        -_check_network_isolation() bool
        -_check_disk_safety() bool
        -_check_memory_status() bool
        -_check_environment() bool
    }

    class ModelConfig {
        +dict MODEL_CONFIG
        +str ACTIVE_MODEL
        +Path MODELS_DIR
        +dict INFERENCE_CONFIG
        +int MAX_RAM_MB
        +dict SUPPORTED_LANGUAGES
        +str SYSTEM_PROMPT
        +dict SUMMARIZATION_PROMPTS
        +dict SUMMARY_LENGTH
        +get_model_path() Path
    }

    class Quantizer {
        +download_prebuilt_gguf(variant, quant_type) Path
        +quantize_from_source(model_name, quant_type, llama_cpp_path) Path
        +estimate_model_size(params_billion, quant_type) float
        +list_available_quant_types() dict
        +validate_model_for_mobile(model_path, max_ram_mb) dict
    }

    ChatSummarizer --> ModelLoader : owns
    ChatSummarizer --> PrivacyManager : owns
    ChatSummarizer --> LanguageDetector : uses
    ChatSummarizer --> ModelConfig : reads config
    ModelLoader --> ModelConfig : reads config
    LanguageDetector --> ModelConfig : reads languages
    Quantizer --> ModelConfig : reads config
    ModelLoader ..> Quantizer : model prepared by
```

### 2.2 Component Responsibilities

```mermaid
block-beta
    columns 3

    block:CORE["Core Pipeline"]:3
        A["ChatSummarizer\n━━━━━━━━━━\nOrchestrates the\nentire pipeline"]
    end

    block:SERVICES["Service Layer"]:3
        B["ModelLoader\n━━━━━━━━━━\nGGUF loading\n& inference"]
        C["LanguageDetector\n━━━━━━━━━━\nUnicode script\nanalysis"]
        D["PrivacyManager\n━━━━━━━━━━\nNetwork blocking\n& session mgmt"]
    end

    block:SUPPORT["Support Layer"]:3
        E["ModelConfig\n━━━━━━━━━━\nAll configuration\n& prompts"]
        F["Quantizer\n━━━━━━━━━━\nModel conversion\n& validation"]
        G["Demo Apps\n━━━━━━━━━━\nGradio UI\n& CLI"]
    end

    A --> B
    A --> C
    A --> D
    B --> E
    C --> E
    F --> E
```

---

## 3. Data Flow

### 3.1 Sequence Diagram — Summarization Request

```mermaid
sequenceDiagram
    actor User
    participant UI as Demo UI<br/>(Gradio / CLI)
    participant CS as ChatSummarizer
    participant LD as LanguageDetector
    participant PM as PrivacyManager
    participant ML as ModelLoader
    participant LLM as Qwen2.5 GGUF<br/>(llama.cpp)

    User->>UI: Paste chat text
    UI->>CS: summarize(chat_text, language=None, length="medium")

    Note over CS: Step 1 — Language Detection
    CS->>LD: detect_language(chat_text)
    LD->>LD: _count_script_chars(text)
    LD->>LD: Identify dominant script
    alt Devanagari detected
        LD->>LD: _distinguish_hindi_marathi(text)
    end
    LD-->>CS: language_code (e.g., "hi")

    CS->>LD: detect_language_distribution(chat_text)
    LD-->>CS: {hi: 0.7, en: 0.3}

    Note over CS: Step 2 — Prompt Construction
    CS->>CS: _build_prompt(chat_text, "hi", "medium")
    CS->>CS: Select Hindi summarization instruction
    CS->>CS: Format system + user messages

    Note over CS,LLM: Step 3 — Privacy-Protected Inference
    rect rgb(40, 0, 0)
        Note over PM,LLM: 🔒 PRIVACY BOUNDARY — Network Blocked
        CS->>PM: private_session().__enter__()
        PM->>PM: _block_network()
        PM->>PM: socket.socket = blocked_socket

        CS->>ML: generate_chat(messages, max_tokens=300)
        ML->>LLM: create_chat_completion(messages)
        LLM->>LLM: On-device inference (CPU)
        LLM-->>ML: Generated summary text
        ML-->>CS: summary string

        CS->>PM: private_session().__exit__()
        PM->>PM: _unblock_network()
        PM->>PM: Restore original socket
    end

    Note over CS: Step 4 — Response Assembly
    CS->>PM: get_privacy_report()
    PM-->>CS: Privacy status + guarantees

    CS-->>UI: Result dict with summary,<br/>language, timing, privacy report
    UI-->>User: Display summary + stats
```

### 3.2 Data Flow Summary Table

| Step | Component | Input | Output | Privacy |
|---|---|---|---|---|
| 1 | `LanguageDetector` | Raw chat text | Language code (`hi`, `bn`, etc.) | ✅ Offline Unicode analysis |
| 2 | `ChatSummarizer` | Language code + chat text | Formatted prompt messages | ✅ In-memory only |
| 3 | `PrivacyManager` | — | Network blocked | ✅ Socket monkey-patched |
| 4 | `ModelLoader` → `llama.cpp` | Prompt messages | Summary text | ✅ Local CPU inference |
| 5 | `PrivacyManager` | — | Network restored | ✅ Session cleanup |
| 6 | `ChatSummarizer` | Summary + metadata | Result dictionary | ✅ No data persisted |

### 3.3 Privacy Boundary Visualization

```mermaid
flowchart TB
    subgraph UNTRUSTED ["🌐 Untrusted Zone (Network)"]
        style UNTRUSTED fill:#ffebee,stroke:#c62828,stroke-width:2px
        HF["HuggingFace Hub\n(One-time model download)"]
    end

    subgraph DEVICE ["📱 Device Boundary"]
        style DEVICE fill:#e8f5e9,stroke:#2e7d32,stroke-width:3px

        subgraph STORAGE ["💾 Local Storage"]
            MODEL["GGUF Model File\n(~1 GB on disk)"]
        end

        subgraph MEMORY ["🧠 Memory-Only Zone"]
            style MEMORY fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
            CHAT["User Chat Data"]
            PROMPT["Constructed Prompt"]
            SUMMARY["Generated Summary"]
            KV["KV Cache"]
        end

        subgraph PROTECTED ["🔒 Privacy-Protected Session"]
            style PROTECTED fill:#fff3e0,stroke:#e65100,stroke-width:2px
            INF["Model Inference\n(Network BLOCKED)"]
        end
    end

    HF -->|"Download once\n(with consent)"| MODEL
    MODEL -->|"mmap load"| INF
    CHAT -->|"In-memory"| PROMPT
    PROMPT --> INF
    INF --> SUMMARY
    INF --> KV

    CHAT -.-x|"❌ Never written\nto disk"| STORAGE
    CHAT -.-x|"❌ Never sent\nto network"| UNTRUSTED
```

---

## 4. Module Descriptions

### 4.1 `config/model_config.py` — Configuration Management

**Purpose:** Centralized configuration hub for model parameters, language definitions, inference settings, and prompt templates.

```mermaid
mindmap
    root((model_config.py))
        MODEL_CONFIG
            primary: Qwen2.5-1.5B
                Q4_K_M quantization
                986 MB estimated
                2048 context length
            compact: Qwen2.5-0.5B
                Q4_K_M quantization
                398 MB estimated
                2048 context length
        INFERENCE_CONFIG
            n_ctx: 2048
            n_threads: 4
            n_gpu_layers: 0
            temperature: 0.3
            top_p: 0.9
        SUPPORTED_LANGUAGES
            Primary: hi, bn, ta, te, mr, en
            Supported: gu, kn, ml, ur
            Basic: pa, or
        PROMPT_TEMPLATES
            SYSTEM_PROMPT
            12 language-specific prompts
            3 summary length presets
```

| Config Key | Type | Description |
|---|---|---|
| `MODEL_CONFIG` | `dict` | Model variants with HF repo, filename, size, quantization details |
| `ACTIVE_MODEL` | `str` | Active variant (`"primary"` or `"compact"`), configurable via `SLM_MODEL_VARIANT` env var |
| `INFERENCE_CONFIG` | `dict` | llama.cpp inference parameters: context window, threads, sampling |
| `MAX_RAM_MB` | `int` | RAM budget cap — hard-coded to `2048` (2 GB) |
| `SUPPORTED_LANGUAGES` | `dict` | 12 languages with Unicode ranges, script names, support levels |
| `SUMMARIZATION_PROMPTS` | `dict` | Native-language instructions for summarization per language |
| `SUMMARY_LENGTH` | `dict` | Three presets (`short`/`medium`/`detailed`) with token limits |

### 4.2 `src/language_detector.py` — Unicode-Based Language Detection

**Purpose:** Fast, offline-only language detection using Unicode script analysis. Zero ML dependencies — purely rule-based.

```mermaid
flowchart TD
    INPUT["Input Text"] --> SCAN["Scan each character"]
    SCAN --> IDENTIFY["_identify_script(char)\nMatch Unicode code point\nto script range"]

    IDENTIFY --> COUNT["_count_script_chars()\nAggregate per-script counts"]
    COUNT --> DOMINANT["Find dominant script\n(most_common)"]

    DOMINANT --> CHECK{Dominant script?}

    CHECK -->|Devanagari| DISAMBIG["_distinguish_hindi_marathi()\nMatch word markers"]
    DISAMBIG --> HINDI_MARKERS["Hindi markers:\nहै, हैं, नहीं, क्या..."]
    DISAMBIG --> MARATHI_MARKERS["Marathi markers:\nआहे, आहेत, नाही, काय..."]

    HINDI_MARKERS --> SCORE["Compare scores"]
    MARATHI_MARKERS --> SCORE
    SCORE -->|Hindi wins| HI["Return 'hi'"]
    SCORE -->|Marathi wins| MR["Return 'mr'"]

    CHECK -->|Bengali| BN["Return 'bn'"]
    CHECK -->|Tamil| TA["Return 'ta'"]
    CHECK -->|Telugu| TE["Return 'te'"]
    CHECK -->|Gujarati| GU["Return 'gu'"]
    CHECK -->|Kannada| KN["Return 'kn'"]
    CHECK -->|Malayalam| ML["Return 'ml'"]
    CHECK -->|Gurmukhi| PA["Return 'pa'"]
    CHECK -->|Odia| OR["Return 'or'"]
    CHECK -->|Arabic| UR["Return 'ur'"]
    CHECK -->|Latin| EN["Return 'en'"]
    CHECK -->|None detected| EN
```

**Supported Unicode Ranges:**

| Script | Range | Languages |
|---|---|---|
| Devanagari | `U+0900–U+097F` | Hindi, Marathi |
| Bengali | `U+0980–U+09FF` | Bengali |
| Gurmukhi | `U+0A00–U+0A7F` | Punjabi |
| Gujarati | `U+0A80–U+0AFF` | Gujarati |
| Odia | `U+0B00–U+0B7F` | Odia |
| Tamil | `U+0B80–U+0BFF` | Tamil |
| Telugu | `U+0C00–U+0C7F` | Telugu |
| Kannada | `U+0C80–U+0CFF` | Kannada |
| Malayalam | `U+0D00–U+0D7F` | Malayalam |
| Arabic | `U+0600–U+06FF` | Urdu |
| Latin | `U+0041–U+007A` | English |

### 4.3 `src/privacy_manager.py` — Privacy Enforcement

**Purpose:** Enforces five privacy guarantees through runtime controls, socket-level network blocking, and session management.

```mermaid
stateDiagram-v2
    [*] --> Idle: PrivacyManager()

    Idle --> Verifying: verify_environment()
    Verifying --> Idle: checks complete

    Idle --> SessionActive: private_session().__enter__()

    state SessionActive {
        [*] --> NetworkBlocked: _block_network()
        NetworkBlocked --> Processing: Inference runs
        Processing --> NetworkBlocked: More inference
        Note right of NetworkBlocked: socket.socket = blocked_socket\nAny network call raises\nPrivacyViolationError
    }

    SessionActive --> Cleanup: __exit__()
    Cleanup --> Idle: _unblock_network()\nRestore original socket

    SessionActive --> ErrorCleanup: Exception raised
    ErrorCleanup --> Idle: finally: _unblock_network()

    Note right of Idle: Network available\nSession inactive
    Note right of SessionActive: Network BLOCKED\nSession active
```

**Key Methods:**

| Method | Behavior |
|---|---|
| `private_session()` | Context manager — blocks network on enter, restores on exit |
| `_block_network()` | Replaces `socket.socket` with a function that raises `PrivacyViolationError` |
| `_unblock_network()` | Restores original `socket.socket` from saved reference |
| `verify_environment()` | Checks network isolation, disk safety, memory, suspicious env vars |
| `sanitize_for_logging()` | Strips user content; logs only metadata (e.g., `[TEXT: 245 chars]`) |
| `get_privacy_report()` | Returns structured report with status and guarantee list |

### 4.4 `src/model_loader.py` — GGUF Model Management

**Purpose:** Handles one-time model download, memory-mapped loading, RAM budget enforcement, and inference execution via `llama-cpp-python`.

```mermaid
flowchart TD
    subgraph DOWNLOAD ["One-Time Download (Network Required)"]
        style DOWNLOAD fill:#fff3e0,stroke:#e65100
        DL1["Check if model exists locally"]
        DL2["Download from HuggingFace Hub"]
        DL3["Save to models/ directory"]
        DL1 -->|Not found| DL2 --> DL3
        DL1 -->|Found| SKIP["Skip download"]
    end

    subgraph LOAD ["Model Loading (Offline)"]
        style LOAD fill:#e8f5e9,stroke:#2e7d32
        L1["_check_ram_budget()\nVerify estimated_size * 1.5 ≤ 2GB"]
        L2["Initialize Llama()\nmodel_path, n_ctx=2048,\nn_threads=4, use_mmap=True"]
        L3["_log_memory_usage()\nReport RSS and system memory"]
        L1 --> L2 --> L3
    end

    subgraph INFERENCE ["Inference"]
        style INFERENCE fill:#e3f2fd,stroke:#1565c0
        I1["generate_chat(messages)\nChat completion API"]
        I2["generate(prompt)\nRaw text completion"]
    end

    subgraph CLEANUP ["Cleanup"]
        C1["unload_model()\ndel model, gc"]
    end

    DOWNLOAD --> LOAD --> INFERENCE
    INFERENCE --> CLEANUP
```

**Model Variants:**

| Property | Primary (1.5B) | Compact (0.5B) |
|---|---|---|
| **Model** | Qwen2.5-1.5B-Instruct | Qwen2.5-0.5B-Instruct |
| **Quantization** | Q4_K_M (4-bit) | Q4_K_M (4-bit) |
| **File Size** | ~986 MB | ~398 MB |
| **Est. Runtime RAM** | ~1,579 MB | ~697 MB |
| **Context Length** | 2,048 tokens | 2,048 tokens |
| **Use Case** | Best quality | Ultra-low memory |

### 4.5 `src/summarizer.py` — Summarization Pipeline

**Purpose:** Core orchestrator that ties together language detection, prompt building, privacy-protected inference, and result assembly.

```mermaid
flowchart TD
    ENTRY["summarize(chat_text, language, summary_length, enforce_privacy)"]

    ENTRY --> READY_CHECK{"_ready?"}
    READY_CHECK -->|No| ERROR["RuntimeError:\nCall setup() first"]
    READY_CHECK -->|Yes| LANG_CHECK{"language\nprovided?"}

    LANG_CHECK -->|No| AUTO["detect_language(chat_text)"]
    LANG_CHECK -->|Yes| USE_LANG["Use provided language"]
    AUTO --> DIST["detect_language_distribution(chat_text)"]
    USE_LANG --> DIST

    DIST --> BUILD["_build_prompt()\n1. Select language-specific instruction\n2. Select length instruction\n3. Format system + user messages"]

    BUILD --> PRIV_CHECK{"enforce_privacy?"}

    PRIV_CHECK -->|Yes| PRIVATE["with privacy_manager.private_session():\n  🔒 Network BLOCKED\n  model_loader.generate_chat(messages)\n  🔓 Network RESTORED"]

    PRIV_CHECK -->|No| OPEN["model_loader.generate_chat(messages)\n(No privacy wrapper)"]

    PRIVATE --> RESULT["Assemble result dict:\n• summary text\n• language info\n• inference_time_ms\n• privacy_report"]

    OPEN --> RESULT

    RESULT --> RETURN["Return result"]
```

**Prompt Template Structure:**

```
┌──────────────────────────────────────────────────┐
│ SYSTEM MESSAGE                                    │
│ "You are a privacy-focused multilingual           │
│  assistant that summarizes chat conversations.    │
│  You run entirely on-device..."                   │
├──────────────────────────────────────────────────┤
│ USER MESSAGE                                      │
│ {Language-specific instruction}                   │
│ {Summary length instruction}                      │
│                                                    │
│ --- Chat Start ---                                │
│ {Full chat conversation text}                     │
│ --- Chat End ---                                  │
└──────────────────────────────────────────────────┘
```

### 4.6 `src/quantizer.py` — Model Quantization

**Purpose:** Provides two paths for obtaining quantized models — downloading pre-built GGUFs (recommended) or quantizing from source using llama.cpp.

```mermaid
flowchart LR
    subgraph RECOMMENDED ["✅ Recommended Path"]
        style RECOMMENDED fill:#e8f5e9,stroke:#2e7d32
        R1["download_prebuilt_gguf()"] --> R2["HuggingFace Hub\nhf_hub_download()"]
        R2 --> R3["Pre-quantized\nQ4_K_M GGUF"]
    end

    subgraph ADVANCED ["🔧 Advanced Path"]
        style ADVANCED fill:#fff3e0,stroke:#e65100
        A1["quantize_from_source()"] --> A2["Step 1: Convert\nHF → GGUF (FP16)"]
        A2 --> A3["Step 2: Quantize\nFP16 → Q4_K_M"]
        A3 --> A4["Custom quantized\nGGUF"]
    end

    subgraph VALIDATION ["✔️ Validation"]
        V1["validate_model_for_mobile()"]
        V2["Check: size × 1.5 + 100 ≤ 2048 MB"]
        V1 --> V2
    end

    R3 --> V1
    A4 --> V1
```

**Supported Quantization Types:**

| Type | Bits | Size Factor | Description |
|---|---|---|---|
| `Q2_K` | 2 | 0.30× | Smallest, lowest quality |
| `Q3_K_M` | 3 | 0.40× | Small, moderate quality |
| `Q4_0` | 4 | 0.50× | 4-bit, basic |
| **`Q4_K_M`** | **4** | **0.52×** | **4-bit, recommended** ⭐ |
| `Q5_K_M` | 5 | 0.63× | 5-bit, good quality |
| `Q6_K` | 6 | 0.75× | 6-bit, near-original |
| `Q8_0` | 8 | 1.00× | 8-bit, best quality |

---

## 5. Privacy Model

### 5.1 Threat Model

```mermaid
flowchart TB
    subgraph THREATS ["⚠️ Threat Vectors"]
        T1["🌐 Network Exfiltration\nChat data sent to remote server"]
        T2["💾 Disk Persistence\nChat data written to temp files"]
        T3["📊 Telemetry Leakage\nUsage analytics capture content"]
        T4["🔗 Dependency Hijack\nMalicious library phones home"]
        T5["📋 Log Exposure\nUser content appears in logs"]
    end

    subgraph MITIGATIONS ["🛡️ Mitigations"]
        M1["Socket monkey-patching\nblocks ALL outbound connections"]
        M2["In-memory-only processing\nNo disk I/O for user data"]
        M3["No telemetry endpoints\nEnv var scanning"]
        M4["Network blocked during\nentire inference session"]
        M5["sanitize_for_logging()\nStrips content, logs only metadata"]
    end

    T1 --> M1
    T2 --> M2
    T3 --> M3
    T4 --> M4
    T5 --> M5
```

### 5.2 Privacy Guarantees

| # | Guarantee | Enforcement Mechanism | Verification |
|---|---|---|---|
| 1 | **Zero Network** | `socket.socket` replaced with `blocked_socket()` during inference; any outbound call raises `PrivacyViolationError` | `test_private_session` — attempts socket creation, expects exception |
| 2 | **Memory Only** | Chat data exists only in Python variables; never passed to `open()`, `write()`, or any disk API | Code audit; `_check_disk_safety()` scans for leftover temp files |
| 3 | **Session Isolation** | Each `private_session()` context is independent; state is not carried between sessions | `test_session_cleanup_on_error` — verifies cleanup even after exceptions |
| 4 | **No Telemetry** | No analytics SDK; `_check_environment()` flags suspicious env vars (`SENTRY_DSN`, `TELEMETRY_ENDPOINT`, proxy vars) | Environment verification at startup |
| 5 | **User Control** | `get_privacy_report()` returns real-time status; `verify_environment()` provides audit-able checks | API returns structured privacy status at any time |
| 6 | **Log Sanitization** | `sanitize_for_logging()` converts content to `[TEXT: N chars, language detected]` | `test_sanitize_for_logging` — verifies no content leakage |

### 5.3 Privacy Enforcement Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant PM as PrivacyManager
    participant Sock as socket module
    participant LLM as Model Inference

    Note over PM: Session Start
    App->>PM: private_session().__enter__()
    PM->>PM: _session_active = True
    PM->>PM: Save original socket.socket
    PM->>Sock: Replace socket.socket = blocked_socket
    Sock-->>PM: ✅ Network blocked

    Note over PM,LLM: Inference Phase (Network Inaccessible)
    App->>LLM: generate_chat(messages)

    alt Any library tries network access
        LLM->>Sock: socket.socket()
        Sock-->>LLM: ❌ PrivacyViolationError!
    end

    LLM-->>App: Summary result

    Note over PM: Session End
    App->>PM: private_session().__exit__()
    PM->>Sock: Restore original socket.socket
    PM->>PM: _session_active = False
    Sock-->>PM: ✅ Network restored

    Note over PM: Cleanup guaranteed even on exceptions<br/>(via try/finally in context manager)
```

---

## 6. Mobile Architecture

### 6.1 Android Stack Diagram

```mermaid
flowchart TB
    subgraph ANDROID ["📱 Android Application"]
        direction TB

        subgraph UI_LAYER ["Presentation Layer"]
            style UI_LAYER fill:#e3f2fd,stroke:#1565c0
            UI["MainActivity.kt\n━━━━━━━━━━\nChat input field\nSummary display\nLanguage selector"]
        end

        subgraph LOGIC_LAYER ["Business Logic Layer (Kotlin)"]
            style LOGIC_LAYER fill:#e8f5e9,stroke:#2e7d32
            CS_KT["ChatSummarizer.kt\n━━━━━━━━━━\nOrchestrates pipeline"]
            LD_KT["LanguageDetector.kt\n━━━━━━━━━━\nUnicode analysis\n(Kotlin port)"]
            PG_KT["PrivacyGuard.kt\n━━━━━━━━━━\nVerify no INTERNET\npermission"]
        end

        subgraph JNI_LAYER ["JNI Bridge"]
            style JNI_LAYER fill:#fff3e0,stroke:#e65100
            JNI["LlamaJNI.kt\n━━━━━━━━━━\nKotlin ↔ C++ bridge\nnative method declarations"]
            JNI_CPP["llama-jni.cpp\n━━━━━━━━━━\nJNI native implementations\nModel load / inference calls"]
        end

        subgraph NATIVE_LAYER ["Native Engine (C/C++)"]
            style NATIVE_LAYER fill:#fce4ec,stroke:#c62828
            LLAMA["llama.cpp\n━━━━━━━━━━\nGGUF model loading\n4-bit quantized inference\nARM NEON optimized"]
            GGML["ggml\n━━━━━━━━━━\nTensor operations\nCPU-optimized kernels"]
        end

        subgraph STORAGE_LAYER ["Storage"]
            style STORAGE_LAYER fill:#f3e5f5,stroke:#7b1fa2
            GGUF_FILE["GGUF Model (~1 GB)\n━━━━━━━━━━\nInternal app storage\nor /sdcard/Download/"]
        end

        UI --> CS_KT
        CS_KT --> LD_KT
        CS_KT --> PG_KT
        CS_KT --> JNI
        JNI --> JNI_CPP
        JNI_CPP --> LLAMA
        LLAMA --> GGML
        LLAMA --> GGUF_FILE
    end

    subgraph PRIVACY_ANDROID ["🔒 Android Privacy Enforcement"]
        style PRIVACY_ANDROID fill:#1a1a2e,color:#fff,stroke:#e94560,stroke-width:2px
        NO_INET["❌ No INTERNET permission\nin AndroidManifest.xml"]
        NO_SHARE["❌ No data sharing\nor content providers"]
        LOCAL["✅ All inference\non-device via llama.cpp"]
    end

    ANDROID ~~~ PRIVACY_ANDROID
```

### 6.2 JNI Bridge Design

```mermaid
sequenceDiagram
    participant Kotlin as Kotlin Layer<br/>(LlamaJNI.kt)
    participant JNI as JNI Bridge<br/>(llama-jni.cpp)
    participant LlamaCpp as llama.cpp<br/>(C/C++)
    participant Model as GGUF Model<br/>(on disk)

    Note over Kotlin,Model: Model Loading
    Kotlin->>JNI: loadModel(modelPath, nCtx, nThreads)
    JNI->>LlamaCpp: llama_model_load(path, params)
    LlamaCpp->>Model: mmap() model file
    Model-->>LlamaCpp: Memory-mapped GGUF
    LlamaCpp-->>JNI: model_ptr (native pointer)
    JNI-->>Kotlin: model handle (long)

    Note over Kotlin,Model: Inference
    Kotlin->>JNI: generateChat(handle, prompt, maxTokens)
    JNI->>LlamaCpp: llama_decode() + llama_sample()
    loop Token Generation
        LlamaCpp->>LlamaCpp: Sample next token
        LlamaCpp->>LlamaCpp: Check stop conditions
    end
    LlamaCpp-->>JNI: char* result
    JNI-->>Kotlin: String summary

    Note over Kotlin,Model: Cleanup
    Kotlin->>JNI: unloadModel(handle)
    JNI->>LlamaCpp: llama_free(model_ptr)
    LlamaCpp-->>JNI: freed
    JNI-->>Kotlin: void
```

### 6.3 Memory Management Strategy

```mermaid
flowchart TD
    subgraph BUDGET ["📊 2 GB RAM Budget"]
        direction LR
        MODEL_MEM["Model Weights\n~1.0 GB\n(mmap'd)"]
        KV_CACHE["KV Cache\n~200-400 MB\n(n_ctx dependent)"]
        OVERHEAD["Runtime Overhead\n~100 MB\n(JVM + native)"]
        SYSTEM["System Reserve\n~300-500 MB"]
    end

    subgraph STRATEGIES ["🧠 Memory Optimization Strategies"]
        S1["✅ mmap model loading\n   Reduces peak RAM ~30%\n   OS can page out unused weights"]
        S2["✅ use_mlock = false\n   Don't lock model in RAM\n   Mobile-friendly paging"]
        S3["✅ Reduced n_ctx = 1024\n   Halves KV cache memory\n   Acceptable for chat summaries"]
        S4["✅ n_gpu_layers = 0\n   CPU-only inference\n   No GPU memory needed"]
        S5["✅ Compact model fallback\n   0.5B model uses ~400 MB\n   For devices with < 3 GB RAM"]
    end

    subgraph MONITORING ["📈 Runtime Monitoring"]
        M1["ActivityManager.MemoryInfo\n→ availableMB check"]
        M2["Low memory?\n→ Switch to compact model"]
        M3["Post-inference\n→ unload_model() to free RAM"]
    end

    BUDGET --> STRATEGIES --> MONITORING
```

**Performance Expectations by Device Tier:**

| Device Tier | Example Devices | Inference Speed | RAM Usage | Recommended Model |
|---|---|---|---|---|
| 🟢 Flagship (2024+) | Pixel 8, Samsung S24 | 15–25 tok/sec | ~1.4 GB | Primary (1.5B) |
| 🟡 Mid-range | Pixel 6a, Samsung A54 | 8–15 tok/sec | ~1.4 GB | Primary (1.5B) |
| 🟠 Budget | Redmi Note 12 | 5–10 tok/sec | ~1.4 GB | Primary (1.5B) |
| 🔴 Ultra-budget (< 3 GB RAM) | Entry-level devices | 10–20 tok/sec | ~0.7 GB | Compact (0.5B) |

---

## 7. File Structure

```
SLM/
├── 📁 config/                          # Configuration layer
│   ├── __init__.py                     # Package init
│   └── model_config.py                 # ⭐ Central config: model params, languages,
│                                       #    inference settings, prompt templates,
│                                       #    RAM budget (2 GB), summary length presets
│
├── 📁 src/                             # Core source modules
│   ├── __init__.py                     # Package init
│   ├── language_detector.py            # 🌐 Unicode-based language detection
│   │                                   #    11 Indian scripts + English
│   │                                   #    Hindi/Marathi disambiguation
│   │                                   #    Zero ML dependencies
│   ├── privacy_manager.py              # 🔒 Privacy enforcement engine
│   │                                   #    Socket-level network blocking
│   │                                   #    Private session context manager
│   │                                   #    Environment verification
│   │                                   #    Log sanitization
│   ├── model_loader.py                 # 🧠 GGUF model management
│   │                                   #    HuggingFace download (one-time)
│   │                                   #    Memory-mapped loading (mmap)
│   │                                   #    RAM budget enforcement
│   │                                   #    Chat completion + raw generation
│   ├── summarizer.py                   # ✨ Core summarization pipeline
│   │                                   #    Orchestrates all components
│   │                                   #    Language-aware prompt building
│   │                                   #    Privacy-protected inference
│   │                                   #    Includes sample chat data
│   └── quantizer.py                    # 🔧 Model quantization toolkit
│                                       #    Pre-built GGUF download
│                                       #    Source-to-GGUF conversion
│                                       #    Mobile validation
│                                       #    CLI interface
│
├── 📁 demo/                            # Demo applications
│   ├── __init__.py                     # Package init
│   ├── app.py                          # 🖥️ Gradio web UI demo
│   │                                   #    Interactive chat summarizer
│   │                                   #    Model loading controls
│   │                                   #    Sample chat loader
│   │                                   #    System info dashboard
│   └── cli_demo.py                     # ⌨️ CLI demo interface
│                                       #    Interactive mode with commands
│                                       #    File-based summarization
│                                       #    Sample chat testing
│
├── 📁 mobile/                          # Mobile deployment
│   └── README.md                       # 📱 Android deployment guide
│                                       #    llama.cpp NDK build steps
│                                       #    JNI bridge architecture
│                                       #    Kotlin integration code
│                                       #    Performance optimization tips
│
├── 📁 tests/                           # Test suite
│   └── test_summarizer.py              # 🧪 Comprehensive tests
│                                       #    Language detection (11 languages)
│                                       #    Privacy enforcement
│                                       #    Configuration validation
│                                       #    RAM budget compliance
│                                       #    Integration tests (model-dependent)
│
├── 📁 models/                          # Model storage (gitignored)
│   └── *.gguf                          # Downloaded GGUF model files
│
├── 📁 docs/                            # Documentation
│   └── architecture.md                 # 📐 This file
│
└── requirements.txt                    # 📦 Python dependencies
                                        #    llama-cpp-python ≥ 0.2.90
                                        #    gradio ≥ 4.0.0
                                        #    huggingface-hub ≥ 0.20.0
                                        #    psutil ≥ 5.9.0
                                        #    pytest ≥ 7.0.0
```

### Dependency Graph

```mermaid
flowchart BT
    subgraph EXTERNAL ["External Dependencies"]
        LLAMA_CPP["llama-cpp-python\n(Inference engine)"]
        HF_HUB["huggingface-hub\n(Model download)"]
        GRADIO["gradio\n(Web UI)"]
        PSUTIL["psutil\n(System monitoring)"]
        PYTEST["pytest\n(Testing)"]
    end

    subgraph INTERNAL ["Internal Modules"]
        CONFIG["config/model_config.py"]
        LD["src/language_detector.py"]
        PM["src/privacy_manager.py"]
        ML["src/model_loader.py"]
        SUM["src/summarizer.py"]
        QT["src/quantizer.py"]
        APP["demo/app.py"]
        CLI["demo/cli_demo.py"]
        TEST["tests/test_summarizer.py"]
    end

    CONFIG --> LD
    CONFIG --> ML
    CONFIG --> QT
    CONFIG --> SUM
    CONFIG --> APP
    CONFIG --> CLI
    CONFIG --> TEST

    LD --> SUM
    LD --> APP
    LD --> CLI

    PM --> SUM
    PM --> APP
    PM --> TEST

    ML --> SUM

    SUM --> APP
    SUM --> CLI
    SUM --> TEST

    ML -.-> LLAMA_CPP
    ML -.-> HF_HUB
    QT -.-> HF_HUB
    APP -.-> GRADIO
    PM -.-> PSUTIL
    ML -.-> PSUTIL
    TEST -.-> PYTEST
```

---

> **Document End** — This architecture is designed for privacy-first, on-device deployment with zero cloud dependency during inference.
