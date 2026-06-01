"""
Model Loader for Privacy-First Indic SLM

Handles downloading (one-time), loading, and managing the quantized
GGUF model for on-device inference using llama-cpp-python.
"""

import os
import sys
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config.model_config import (
    MODEL_CONFIG,
    ACTIVE_MODEL,
    MODELS_DIR,
    INFERENCE_CONFIG,
    MAX_RAM_MB,
    get_model_path,
)


class ModelLoadError(Exception):
    """Raised when model loading fails."""
    pass


class ModelLoader:
    """
    Loads and manages the quantized GGUF model for on-device inference.
    
    Features:
    - Memory-mapped loading for efficient RAM usage
    - Automatic model download from HuggingFace (one-time, with user consent)
    - RAM budget enforcement (2GB limit)
    - CPU-only inference for maximum device compatibility
    """
    
    def __init__(self, model_variant: Optional[str] = None):
        """
        Initialize the model loader.
        
        Args:
            model_variant: "primary" (1.5B) or "compact" (0.5B).
                          Defaults to ACTIVE_MODEL from config.
        """
        self.variant = model_variant or ACTIVE_MODEL
        self.config = MODEL_CONFIG[self.variant]
        self.model_path = get_model_path()
        self._model = None
        self._loaded = False
    
    def is_model_downloaded(self) -> bool:
        """Check if the GGUF model file exists locally."""
        return self.model_path.exists()
    
    def get_model_size_mb(self) -> Optional[float]:
        """Get the size of the downloaded model in MB."""
        if self.model_path.exists():
            return self.model_path.stat().st_size / (1024 * 1024)
        return None
    
    def download_model(self, force: bool = False) -> Path:
        """
        Download the quantized GGUF model from HuggingFace.
        
        This is a ONE-TIME operation. The model is stored locally
        and never needs to be downloaded again.
        
        NOTE: This is the ONLY network operation in the entire pipeline.
        After download, all processing is 100% offline.
        
        Args:
            force: If True, re-download even if model exists.
            
        Returns:
            Path to the downloaded model file.
        """
        if self.is_model_downloaded() and not force:
            logger.info(f"Model already exists at {self.model_path}")
            return self.model_path
        
        logger.info(f"Downloading {self.config['name']} ({self.config['quantization']})...")
        logger.info(f"Repository: {self.config['hf_repo']}")
        logger.info(f"File: {self.config['hf_filename']}")
        logger.info("This is a one-time download. All inference is offline after this.")
        
        try:
            from huggingface_hub import hf_hub_download
            
            downloaded_path = hf_hub_download(
                repo_id=self.config["hf_repo"],
                filename=self.config["hf_filename"],
                local_dir=str(MODELS_DIR),
                local_dir_use_symlinks=False,
            )
            
            logger.info(f"Model downloaded successfully to {downloaded_path}")
            return Path(downloaded_path)
            
        except ImportError:
            raise ModelLoadError(
                "huggingface_hub is required for model download. "
                "Install it with: pip install huggingface-hub"
            )
        except Exception as e:
            raise ModelLoadError(f"Failed to download model: {e}")
    
    def load_model(self):
        """
        Load the quantized GGUF model into memory.
        
        Uses llama-cpp-python for efficient inference with:
        - Memory-mapped file access
        - CPU-only mode (no GPU required)
        - Configurable thread count
        
        Raises:
            ModelLoadError: If model file not found or loading fails.
        """
        if self._loaded and self._model is not None:
            logger.info("Model already loaded")
            return self._model
        
        if not self.is_model_downloaded():
            raise ModelLoadError(
                f"Model not found at {self.model_path}. "
                f"Run download_model() first, or download manually from "
                f"https://huggingface.co/{self.config['hf_repo']}"
            )
        
        # Check RAM before loading
        self._check_ram_budget()
        
        logger.info(f"Loading {self.config['name']} ({self.config['quantization']})...")
        logger.info(f"Model path: {self.model_path}")
        logger.info(f"Estimated size: {self.config['estimated_size_mb']} MB")
        
        try:
            from llama_cpp import Llama
            
            self._model = Llama(
                model_path=str(self.model_path),
                n_ctx=INFERENCE_CONFIG["n_ctx"],
                n_threads=INFERENCE_CONFIG["n_threads"],
                n_gpu_layers=INFERENCE_CONFIG["n_gpu_layers"],
                n_batch=INFERENCE_CONFIG["n_batch"],
                verbose=INFERENCE_CONFIG["verbose"],
                use_mmap=True,   # Memory-mapped for efficiency
                use_mlock=False, # Don't lock in RAM (mobile-friendly)
            )
            
            self._loaded = True
            logger.info(f"Model loaded successfully!")
            
            # Log actual memory usage
            self._log_memory_usage()
            
            return self._model
            
        except ImportError:
            raise ModelLoadError(
                "llama-cpp-python is required for model inference. "
                "Install it with: pip install llama-cpp-python"
            )
        except Exception as e:
            raise ModelLoadError(f"Failed to load model: {e}")
    
    def _check_ram_budget(self):
        """Verify that loading the model won't exceed RAM budget."""
        try:
            import psutil
            mem = psutil.virtual_memory()
            available_mb = mem.available / (1024 * 1024)
            model_size_mb = self.config["estimated_size_mb"]
            
            # Model needs ~1.5x its file size in RAM (for KV cache, etc.)
            estimated_runtime_mb = model_size_mb * 1.5
            
            if estimated_runtime_mb > MAX_RAM_MB:
                logger.warning(
                    f"Model may exceed {MAX_RAM_MB}MB RAM budget. "
                    f"Estimated usage: {estimated_runtime_mb:.0f}MB. "
                    f"Consider using the 'compact' model variant."
                )
            
            if estimated_runtime_mb > available_mb:
                logger.warning(
                    f"Low memory! Available: {available_mb:.0f}MB, "
                    f"Needed: {estimated_runtime_mb:.0f}MB"
                )
                
        except ImportError:
            logger.debug("psutil not available, skipping RAM check")
    
    def _log_memory_usage(self):
        """Log current memory usage after model loading."""
        try:
            import psutil
            process = psutil.Process()
            mem_info = process.memory_info()
            rss_mb = mem_info.rss / (1024 * 1024)
            logger.info(f"Process memory (RSS): {rss_mb:.1f} MB")
            
            system_mem = psutil.virtual_memory()
            logger.info(f"System memory used: {system_mem.percent}%")
            
        except ImportError:
            pass
    
    def generate(self, prompt: str, **kwargs) -> str:
        """
        Generate text using the loaded model.
        
        Args:
            prompt: The input prompt string.
            **kwargs: Override default inference parameters.
            
        Returns:
            Generated text string.
        """
        if not self._loaded or self._model is None:
            raise ModelLoadError("Model not loaded. Call load_model() first.")
        
        # Merge defaults with overrides
        params = {
            "max_tokens": kwargs.get("max_tokens", INFERENCE_CONFIG["max_tokens"]),
            "temperature": kwargs.get("temperature", INFERENCE_CONFIG["temperature"]),
            "top_p": kwargs.get("top_p", INFERENCE_CONFIG["top_p"]),
            "top_k": kwargs.get("top_k", INFERENCE_CONFIG["top_k"]),
            "repeat_penalty": kwargs.get("repeat_penalty", INFERENCE_CONFIG["repeat_penalty"]),
        }
        
        output = self._model(prompt, **params)
        
        return output["choices"][0]["text"].strip()
    
    def generate_chat(self, messages: list, **kwargs) -> str:
        """
        Generate a response using the chat completion API.
        
        Args:
            messages: List of message dicts with "role" and "content" keys.
            **kwargs: Override default inference parameters.
            
        Returns:
            Generated response string.
        """
        if not self._loaded or self._model is None:
            raise ModelLoadError("Model not loaded. Call load_model() first.")
        
        params = {
            "max_tokens": kwargs.get("max_tokens", INFERENCE_CONFIG["max_tokens"]),
            "temperature": kwargs.get("temperature", INFERENCE_CONFIG["temperature"]),
            "top_p": kwargs.get("top_p", INFERENCE_CONFIG["top_p"]),
            "top_k": kwargs.get("top_k", INFERENCE_CONFIG["top_k"]),
            "repeat_penalty": kwargs.get("repeat_penalty", INFERENCE_CONFIG["repeat_penalty"]),
        }
        
        output = self._model.create_chat_completion(messages=messages, **params)
        
        return output["choices"][0]["message"]["content"].strip()
    
    def unload_model(self):
        """Unload the model from memory."""
        if self._model is not None:
            del self._model
            self._model = None
            self._loaded = False
            logger.info("Model unloaded from memory")
    
    def get_model_info(self) -> dict:
        """Get information about the loaded model."""
        info = {
            "variant": self.variant,
            "name": self.config["name"],
            "quantization": self.config["quantization"],
            "bits": self.config["bits"],
            "params_billion": self.config["params_billion"],
            "estimated_size_mb": self.config["estimated_size_mb"],
            "context_length": self.config["context_length"],
            "downloaded": self.is_model_downloaded(),
            "loaded": self._loaded,
        }
        
        actual_size = self.get_model_size_mb()
        if actual_size:
            info["actual_size_mb"] = round(actual_size, 1)
        
        return info
    
    def __del__(self):
        """Cleanup on deletion."""
        self.unload_model()
