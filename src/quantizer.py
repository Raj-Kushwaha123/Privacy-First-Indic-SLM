"""
Model Quantizer for Privacy-First Indic SLM

Handles downloading the base model and converting it to
4-bit quantized GGUF format for on-device inference.

NOTE: For most users, pre-quantized GGUF models are available
on HuggingFace. This script is for advanced users who want to
quantize custom models or experiment with different quantization levels.
"""

import os
import sys
import subprocess
import logging
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).parent.parent))

from config.model_config import MODEL_CONFIG, MODELS_DIR

logger = logging.getLogger(__name__)


class QuantizationError(Exception):
    """Raised when quantization fails."""
    pass


# Quantization type descriptions
QUANT_TYPES = {
    "Q2_K":   {"bits": 2, "desc": "Smallest, lowest quality",     "size_factor": 0.30},
    "Q3_K_M": {"bits": 3, "desc": "Small, moderate quality",      "size_factor": 0.40},
    "Q4_0":   {"bits": 4, "desc": "4-bit, basic quantization",    "size_factor": 0.50},
    "Q4_K_M": {"bits": 4, "desc": "4-bit, recommended balance",   "size_factor": 0.52},
    "Q5_K_M": {"bits": 5, "desc": "5-bit, good quality",          "size_factor": 0.63},
    "Q6_K":   {"bits": 6, "desc": "6-bit, near-original quality", "size_factor": 0.75},
    "Q8_0":   {"bits": 8, "desc": "8-bit, best quality",          "size_factor": 1.00},
}


def download_prebuilt_gguf(
    model_variant: str = "primary",
    quant_type: str = "Q4_K_M",
) -> Path:
    """
    Download a pre-quantized GGUF model from HuggingFace.
    
    This is the RECOMMENDED approach — faster and more reliable
    than quantizing from scratch.
    
    Args:
        model_variant: "primary" (1.5B) or "compact" (0.5B).
        quant_type: Quantization type (e.g., "Q4_K_M").
        
    Returns:
        Path to the downloaded GGUF file.
    """
    config = MODEL_CONFIG[model_variant]
    
    logger.info(f"Downloading pre-quantized {config['name']} ({quant_type})...")
    logger.info(f"From: {config['hf_repo']}")
    
    try:
        from huggingface_hub import hf_hub_download
        
        output_path = hf_hub_download(
            repo_id=config["hf_repo"],
            filename=config["hf_filename"],
            local_dir=str(MODELS_DIR),
            local_dir_use_symlinks=False,
        )
        
        output_path = Path(output_path)
        size_mb = output_path.stat().st_size / (1024 * 1024)
        
        logger.info(f"Download complete: {output_path}")
        logger.info(f"Model size: {size_mb:.1f} MB")
        
        return output_path
        
    except ImportError:
        raise QuantizationError(
            "huggingface_hub is required. Install: pip install huggingface-hub"
        )
    except Exception as e:
        raise QuantizationError(f"Download failed: {e}")


