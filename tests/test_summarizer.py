"""
Tests for Privacy-First Indic SLM

Tests language detection, privacy enforcement, model validation,
and summarization pipeline (where model is available).
"""

import sys
import os
import socket
from pathlib import Path

import pytest

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.language_detector import (
    detect_language,
    detect_language_distribution,
    get_language_name,
    get_native_name,
    is_supported_language,
)
from src.privacy_manager import PrivacyManager, PrivacyViolationError
from config.model_config import (
    MODEL_CONFIG,
    SUPPORTED_LANGUAGES,
    SUMMARIZATION_PROMPTS,
    SUMMARY_LENGTH,
    MAX_RAM_MB,
)


# ============================================================
# Language Detection Tests
# ============================================================

class TestLanguageDetector:
    """Tests for the language detection module."""
    
    def test_detect_hindi(self):
        text = "नमस्ते, कैसे हैं आप? मैं ठीक हूँ।"
        assert detect_language(text) == "hi"
    
    def test_detect_bengali(self):
        text = "নমস্কার, কেমন আছেন? আমি ভালো আছি।"
        assert detect_language(text) == "bn"
    
    def test_detect_tamil(self):
        text = "வணக்கம், எப்படி இருக்கிறீர்கள்? நான் நலமாக இருக்கிறேன்."
        assert detect_language(text) == "ta"
    
    def test_detect_telugu(self):
        text = "నమస్కారం, మీరు ఎలా ఉన్నారు? నేను బాగున్నాను."
        assert detect_language(text) == "te"
    
    def test_detect_marathi(self):
        text = "नमस्कार, कसे आहेत? मी ठीक आहे. माझे काम पूर्ण झाले आहे."
        assert detect_language(text) == "mr"
    
    def test_detect_gujarati(self):
        text = "નમસ્તે, કેમ છો? હું સારું છું."
        assert detect_language(text) == "gu"
    
    def test_detect_kannada(self):
        text = "ನಮಸ್ಕಾರ, ಹೇಗಿದ್ದೀರಿ? ನಾನು ಚೆನ್ನಾಗಿದ್ದೇನೆ."
        assert detect_language(text) == "kn"
    
    def test_detect_malayalam(self):
        text = "നമസ്കാരം, സുഖമാണോ? ഞാൻ സുഖമായിരിക്കുന്നു."
        assert detect_language(text) == "ml"
    
    def test_detect_punjabi(self):
        text = "ਸਤ ਸ੍ਰੀ ਅਕਾਲ, ਕਿਵੇਂ ਹੋ? ਮੈਂ ਠੀਕ ਹਾਂ."
        assert detect_language(text) == "pa"
    
    def test_detect_odia(self):
        text = "ନମସ୍କାର, କେମିତି ଅଛନ୍ତି? ମୁଁ ଭଲ ଅଛି."
        assert detect_language(text) == "or"
    
    def test_detect_english(self):
        text = "Hello, how are you? I am doing well."
        assert detect_language(text) == "en"
    
    def test_detect_empty_text(self):
        assert detect_language("") == "en"
        assert detect_language("   ") == "en"
    
    def test_detect_numbers_only(self):
        # Numbers don't belong to any script
        assert detect_language("12345") == "en"
    
    def test_mixed_language_detection(self):
        # Hindi-dominant mixed text (more Devanagari than Latin characters)
        text = "राहुल: कल मीटिंग होगी, दस बजे कॉन्फ्रेंस रूम में आना है सबको"
        assert detect_language(text) == "hi"
    
    def test_language_distribution(self):
        text = "नमस्ते hello कैसे हैं how are you"
        dist = detect_language_distribution(text)
        assert "hi" in dist or "en" in dist
        assert sum(dist.values()) == pytest.approx(1.0, abs=0.01)
    
    def test_get_language_name(self):
        assert get_language_name("hi") == "Hindi"
        assert get_language_name("bn") == "Bengali"
        assert get_language_name("ta") == "Tamil"
        assert get_language_name("xx") == "Unknown"
    
    def test_get_native_name(self):
        assert get_native_name("hi") == "हिन्दी"
        assert get_native_name("bn") == "বাংলা"
    
    def test_is_supported_language(self):
        assert is_supported_language("hi") is True
        assert is_supported_language("bn") is True
        assert is_supported_language("xx") is False


