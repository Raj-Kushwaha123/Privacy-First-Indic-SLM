"""
CLI Demo for Privacy-First Indic SLM

Command-line interface for testing chat summarization
without the Gradio UI dependency.

Usage:
    # Interactive mode
    python demo/cli_demo.py
    
    # Summarize from file
    python demo/cli_demo.py --file chat.txt
    
    # Specify language
    python demo/cli_demo.py --language hi
    
    # Use compact model
    python demo/cli_demo.py --model compact
"""

import sys
import argparse
import logging
import io
from pathlib import Path

# Fix Windows console encoding for Indian language output
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.summarizer import ChatSummarizer, SAMPLE_CHATS
from src.language_detector import detect_language, get_language_name, get_native_name
from config.model_config import SUPPORTED_LANGUAGES


def print_banner():
    """Print the application banner."""
    print("")
    print("=" * 60)
    print("    Privacy-First Indic SLM")
    print("    On-Device Chat Summarizer (CLI)")
    print("")
    print("    * 100% On-Device  * Zero Cloud  * 4-bit Quantized")
    print("=" * 60)


def print_supported_languages():
    """Print the list of supported languages."""
    print("\n📋 Supported Languages:")
    print("-" * 50)
    for code, info in SUPPORTED_LANGUAGES.items():
        level = info["support_level"].upper()
        icon = "🟢" if level == "PRIMARY" else ("🟡" if level == "SUPPORTED" else "🟠")
        print(f"  {icon} {code:4s} | {info['name']:12s} | {info['native_name']}")
    print("-" * 50)


def run_interactive(summarizer: ChatSummarizer):
    """Run the interactive CLI mode."""
    print("\n🎮 Interactive Mode")
    print("=" * 50)
    print("Commands:")
    print("  /sample <lang>  - Load a sample chat (hi, bn, ta, te, en)")
    print("  /lang <code>    - Set language (e.g., /lang hi)")
    print("  /length <size>  - Set length (short, medium, detailed)")
    print("  /languages      - Show supported languages")
    print("  /status         - Show model status")
    print("  /quit           - Exit")
    print()
    print("Or paste your chat text and press Enter twice to summarize.")
    print("=" * 50)
    
    current_language = None
    current_length = "medium"
    
    while True:
        try:
            print(f"\n📝 Enter chat text (language: {current_language or 'auto'}, "
                  f"length: {current_length}):")
            
            lines = []
            while True:
                line = input()
                
                # Handle commands
                if line.startswith("/"):
                    result = handle_command(
                        line, summarizer, current_language, current_length
                    )
                    if result == "quit":
                        return
                    if result:
                        if "language" in result:
                            current_language = result["language"]
                        if "length" in result:
                            current_length = result["length"]
                    break
                
                if line == "" and lines:
                    # Double enter = submit
                    break
                
                lines.append(line)
            
            if not lines:
                continue
            
            chat_text = "\n".join(lines)
            
            print("\n⏳ Summarizing...")
            result = summarizer.summarize(
                chat_text=chat_text,
                language=current_language,
                summary_length=current_length,
            )
            
            print("\n" + "=" * 50)
            print("📋 SUMMARY")
            print("=" * 50)
            print(result["summary"])
            print()
            print(f"🌐 Language: {result['language_name']} ({result['native_language_name']})")
            print(f"⏱️  Time: {result['inference_time_ms']:.0f} ms")
            print(f"🤖 Model: {result['model']} ({result['quantization']})")
            print("=" * 50)
            
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            return
        except EOFError:
            return