def quantize_from_source(
    model_name: str = "Qwen/Qwen2.5-1.5B-Instruct",
    quant_type: str = "Q4_K_M",
    llama_cpp_path: Optional[str] = None,
) -> Path:
    """
    Quantize a HuggingFace model to GGUF format from scratch.
    
    This requires llama.cpp to be compiled locally.
    For most users, download_prebuilt_gguf() is recommended instead.
    
    Steps:
    1. Download the model from HuggingFace
    2. Convert to GGUF using llama.cpp's convert script
    3. Apply quantization
    
    Args:
        model_name: HuggingFace model name.
        quant_type: Quantization type (e.g., "Q4_K_M").
        llama_cpp_path: Path to compiled llama.cpp directory.
        
    Returns:
        Path to the quantized GGUF file.
    """
    if llama_cpp_path is None:
        llama_cpp_path = os.environ.get("LLAMA_CPP_PATH", "./llama.cpp")
    
    llama_cpp = Path(llama_cpp_path)
    
    if not llama_cpp.exists():
        raise QuantizationError(
            f"llama.cpp not found at {llama_cpp_path}. "
            "Clone it with: git clone https://github.com/ggerganov/llama.cpp"
        )
    
    # Setup paths
    model_short_name = model_name.split("/")[-1].lower()
    output_dir = MODELS_DIR
    output_dir.mkdir(exist_ok=True)
    
    gguf_path = output_dir / f"{model_short_name}-f16.gguf"
    quantized_path = output_dir / f"{model_short_name}-{quant_type.lower()}.gguf"
    
    logger.info(f"=== Quantization Pipeline ===")
    logger.info(f"Model: {model_name}")
    logger.info(f"Quant type: {quant_type}")
    logger.info(f"Output: {quantized_path}")
    
    # Step 1: Convert to GGUF (FP16)
    logger.info("\n[Step 1/2] Converting model to GGUF format...")
    convert_script = llama_cpp / "convert_hf_to_gguf.py"
    
    if not convert_script.exists():
        raise QuantizationError(
            f"Convert script not found: {convert_script}. "
            "Make sure you have a recent version of llama.cpp."
        )
    
    convert_cmd = [
        sys.executable,
        str(convert_script),
        model_name,
        "--outfile", str(gguf_path),
        "--outtype", "f16",
    ]
    
    try:
        subprocess.run(convert_cmd, check=True, capture_output=True, text=True)
        logger.info(f"Converted to GGUF: {gguf_path}")
    except subprocess.CalledProcessError as e:
        raise QuantizationError(f"Conversion failed: {e.stderr}")
    
    # Step 2: Quantize
    logger.info(f"\n[Step 2/2] Quantizing to {quant_type}...")
    quantize_bin = llama_cpp / "build" / "bin" / "llama-quantize"
    
    if not quantize_bin.exists():
        # Try Windows path
        quantize_bin = llama_cpp / "build" / "bin" / "Release" / "llama-quantize.exe"
    
    if not quantize_bin.exists():
        raise QuantizationError(
            f"llama-quantize not found. Build llama.cpp first:\n"
            f"  cd {llama_cpp}\n"
            f"  cmake -B build\n"
            f"  cmake --build build --config Release"
        )
    
    quantize_cmd = [
        str(quantize_bin),
        str(gguf_path),
        str(quantized_path),
        quant_type,
    ]
    
    try:
        subprocess.run(quantize_cmd, check=True, capture_output=True, text=True)
    except subprocess.CalledProcessError as e:
        raise QuantizationError(f"Quantization failed: {e.stderr}")
    
    # Report results
    original_size = gguf_path.stat().st_size / (1024 * 1024)
    quantized_size = quantized_path.stat().st_size / (1024 * 1024)
    compression = (1 - quantized_size / original_size) * 100
    
    logger.info(f"\n=== Quantization Complete ===")
    logger.info(f"Original (FP16): {original_size:.1f} MB")
    logger.info(f"Quantized ({quant_type}): {quantized_size:.1f} MB")
    logger.info(f"Compression: {compression:.1f}%")
    logger.info(f"Output: {quantized_path}")
    
    # Cleanup FP16 file (optional, it's large)
    if gguf_path.exists():
        logger.info(f"Removing intermediate FP16 file: {gguf_path}")
        gguf_path.unlink()
    
    return quantized_path


def estimate_model_size(params_billion: float, quant_type: str) -> float:
    """
    Estimate the quantized model size in MB.
    
    Args:
        params_billion: Number of parameters in billions.
        quant_type: Quantization type.
        
    Returns:
        Estimated size in MB.
    """
    if quant_type not in QUANT_TYPES:
        raise ValueError(f"Unknown quant type: {quant_type}")
    
    # Rough estimate: FP16 = 2 bytes per param
    fp16_size_mb = params_billion * 1000 * 2  # billion params * 2 bytes
    quantized_size_mb = fp16_size_mb * QUANT_TYPES[quant_type]["size_factor"]
    
    return round(quantized_size_mb, 1)