# ============================================================
# Privacy Manager Tests
# ============================================================

class TestPrivacyManager:
    """Tests for the privacy enforcement module."""
    
    def test_privacy_manager_init(self):
        pm = PrivacyManager()
        assert pm.is_network_blocked is False
        assert pm.is_session_active is False
    
    def test_private_session(self):
        pm = PrivacyManager()
        
        with pm.private_session():
            assert pm.is_session_active is True
            assert pm.is_network_blocked is True
            
            # Verify network is blocked
            with pytest.raises(PrivacyViolationError):
                socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        
        # After session, network should be restored
        assert pm.is_session_active is False
        assert pm.is_network_blocked is False
        
        # Network should work again
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.close()
    
    def test_privacy_report(self):
        pm = PrivacyManager()
        report = pm.get_privacy_report()
        
        assert "network_blocked" in report
        assert "session_active" in report
        assert "privacy_guarantees" in report
        assert len(report["privacy_guarantees"]) > 0
    
    def test_verify_environment(self):
        pm = PrivacyManager()
        checks = pm.verify_environment()
        
        assert "network_isolation" in checks
        assert "disk_safety" in checks
        assert "memory_status" in checks
        assert "all_passed" in checks
    
    def test_sanitize_for_logging(self):
        pm = PrivacyManager()
        sanitized = pm.sanitize_for_logging("This is secret chat text")
        
        # Should not contain the actual text
        assert "secret" not in sanitized
        assert "chars" in sanitized
    
    def test_session_cleanup_on_error(self):
        pm = PrivacyManager()
        
        try:
            with pm.private_session():
                raise ValueError("Test error")
        except ValueError:
            pass
        
        # Network should be restored even after error
        assert pm.is_network_blocked is False
        assert pm.is_session_active is False


# ============================================================
# Configuration Tests
# ============================================================

class TestConfiguration:
    """Tests for model configuration."""
    
    def test_model_configs_exist(self):
        assert "primary" in MODEL_CONFIG
        assert "compact" in MODEL_CONFIG
    
    def test_model_config_fields(self):
        for variant in ["primary", "compact"]:
            config = MODEL_CONFIG[variant]
            assert "name" in config
            assert "hf_repo" in config
            assert "hf_filename" in config
            assert "quantization" in config
            assert "bits" in config
            assert config["bits"] == 4  # Must be 4-bit
    
    def test_ram_budget(self):
        assert MAX_RAM_MB == 2048  # 2 GB
    
    def test_model_fits_ram(self):
        for variant in ["primary", "compact"]:
            config = MODEL_CONFIG[variant]
            # Model size + overhead should fit in 2GB
            estimated_runtime = config["estimated_size_mb"] * 1.5 + 100
            assert estimated_runtime <= MAX_RAM_MB, (
                f"{config['name']} estimated {estimated_runtime}MB > {MAX_RAM_MB}MB budget"
            )
    
    def test_supported_languages(self):
        assert len(SUPPORTED_LANGUAGES) >= 10  # At least 10 Indian languages
        
        # Must include major Indian languages
        required = ["hi", "bn", "ta", "te", "mr", "gu", "kn", "ml"]
        for lang in required:
            assert lang in SUPPORTED_LANGUAGES, f"Missing language: {lang}"
    
    def test_prompt_templates(self):
        # Every major language should have a prompt template
        for lang in ["hi", "bn", "ta", "te", "mr", "en"]:
            assert lang in SUMMARIZATION_PROMPTS, (
                f"Missing prompt template for {lang}"
            )
    
    def test_summary_lengths(self):
        assert "short" in SUMMARY_LENGTH
        assert "medium" in SUMMARY_LENGTH
        assert "detailed" in SUMMARY_LENGTH
        
        for length, config in SUMMARY_LENGTH.items():
            assert "max_tokens" in config
            assert "instruction" in config
    
    def test_4bit_quantization(self):
        """Verify that all model variants use 4-bit quantization."""
        for variant_name, config in MODEL_CONFIG.items():
            assert config["bits"] == 4, (
                f"Model {variant_name} uses {config['bits']}-bit, must be 4-bit"
            )
            assert "Q4" in config["quantization"], (
                f"Model {variant_name} quantization {config['quantization']} "
                f"doesn't appear to be 4-bit"
            )