def handle_command(
    command: str,
    summarizer: ChatSummarizer,
    current_language,
    current_length,
) -> any:
    """Handle CLI commands."""
    parts = command.strip().split()
    cmd = parts[0].lower()
    
    if cmd == "/quit" or cmd == "/exit":
        print("👋 Goodbye!")
        return "quit"
    
    elif cmd == "/sample":
        lang = parts[1] if len(parts) > 1 else "hi"
        if lang in SAMPLE_CHATS:
            sample = SAMPLE_CHATS[lang]
            print(f"\n📋 Sample chat ({get_language_name(lang)}):")
            print("-" * 40)
            print(sample)
            print("-" * 40)
            
            # Auto-summarize the sample
            print("\n⏳ Summarizing sample...")
            result = summarizer.summarize(
                chat_text=sample,
                language=lang,
                summary_length=current_length,
            )
            
            print("\n" + "=" * 50)
            print("📋 SUMMARY")
            print("=" * 50)
            print(result["summary"])
            print(f"\n⏱️  Time: {result['inference_time_ms']:.0f} ms")
            print("=" * 50)
        else:
            available = ", ".join(SAMPLE_CHATS.keys())
            print(f"❌ No sample for '{lang}'. Available: {available}")
        return {}
    
    elif cmd == "/lang":
        if len(parts) > 1:
            lang = parts[1]
            if lang in SUPPORTED_LANGUAGES or lang == "auto":
                if lang == "auto":
                    print("🌐 Language: Auto-Detect")
                    return {"language": None}
                else:
                    print(f"🌐 Language set to: {get_language_name(lang)}")
                    return {"language": lang}
            else:
                print(f"❌ Unknown language: {lang}")
                print_supported_languages()
        else:
            print("Usage: /lang <code|auto>")
        return {}
    
    elif cmd == "/length":
        if len(parts) > 1:
            length = parts[1].lower()
            if length in ["short", "medium", "detailed"]:
                print(f"📏 Summary length set to: {length}")
                return {"length": length}
            else:
                print("❌ Invalid length. Choose: short, medium, detailed")
        else:
            print("Usage: /length <short|medium|detailed>")
        return {}
    
    elif cmd == "/languages":
        print_supported_languages()
        return {}
    
    elif cmd == "/status":
        status = summarizer.get_status()
        print(f"\n📊 Model Status:")
        print(f"  Ready: {status['ready']}")
        print(f"  Model: {status['model']['name']}")
        print(f"  Quant: {status['model']['quantization']}")
        print(f"  Loaded: {status['model']['loaded']}")
        return {}
    
    elif cmd == "/help":
        print("\nCommands:")
        print("  /sample <lang>  - Load and summarize a sample chat")
        print("  /lang <code>    - Set language (or 'auto')")
        print("  /length <size>  - Set summary length")
        print("  /languages      - Show supported languages")
        print("  /status         - Show model status")
        print("  /quit           - Exit")
        return {}
    
    else:
        print(f"❌ Unknown command: {cmd}. Type /help for commands.")
        return {}


def run_file_mode(
    summarizer: ChatSummarizer,
    file_path: str,
    language: str = None,
    summary_length: str = "medium",
):
    """Summarize a chat from a file."""
    path = Path(file_path)
    
    if not path.exists():
        print(f"❌ File not found: {file_path}")
        sys.exit(1)
    
    chat_text = path.read_text(encoding="utf-8")
    
    print(f"📄 Reading chat from: {file_path}")
    print(f"📊 Chat length: {len(chat_text)} characters")
    
    result = summarizer.summarize(
        chat_text=chat_text,
        language=language,
        summary_length=summary_length,
    )
    
    print("\n" + "=" * 50)
    print("📋 SUMMARY")
    print("=" * 50)
    print(result["summary"])
    print()
    print(f"🌐 Language: {result['language_name']} ({result['native_language_name']})")
    print(f"⏱️  Time: {result['inference_time_ms']:.0f} ms")
    print(f"🤖 Model: {result['model']} ({result['quantization']})")
    print("=" * 50)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Privacy-First Indic SLM - CLI Demo"
    )
    parser.add_argument(
        "--file", "-f",
        help="Path to chat text file to summarize",
    )
    parser.add_argument(
        "--language", "-l",
        help="Language code (e.g., hi, bn, ta). Auto-detect if not specified.",
    )
    parser.add_argument(
        "--length",
        choices=["short", "medium", "detailed"],
        default="medium",
        help="Summary length (default: medium)",
    )
    parser.add_argument(
        "--model", "-m",
        choices=["primary", "compact"],
        default="primary",
        help="Model variant (default: primary)",
    )
    parser.add_argument(
        "--sample", "-s",
        choices=list(SAMPLE_CHATS.keys()),
        help="Run with a built-in sample chat",
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose logging",
    )
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.basicConfig(level=logging.DEBUG, format="%(asctime)s - %(name)s - %(message)s")
    else:
        logging.basicConfig(level=logging.WARNING)
    
    print_banner()
    
    # Initialize model
    print("⏳ Loading model...")
    summarizer = ChatSummarizer(model_variant=args.model)
    
    try:
        status = summarizer.setup()
        model_info = status["model"]
        print(f"✅ Model loaded: {model_info['name']} ({model_info['quantization']})")
        print(f"💾 Size: {model_info.get('actual_size_mb', model_info['estimated_size_mb'])} MB")
    except Exception as e:
        print(f"❌ Failed to load model: {e}")
        print("\n💡 To download the model, run:")
        print("   python -m src.quantizer download")
        sys.exit(1)
    
    # Run in appropriate mode
    if args.sample:
        chat_text = SAMPLE_CHATS[args.sample]
        print(f"\n📋 Using sample chat: {get_language_name(args.sample)}")
        result = summarizer.summarize(
            chat_text=chat_text,
            language=args.sample,
            summary_length=args.length,
        )
        print("\n" + "=" * 50)
        print("📋 SUMMARY")
        print("=" * 50)
        print(result["summary"])
        print(f"\n⏱️  Time: {result['inference_time_ms']:.0f} ms")
        print("=" * 50)
    elif args.file:
        run_file_mode(summarizer, args.file, args.language, args.length)
    else:
        run_interactive(summarizer)
    
    # Cleanup
    summarizer.cleanup()


if __name__ == "__main__":
    main()
