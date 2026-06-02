"""
Gradio Web UI Demo for Privacy-First Indic SLM

A beautiful, interactive web interface for demonstrating
on-device multilingual chat summarization.

Usage:
    python demo/app.py
    
    Then open http://localhost:7860 in your browser.
"""

import sys
import time
import logging
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import gradio as gr

from config.model_config import (
    SUPPORTED_LANGUAGES,
    MODEL_CONFIG,
    ACTIVE_MODEL,
)
from src.summarizer import ChatSummarizer, SAMPLE_CHATS
from src.language_detector import detect_language, get_language_name, get_native_name
from src.privacy_manager import PrivacyManager

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(message)s")
logger = logging.getLogger(__name__)

# ============================================================
# Global State
# ============================================================

summarizer = None
privacy_manager = PrivacyManager()


def initialize_model(model_variant: str = "primary"):
    """Initialize the summarizer with the selected model."""
    global summarizer
    
    try:
        variant = "primary" if model_variant == "Qwen2.5-1.5B (Recommended)" else "compact"
        summarizer = ChatSummarizer(model_variant=variant)
        status = summarizer.setup()
        
        model_info = status["model"]
        return (
            f"✅ Model loaded successfully!\n\n"
            f"📦 Model: {model_info['name']}\n"
            f"🔢 Quantization: {model_info['quantization']} ({model_info['bits']}-bit)\n"
            f"💾 Size: {model_info.get('actual_size_mb', model_info['estimated_size_mb'])} MB\n"
            f"🔒 Privacy: All checks passed"
        )
    except Exception as e:
        return f"❌ Error loading model: {str(e)}\n\nMake sure to run: python -m src.quantizer download"


def summarize_chat(
    chat_text: str,
    language: str,
    summary_length: str,
):
    """Summarize the chat text."""
    global summarizer
    
    if summarizer is None:
        return "❌ Model not loaded. Click 'Load Model' first.", "", ""
    
    if not chat_text.strip():
        return "⚠️ Please enter chat text to summarize.", "", ""
    
    try:
        # Map language selection
        if language == "Auto-Detect":
            lang_code = None
        else:
            # Extract language code from display name
            lang_code = None
            for code, info in SUPPORTED_LANGUAGES.items():
                if info["name"] in language:
                    lang_code = code
                    break
        
        # Map summary length
        length_map = {
            "Short (2-3 sentences)": "short",
            "Medium (paragraph)": "medium",
            "Detailed (comprehensive)": "detailed",
        }
        length = length_map.get(summary_length, "medium")
        
        # Run summarization
        result = summarizer.summarize(
            chat_text=chat_text,
            language=lang_code,
            summary_length=length,
        )
        
        # Format stats
        stats = (
            f"🌐 Language: {result['language_name']} ({result['native_language_name']})\n"
            f"⏱️ Inference Time: {result['inference_time_ms']:.0f} ms\n"
            f"📏 Summary Length: {summary_length}\n"
            f"🤖 Model: {result['model']} ({result['quantization']})"
        )
        
        # Privacy report
        privacy_info = "\n".join(result["privacy_report"]["privacy_guarantees"])
        
        return result["summary"], stats, privacy_info
        
    except Exception as e:
        return f"❌ Error: {str(e)}", "", ""


def load_sample(language: str):
    """Load a sample chat for the selected language."""
    lang_map = {
        "Hindi (हिन्दी)": "hi",
        "Bengali (বাংলা)": "bn",
        "Tamil (தமிழ்)": "ta",
        "Telugu (తెలుగు)": "te",
        "English": "en",
    }
    
    lang_code = lang_map.get(language, "en")
    return SAMPLE_CHATS.get(lang_code, SAMPLE_CHATS["en"])


def get_environment_info():
    """Get system environment information."""
    info_lines = []
    
    try:
        import psutil
        mem = psutil.virtual_memory()
        info_lines.append(f"💻 Total RAM: {mem.total / (1024**3):.1f} GB")
        info_lines.append(f"📊 Available RAM: {mem.available / (1024**3):.1f} GB")
        info_lines.append(f"📈 RAM Usage: {mem.percent}%")
    except ImportError:
        info_lines.append("ℹ️ Install psutil for memory monitoring")
    
    import platform
    info_lines.append(f"🖥️ OS: {platform.system()} {platform.release()}")
    info_lines.append(f"🐍 Python: {platform.python_version()}")
    
    model_config = MODEL_CONFIG[ACTIVE_MODEL]
    info_lines.append(f"\n📦 Configured Model: {model_config['name']}")
    info_lines.append(f"🔢 Quantization: {model_config['quantization']} ({model_config['bits']}-bit)")
    info_lines.append(f"💾 Estimated Size: {model_config['estimated_size_mb']} MB")
    info_lines.append(f"🧠 Max RAM Budget: 2048 MB")
    
    return "\n".join(info_lines)


