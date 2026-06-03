# 📱 Mobile Deployment Guide

Deploy the Privacy-First Indic SLM on Android using llama.cpp for on-device inference.

---

## Architecture Overview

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
│  │  • CPU optimized (NEON/ARM)         │    │
│  └────────────┬────────────────────────┘    │
│               │                              │
│  ┌────────────▼────────────────────────┐    │
│  │     Model File (GGUF, ~1GB)         │    │
│  │  • Stored in app's internal storage │    │
│  │  • Downloaded once on first launch  │    │
│  └─────────────────────────────────────┘    │
│                                              │
│  🔒 Privacy: No internet during inference    │
└─────────────────────────────────────────────┘
```

---

## Prerequisites

- Android Studio (Arctic Fox or later)
- Android NDK (r25 or later)
- CMake 3.22+
- Device with 3+ GB RAM (2GB for model + 1GB for system)
- Android 8.0+ (API 26+)

---

## Step 1: Set Up llama.cpp for Android

### 1.1 Clone llama.cpp

```bash
git clone https://github.com/ggerganov/llama.cpp.git
cd llama.cpp
```

### 1.2 Build for Android

```bash
# Set your NDK path
export ANDROID_NDK=/path/to/android-ndk

# Build for ARM64 (most modern Android devices)
mkdir build-android && cd build-android
cmake .. \
    -DCMAKE_TOOLCHAIN_FILE=$ANDROID_NDK/build/cmake/android.toolchain.cmake \
    -DANDROID_ABI=arm64-v8a \
    -DANDROID_PLATFORM=android-26 \
    -DCMAKE_BUILD_TYPE=Release \
    -DGGML_OPENMP=OFF \
    -DGGML_LLAMAFILE=OFF

cmake --build . --config Release -j$(nproc)
```

### 1.3 Use the Official Android Example

llama.cpp includes an official Android example app:

```bash
# Navigate to the Android example
cd llama.cpp/examples/llama.android

# Open in Android Studio
# File → Open → select this directory
```

---

## Step 2: Prepare the Model

### 2.1 Download the Pre-Quantized Model

```bash
# Using the Python quantizer script
python -m src.quantizer download --variant primary

# Or manually using huggingface-cli
pip install huggingface-hub
huggingface-cli download Qwen/Qwen2.5-1.5B-Instruct-GGUF \
    qwen2.5-1.5b-instruct-q4_k_m.gguf \
    --local-dir ./models
```

### 2.2 Transfer to Device

```bash
# Push model to device storage
adb push models/qwen2.5-1.5b-instruct-q4_k_m.gguf \
    /sdcard/Download/

# Or bundle in APK assets (increases APK size significantly)
# Place in: app/src/main/assets/
```

---

## Step 3: Android Integration

### 3.1 Project Structure

```
app/
├── src/main/
│   ├── java/com/indicslm/
│   │   ├── MainActivity.kt
│   │   ├── ChatSummarizer.kt      # Main summarizer class
│   │   ├── LlamaJNI.kt            # JNI bridge to llama.cpp
│   │   ├── LanguageDetector.kt     # Unicode-based lang detection
│   │   └── PrivacyGuard.kt        # Network blocking
│   ├── cpp/
│   │   └── llama-jni.cpp           # JNI native methods
│   └── res/
│       └── layout/
│           └── activity_main.xml
├── CMakeLists.txt
└── build.gradle
```

### 3.2 Key Kotlin Code

See `ChatSummarizer.kt` in this directory for the complete Kotlin wrapper.

### 3.3 CMakeLists.txt

```cmake
cmake_minimum_required(VERSION 3.22)
project(indic-slm)

# Add llama.cpp as subdirectory
add_subdirectory(${LLAMA_CPP_DIR} llama.cpp)

# Create JNI library
add_library(llama-jni SHARED
    src/main/cpp/llama-jni.cpp
)

target_link_libraries(llama-jni
    llama
    ggml
    common
    log
)
```

### 3.4 build.gradle (Module)

```groovy
android {
    defaultConfig {
        minSdk 26
        targetSdk 34
        
        externalNativeBuild {
            cmake {
                arguments "-DLLAMA_CPP_DIR=/path/to/llama.cpp"
                cppFlags "-std=c++17 -O3"
                abiFilters "arm64-v8a"  // ARM64 only for now
            }
        }
    }
    
    externalNativeBuild {
        cmake {
            path "CMakeLists.txt"
        }
    }
}
```

---

## Step 4: Privacy Implementation on Android

### 4.1 Network Blocking

```kotlin
// In AndroidManifest.xml - DON'T add INTERNET permission
// <uses-permission android:name="android.permission.INTERNET" />
// ↑ DO NOT ADD THIS — no internet needed!

// Programmatic verification
class PrivacyGuard(private val context: Context) {
    fun verifyNoInternetPermission(): Boolean {
        val pm = context.packageManager
        return pm.checkPermission(
            android.Manifest.permission.INTERNET,
            context.packageName
        ) == PackageManager.PERMISSION_DENIED
    }
}
```

### 4.2 Memory Management

```kotlin
// Monitor RAM usage
val activityManager = getSystemService(ACTIVITY_SERVICE) as ActivityManager
val memInfo = ActivityManager.MemoryInfo()
activityManager.getMemoryInfo(memInfo)

val availableMB = memInfo.availMem / (1024 * 1024)
if (availableMB < 2048) {
    // Warn user or use compact model
    useCompactModel()
}
```

---

## Step 5: Performance Optimization

### Thread Configuration

```kotlin
// Optimal thread count for mobile
val threads = minOf(
    Runtime.getRuntime().availableProcessors(),
    4  // Cap at 4 threads for power efficiency
)
```

### Memory Tips

| Tip | Impact |
|---|---|
| Use `mmap` for model loading | Reduces peak RAM by ~30% |
| Set `n_ctx` to 1024 (not 2048) | Reduces KV cache RAM |
| Use `Q4_K_M` quantization | Best quality/size ratio at 4-bit |
| Disable verbose logging | Reduces overhead |
| Process in batches | Prevents OOM on long chats |

### Expected Performance

| Device Category | Example | Inference Speed | RAM Usage |
|---|---|---|---|
| Flagship (2024+) | Pixel 8, Samsung S24 | 15-25 tokens/sec | ~1.4 GB |
| Mid-range | Pixel 6a, Samsung A54 | 8-15 tokens/sec | ~1.4 GB |
| Budget | Redmi Note 12 | 5-10 tokens/sec | ~1.4 GB |

---

## Step 6: Build & Deploy

```bash
# Build debug APK
./gradlew assembleDebug

# Install on device
adb install app/build/outputs/apk/debug/app-debug.apk

# Build release APK
./gradlew assembleRelease
```

---

## Alternative: MLC LLM

If you prefer a higher-level framework:

```bash
# Install MLC LLM
pip install mlc-llm

# Compile model for Android
mlc_llm compile \
    --model Qwen/Qwen2.5-1.5B-Instruct \
    --quantization q4f16_1 \
    --device android

# Follow MLC LLM Android guide:
# https://llm.mlc.ai/docs/deploy/android.html
```

---

## Troubleshooting

| Issue | Solution |
|---|---|
| OOM during loading | Use compact model (0.5B), reduce `n_ctx` |
| Slow inference | Reduce threads to 2, lower `n_batch` |
| Model file too large | Use Q4_0 instead of Q4_K_M (slightly lower quality) |
| JNI crash | Check NDK version compatibility, rebuild llama.cpp |
| Wrong language output | Set language explicitly instead of auto-detect |