def list_available_quant_types() -> dict:
    """List all available quantization types with descriptions."""
    return QUANT_TYPES.copy()


def validate_model_for_mobile(model_path: str, max_ram_mb: int = 2048) -> dict:
    """
    Validate that a quantized model is suitable for mobile deployment.
    
    Args:
        model_path: Path to the GGUF model file.
        max_ram_mb: Maximum RAM budget in MB.
        
    Returns:
        Validation results dictionary.
    """
    model_path = Path(model_path)
    
    if not model_path.exists():
        return {"valid": False, "error": "Model file not found"}
    
    size_mb = model_path.stat().st_size / (1024 * 1024)
    
    # Estimate runtime RAM (model + KV cache + overhead)
    estimated_ram_mb = size_mb * 1.5 + 100  # 1.5x for loading + 100MB overhead
    
    results = {
        "valid": estimated_ram_mb <= max_ram_mb,
        "model_size_mb": round(size_mb, 1),
        "estimated_ram_mb": round(estimated_ram_mb, 1),
        "max_ram_mb": max_ram_mb,
        "ram_headroom_mb": round(max_ram_mb - estimated_ram_mb, 1),
    }
    
    if results["valid"]:
        results["status"] = "✅ Model fits within RAM budget"
    else:
        results["status"] = "❌ Model exceeds RAM budget"
        results["suggestion"] = "Use a smaller model variant or lower quantization"
    
    return results


# ============================================================
# CLI Interface
# ============================================================

if __name__ == "__main__":
    import argparse
    
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    
    parser = argparse.ArgumentParser(
        description="Quantize models for on-device deployment"
    )
    
    subparsers = parser.add_subparsers(dest="command")
    
    # Download pre-built
    dl_parser = subparsers.add_parser("download", help="Download pre-quantized GGUF")
    dl_parser.add_argument(
        "--variant", choices=["primary", "compact", "gemma_2b"], default="gemma_2b",
        help="Model variant to download"
    )
    
    # Quantize from source
    q_parser = subparsers.add_parser("quantize", help="Quantize from HuggingFace model")
    q_parser.add_argument("--model", required=True, help="HuggingFace model name")
    q_parser.add_argument(
        "--quant-type", default="Q4_K_M",
        choices=list(QUANT_TYPES.keys()),
        help="Quantization type"
    )
    q_parser.add_argument("--llama-cpp", help="Path to llama.cpp directory")
    
    # Validate
    v_parser = subparsers.add_parser("validate", help="Validate model for mobile")
    v_parser.add_argument("model_path", help="Path to GGUF model file")
    v_parser.add_argument("--max-ram", type=int, default=2048, help="Max RAM in MB")
    
    # Estimate
    e_parser = subparsers.add_parser("estimate", help="Estimate quantized model size")
    e_parser.add_argument("--params", type=float, required=True, help="Params in billions")
    e_parser.add_argument(
        "--quant-type", default="Q4_K_M",
        choices=list(QUANT_TYPES.keys()),
    )
    
    args = parser.parse_args()
    
    if args.command == "download":
        path = download_prebuilt_gguf(args.variant)
        print(f"\nModel saved to: {path}")
        
    elif args.command == "quantize":
        path = quantize_from_source(
            args.model, args.quant_type, args.llama_cpp
        )
        print(f"\nQuantized model saved to: {path}")
        
    elif args.command == "validate":
        result = validate_model_for_mobile(args.model_path, args.max_ram)
        print(f"\n{result['status']}")
        print(f"Model size: {result['model_size_mb']} MB")
        print(f"Estimated RAM: {result['estimated_ram_mb']} MB")
        print(f"RAM budget: {result['max_ram_mb']} MB")
        print(f"Headroom: {result['ram_headroom_mb']} MB")
        
    elif args.command == "estimate":
        size = estimate_model_size(args.params, args.quant_type)
        print(f"\nEstimated size for {args.params}B params at {args.quant_type}: {size} MB")
        
    else:
        parser.print_help()