# ============================================================
# Build Gradio Interface
# ============================================================

# Custom CSS for premium look
CUSTOM_CSS = """
.gradio-container {
    font-family: 'Inter', 'Segoe UI', sans-serif !important;
    max-width: 1200px !important;
    margin: 0 auto !important;
}

.main-header {
    text-align: center;
    padding: 20px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border-radius: 16px;
    margin-bottom: 20px;
    color: white;
}

.main-header h1 {
    font-size: 2em;
    margin-bottom: 8px;
    color: white !important;
}

.main-header p {
    opacity: 0.9;
    font-size: 1.1em;
}

.privacy-badge {
    display: inline-block;
    background: rgba(255,255,255,0.2);
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 0.85em;
    margin-top: 8px;
}

footer {
    text-align: center;
    padding: 16px;
    opacity: 0.7;
    font-size: 0.85em;
}
"""

def build_interface():
    """Build the Gradio web interface."""
    
    with gr.Blocks(
        title="Privacy-First Indic SLM | On-Device Chat Summarizer",
    ) as demo:
        
        # Header
        gr.HTML("""
        <div class="main-header">
            <h1>🔒 Privacy-First Indic SLM</h1>
            <p>On-Device Multilingual Chat Summarizer</p>
            <div class="privacy-badge">🛡️ 100% On-Device • Zero Cloud • 4-bit Quantized</div>
        </div>
        """)
        
        with gr.Tabs():
            # ==========================================
            # Tab 1: Summarizer
            # ==========================================
            with gr.TabItem("💬 Chat Summarizer", id="summarizer"):
                with gr.Row():
                    with gr.Column(scale=1):
                        # Model loading
                        gr.Markdown("### ⚙️ Model Configuration")
                        model_selector = gr.Dropdown(
                            choices=[
                                "Qwen2.5-1.5B (Recommended)",
                                "Qwen2.5-0.5B (Ultra-Compact)",
                            ],
                            value="Qwen2.5-1.5B (Recommended)",
                            label="Select Model",
                        )
                        load_btn = gr.Button(
                            "🚀 Load Model",
                            variant="primary",
                            size="lg",
                        )
                        model_status = gr.Textbox(
                            label="Model Status",
                            lines=5,
                            interactive=False,
                            value="⏳ Model not loaded. Click 'Load Model' to start.",
                        )
                        
                        gr.Markdown("---")
                        
                        # Settings
                        gr.Markdown("### 🎛️ Settings")
                        language_selector = gr.Dropdown(
                            choices=[
                                "Auto-Detect",
                                "Hindi (हिन्दी)",
                                "Bengali (বাংলা)",
                                "Tamil (தமிழ்)",
                                "Telugu (తెలుగు)",
                                "Marathi (मराठी)",
                                "Gujarati (ગુજરાતી)",
                                "Kannada (ಕನ್ನಡ)",
                                "Malayalam (മലയാളം)",
                                "Punjabi (ਪੰਜਾਬੀ)",
                                "Odia (ଓଡ଼ିଆ)",
                                "Urdu (اردو)",
                                "English",
                            ],
                            value="Auto-Detect",
                            label="Language",
                        )
                        
                        summary_length = gr.Dropdown(
                            choices=[
                                "Short (2-3 sentences)",
                                "Medium (paragraph)",
                                "Detailed (comprehensive)",
                            ],
                            value="Medium (paragraph)",
                            label="Summary Length",
                        )
                    
                    with gr.Column(scale=2):
                        # Chat input
                        gr.Markdown("### 📝 Chat Input")
                        
                        with gr.Row():
                            sample_lang = gr.Dropdown(
                                choices=[
                                    "Hindi (हिन्दी)",
                                    "Bengali (বাংলা)",
                                    "Tamil (தமிழ்)",
                                    "Telugu (తెలుగు)",
                                    "English",
                                ],
                                value="Hindi (हिन्दी)",
                                label="Sample Language",
                                scale=2,
                            )
                            sample_btn = gr.Button(
                                "📋 Load Sample Chat",
                                variant="secondary",
                                scale=1,
                            )
                        
                        chat_input = gr.Textbox(
                            label="Paste your chat conversation here",
                            lines=12,
                            placeholder="Paste your WhatsApp, Telegram, or any chat messages here...\n\nExample:\nराहुल: नमस्ते, कल की मीटिंग के बारे में बात करते हैं\nप्रिया: हाँ, कल सुबह 10 बजे होगी",
                        )
                        
                        summarize_btn = gr.Button(
                            "✨ Summarize Chat",
                            variant="primary",
                            size="lg",
                        )
                        
                        # Output
                        gr.Markdown("### 📋 Summary")
                        summary_output = gr.Textbox(
                            label="Generated Summary",
                            lines=6,
                            interactive=False,
                        )
                        
                        with gr.Row():
                            stats_output = gr.Textbox(
                                label="📊 Stats",
                                lines=4,
                                interactive=False,
                            )
                            privacy_output = gr.Textbox(
                                label="🔒 Privacy Report",
                                lines=4,
                                interactive=False,
                            )
            
            # ==========================================
            # Tab 2: System Info
            # ==========================================
            with gr.TabItem("📊 System Info", id="sysinfo"):
                gr.Markdown("### 🖥️ System & Model Information")
                sys_info = gr.Textbox(
                    label="Environment",
                    lines=12,
                    interactive=False,
                    value=get_environment_info(),
                )
                refresh_btn = gr.Button("🔄 Refresh Info")
                refresh_btn.click(
                    fn=get_environment_info,
                    outputs=sys_info,
                )
            
            # ==========================================
            # Tab 3: About
            # ==========================================
            with gr.TabItem("ℹ️ About", id="about"):
                gr.Markdown("""
                ### 🔒 Privacy-First Indic SLM
                
                **An on-device Small Language Model for summarizing personal chats
                in multiple Indian languages — without sending data to the cloud.**
                
                ---
                
                #### 🌟 Key Features
                
                | Feature | Details |
                |---|---|
                | **🔒 Privacy** | All processing happens on-device. Network is blocked during inference. |
                | **🌐 Languages** | Hindi, Bengali, Tamil, Telugu, Marathi, Gujarati, Kannada, Malayalam, Punjabi, Odia, Urdu, English |
                | **🔢 Quantization** | 4-bit (Q4_K_M) for optimal size/quality balance |
                | **💾 RAM** | Fits within 2 GB of RAM |
                | **📱 Mobile-Ready** | Deployable on Android via llama.cpp |
                
                #### 🏗️ Architecture
                
                1. **Language Detection**: Unicode script analysis (offline, no ML)
                2. **Prompt Building**: Language-specific summarization instructions
                3. **Inference**: 4-bit quantized model via llama.cpp
                4. **Privacy**: Network blocked during inference, memory-only processing
                
                #### 🛠️ Tech Stack
                
                - **Model**: Qwen2.5-1.5B-Instruct (GGUF Q4_K_M)
                - **Runtime**: llama-cpp-python
                - **Quantization**: GGUF 4-bit via llama.cpp
                - **UI**: Gradio
                - **Mobile**: llama.cpp (Android NDK)
                
                ---
                
                *Built for the Eskillveda Summer Internship Program 2026*
                """)
        
        # Wire up events
        load_btn.click(
            fn=initialize_model,
            inputs=[model_selector],
            outputs=[model_status],
        )
        
        sample_btn.click(
            fn=load_sample,
            inputs=[sample_lang],
            outputs=[chat_input],
        )
        
        summarize_btn.click(
            fn=summarize_chat,
            inputs=[chat_input, language_selector, summary_length],
            outputs=[summary_output, stats_output, privacy_output],
        )
        
        # Footer
        gr.HTML("""
        <footer>
            <p>🔒 Privacy-First Indic SLM • On-Device • Zero Cloud • Open Source</p>
            <p>All chat data stays on your device. No data is ever sent to any server.</p>
        </footer>
        """)
    
    return demo


# ============================================================
# Main Entry Point
# ============================================================

if __name__ == "__main__":
    demo = build_interface()
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        theme=gr.themes.Soft(
            primary_hue="indigo",
            secondary_hue="purple",
            neutral_hue="slate",
            font=gr.themes.GoogleFont("Inter"),
        ),
        css=CUSTOM_CSS,
        show_error=True,
        favicon_path=None,
    )
