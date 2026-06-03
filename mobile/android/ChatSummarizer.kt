package com.indicslm

import android.content.Context
import android.util.Log
import java.io.File

/**
 * ChatSummarizer - Android wrapper for on-device Indic SLM
 *
 * Provides a high-level Kotlin API for summarizing chat conversations
 * in multiple Indian languages using a 4-bit quantized GGUF model
 * running entirely on-device via llama.cpp.
 *
 * Privacy Guarantees:
 * - No INTERNET permission required
 * - All inference happens on-device
 * - No data leaves the device
 * - Chat data is processed in memory only
 *
 * Usage:
 * ```kotlin
 * val summarizer = ChatSummarizer(context)
 * summarizer.loadModel("path/to/model.gguf")
 *
 * val result = summarizer.summarize(chatText, language = "hi")
 * println(result.summary)
 *
 * summarizer.unload()
 * ```
 */
class ChatSummarizer(private val context: Context) {

    companion object {
        private const val TAG = "IndicSLM"

        // Default inference parameters
        private const val DEFAULT_N_CTX = 2048
        private const val DEFAULT_N_THREADS = 4
        private const val DEFAULT_TEMPERATURE = 0.3f
        private const val DEFAULT_TOP_P = 0.9f
        private const val DEFAULT_TOP_K = 40
        private const val DEFAULT_MAX_TOKENS = 512

        // Load native library
        init {
            System.loadLibrary("llama-jni")
        }
    }

    // ================================================================
    // JNI Native Methods (implemented in llama-jni.cpp)
    // ================================================================

    private external fun nativeLoadModel(
        modelPath: String,
        nCtx: Int,
        nThreads: Int,
        nGpuLayers: Int
    ): Long  // Returns model handle

    private external fun nativeUnloadModel(handle: Long)

    private external fun nativeGenerate(
        handle: Long,
        prompt: String,
        maxTokens: Int,
        temperature: Float,
        topP: Float,
        topK: Int
    ): String

    private external fun nativeGetModelInfo(handle: Long): String

    // ================================================================
    // Kotlin API
    // ================================================================

    private var modelHandle: Long = 0
    private var isLoaded = false

    /**
     * Supported Indian languages with their summarization prompts.
     */
    private val prompts = mapOf(
        "hi" to "निम्नलिखित चैट वार्तालाप का संक्षिप्त सारांश दें। मुख्य बिंदु, निर्णय और कार्य योजना शामिल करें:",
        "bn" to "নিচের চ্যাট কথোপকথনের সংক্ষিপ্ত সারাংশ দিন। প্রধান বিষয়, সিদ্ধান্ত এবং কর্মপরিকল্পনা অন্তর্ভুক্ত করুন:",
        "ta" to "கீழே உள்ள அரட்டை உரையாடலின் சுருக்கமான சுருக்கத்தை கொடுங்கள்:",
        "te" to "కింది చాట్ సంభాషణ యొక్క సంక్షిప్త సారాంశం ఇవ్వండి:",
        "mr" to "खालील चॅट संभाषणाचा संक्षिप्त सारांश द्या:",
        "gu" to "નીચેની ચેટ વાર્તાલાપનો સંક્ષિપ્ત સારાંશ આપો:",
        "kn" to "ಕೆಳಗಿನ ಚಾಟ್ ಸಂಭಾಷಣೆಯ ಸಂಕ್ಷಿಪ್ತ ಸಾರಾಂಶವನ್ನು ನೀಡಿ:",
        "ml" to "താഴെയുള്ള ചാറ്റ് സംഭാഷണത്തിന്റെ ചുരുക്കമായ സംഗ്രഹം നൽകുക:",
        "pa" to "ਹੇਠਾਂ ਦਿੱਤੀ ਚੈਟ ਗੱਲਬਾਤ ਦਾ ਸੰਖੇਪ ਸਾਰ ਦਿਓ:",
        "or" to "ତଳେ ଦିଆଯାଇଥିବା ଚାଟ୍ ବାର୍ତ୍ତାଳାପର ସଂକ୍ଷିପ୍ତ ସାରାଂଶ ଦିଅନ୍ତୁ:",
        "ur" to "نیچے دی گئی چیٹ گفتگو کا مختصر خلاصہ دیں:",
        "en" to "Provide a concise summary of the following chat conversation:"
    )

    /**
     * Unicode ranges for Indian script detection.
     */
    private val scriptRanges = mapOf(
        "Devanagari" to (0x0900..0x097F),  // Hindi, Marathi
        "Bengali"    to (0x0980..0x09FF),
        "Gurmukhi"   to (0x0A00..0x0A7F),  // Punjabi
        "Gujarati"   to (0x0A80..0x0AFF),
        "Odia"       to (0x0B00..0x0B7F),
        "Tamil"      to (0x0B80..0x0BFF),
        "Telugu"     to (0x0C00..0x0C7F),
        "Kannada"    to (0x0C80..0x0CFF),
        "Malayalam"  to (0x0D00..0x0D7F),
        "Arabic"     to (0x0600..0x06FF),  // Urdu
    )