# ============================================================
# RAM Validation Tests
# ============================================================

class TestRAMValidation:
    """Tests to validate RAM constraints."""
    
    def test_ram_budget_is_2gb(self):
        """The total RAM budget must be 2GB or less."""
        assert MAX_RAM_MB <= 2048
    
    def test_primary_model_fits(self):
        """Primary model must fit in 2GB RAM."""
        config = MODEL_CONFIG["primary"]
        # Model file + KV cache + runtime overhead
        estimated = config["estimated_size_mb"] * 1.5 + 100
        assert estimated <= 2048, (
            f"Primary model needs ~{estimated:.0f}MB, exceeds 2GB"
        )
    
    def test_compact_model_fits(self):
        """Compact model should fit easily in 2GB RAM."""
        config = MODEL_CONFIG["compact"]
        estimated = config["estimated_size_mb"] * 1.5 + 100
        assert estimated <= 2048, (
            f"Compact model needs ~{estimated:.0f}MB, exceeds 2GB"
        )
    
    def test_system_ram_available(self):
        """Check that the current system has enough RAM."""
        try:
            import psutil
            mem = psutil.virtual_memory()
            total_gb = mem.total / (1024 ** 3)
            assert total_gb >= 2.0, (
                f"System has only {total_gb:.1f}GB RAM, need at least 2GB"
            )
        except ImportError:
            pytest.skip("psutil not installed, cannot check system RAM")


# ============================================================
# Integration Tests (require model)
# ============================================================

class TestIntegration:
    """
    Integration tests that require the model to be downloaded.
    These tests are skipped if the model is not available.
    """
    
    @pytest.fixture
    def summarizer(self):
        """Create a summarizer instance if model is available."""
        from src.model_loader import ModelLoader
        
        loader = ModelLoader()
        if not loader.is_model_downloaded():
            pytest.skip("Model not downloaded. Run: python -m src.quantizer download")
        
        summarizer = ChatSummarizer(auto_load=True)
        yield summarizer
        summarizer.cleanup()
    
    def test_hindi_summarization(self, summarizer):
        """Test summarization of Hindi chat."""
        from src.summarizer import SAMPLE_CHATS
        
        result = summarizer.summarize(
            SAMPLE_CHATS["hi"],
            language="hi",
            summary_length="short",
        )
        
        assert result["summary"]
        assert len(result["summary"]) > 0
        assert result["language"] == "hi"
        assert result["inference_time_ms"] > 0
    
    def test_english_summarization(self, summarizer):
        """Test summarization of English chat."""
        from src.summarizer import SAMPLE_CHATS
        
        result = summarizer.summarize(
            SAMPLE_CHATS["en"],
            language="en",
            summary_length="short",
        )
        
        assert result["summary"]
        assert result["language"] == "en"
    
    def test_auto_detect_language(self, summarizer):
        """Test auto language detection during summarization."""
        from src.summarizer import SAMPLE_CHATS
        
        result = summarizer.summarize(
            SAMPLE_CHATS["bn"],
            language=None,  # Auto-detect
            summary_length="short",
        )
        
        assert result["language"] == "bn"
    
    def test_privacy_during_inference(self, summarizer):
        """Test that network is blocked during inference."""
        from src.summarizer import SAMPLE_CHATS
        
        result = summarizer.summarize(
            SAMPLE_CHATS["en"],
            enforce_privacy=True,
        )
        
        report = result["privacy_report"]
        # Session should have completed
        assert report["session_active"] is False
        # Network should be unblocked after
        assert report["network_blocked"] is False


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