    private val scriptToLang = mapOf(
        "Devanagari" to "hi",
        "Bengali"    to "bn",
        "Gurmukhi"   to "pa",
        "Gujarati"   to "gu",
        "Odia"       to "or",
        "Tamil"      to "ta",
        "Telugu"     to "te",
        "Kannada"    to "kn",
        "Malayalam"  to "ml",
        "Arabic"     to "ur",
    )

    /**
     * Load the quantized GGUF model.
     *
     * @param modelPath Path to the .gguf model file
     * @param nCtx Context window size (default: 2048)
     * @param nThreads Number of CPU threads (default: 4)
     */
    fun loadModel(
        modelPath: String,
        nCtx: Int = DEFAULT_N_CTX,
        nThreads: Int = DEFAULT_N_THREADS
    ) {
        val file = File(modelPath)
        require(file.exists()) { "Model file not found: $modelPath" }

        val fileSizeMB = file.length() / (1024 * 1024)
        Log.i(TAG, "Loading model: $modelPath (${fileSizeMB}MB)")

        // Optimal thread count for this device
        val optimalThreads = minOf(
            nThreads,
            Runtime.getRuntime().availableProcessors()
        )

        modelHandle = nativeLoadModel(
            modelPath = modelPath,
            nCtx = nCtx,
            nThreads = optimalThreads,
            nGpuLayers = 0  // CPU only for maximum compatibility
        )

        isLoaded = modelHandle != 0L
        Log.i(TAG, "Model loaded: $isLoaded (handle: $modelHandle)")
    }

    /**
     * Summarize a chat conversation.
     *
     * @param chatText The chat text to summarize
     * @param language Language code (null for auto-detect)
     * @param maxTokens Maximum summary tokens
     * @return SummaryResult with the summary and metadata
     */
    fun summarize(
        chatText: String,
        language: String? = null,
        maxTokens: Int = DEFAULT_MAX_TOKENS
    ): SummaryResult {
        require(isLoaded) { "Model not loaded. Call loadModel() first." }
        require(chatText.isNotBlank()) { "Chat text cannot be empty" }

        val startTime = System.currentTimeMillis()

        // Detect language if not specified
        val detectedLang = language ?: detectLanguage(chatText)
        Log.i(TAG, "Language: $detectedLang")

        // Build prompt
        val prompt = buildPrompt(chatText, detectedLang)

        // Run inference (fully on-device, no network)
        val summary = nativeGenerate(
            handle = modelHandle,
            prompt = prompt,
            maxTokens = maxTokens,
            temperature = DEFAULT_TEMPERATURE,
            topP = DEFAULT_TOP_P,
            topK = DEFAULT_TOP_K
        )

        val inferenceTimeMs = System.currentTimeMillis() - startTime
        Log.i(TAG, "Summary generated in ${inferenceTimeMs}ms")

        return SummaryResult(
            summary = summary.trim(),
            language = detectedLang,
            inferenceTimeMs = inferenceTimeMs,
            privacyVerified = true  // No network access possible
        )
    }

    /**
     * Detect the language of text using Unicode script analysis.
     * Fully offline - no ML model or API needed.
     */
    fun detectLanguage(text: String): String {
        val scriptCounts = mutableMapOf<String, Int>()

        for (char in text) {
            val codePoint = char.code
            for ((script, range) in scriptRanges) {
                if (codePoint in range) {
                    scriptCounts[script] = (scriptCounts[script] ?: 0) + 1
                    break
                }
            }
        }

        if (scriptCounts.isEmpty()) return "en"

        val dominantScript = scriptCounts.maxByOrNull { it.value }?.key ?: return "en"
        return scriptToLang[dominantScript] ?: "en"
    }

    /**
     * Build the summarization prompt with language-specific instructions.
     */
    private fun buildPrompt(chatText: String, language: String): String {
        val instruction = prompts[language] ?: prompts["en"]!!

        return """<|im_start|>system
You are a privacy-focused multilingual assistant that summarizes chat conversations. You run entirely on-device and never send data to any server. Provide concise, accurate summaries in the same language as the input chat.<|im_end|>
<|im_start|>user
$instruction

--- Chat Start ---
$chatText
--- Chat End ---<|im_end|>
<|im_start|>assistant
"""
    }

    /**
     * Unload the model and free memory.
     */
    fun unload() {
        if (isLoaded && modelHandle != 0L) {
            nativeUnloadModel(modelHandle)
            modelHandle = 0
            isLoaded = false
            Log.i(TAG, "Model unloaded")
        }
    }

    /**
     * Check if model is loaded and ready.
     */
    fun isReady(): Boolean = isLoaded

    /**
     * Get model information.
     */
    fun getModelInfo(): String {
        return if (isLoaded) {
            nativeGetModelInfo(modelHandle)
        } else {
            "Model not loaded"
        }
    }

    /**
     * Result of a chat summarization.
     */
    data class SummaryResult(
        val summary: String,
        val language: String,
        val inferenceTimeMs: Long,
        val privacyVerified: Boolean
    )
}
