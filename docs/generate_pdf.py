"""Generate PDF from Markdown using fpdf2 (pure Python, no external dependencies)"""
from fpdf import FPDF
import re

class PDFGuide(FPDF):
    def __init__(self):
        super().__init__()
        self.add_font('NotoSans', '', 'C:/Windows/Fonts/segoeui.ttf', uni=True)
        self.add_font('NotoSans', 'B', 'C:/Windows/Fonts/segoeuib.ttf', uni=True)
        self.add_font('NotoSans', 'I', 'C:/Windows/Fonts/segoeuii.ttf', uni=True)
        self.add_font('Consolas', '', 'C:/Windows/Fonts/consola.ttf', uni=True)
        
    def header(self):
        if self.page_no() > 1:
            self.set_font('NotoSans', 'I', 8)
            self.set_text_color(120, 120, 120)
            self.cell(0, 8, 'Privacy-First Indic SLM — Interview Preparation Guide', 0, 1, 'R')
            self.line(10, 15, 200, 15)
            self.ln(2)
    
    def footer(self):
        self.set_y(-15)
        self.set_font('NotoSans', 'I', 8)
        self.set_text_color(120, 120, 120)
        self.cell(0, 10, f'Page {self.page_no()}/{{nb}}', 0, 0, 'C')

    def chapter_title(self, title, level=1):
        if level == 1:
            self.set_font('NotoSans', 'B', 20)
            self.set_text_color(15, 52, 96)
            self.ln(8)
            self.multi_cell(0, 10, title)
            self.set_draw_color(233, 69, 96)
            self.set_line_width(0.8)
            self.line(10, self.get_y() + 2, 200, self.get_y() + 2)
            self.ln(6)
        elif level == 2:
            self.set_font('NotoSans', 'B', 15)
            self.set_text_color(22, 33, 62)
            self.ln(6)
            self.multi_cell(0, 9, title)
            self.set_draw_color(15, 52, 96)
            self.set_line_width(0.5)
            self.line(10, self.get_y() + 1, 120, self.get_y() + 1)
            self.ln(4)
        elif level == 3:
            self.set_font('NotoSans', 'B', 12)
            self.set_text_color(83, 52, 131)
            self.ln(4)
            self.multi_cell(0, 8, title)
            self.ln(2)

    def body_text(self, text):
        self.set_font('NotoSans', '', 10)
        self.set_text_color(26, 26, 46)
        self.multi_cell(0, 6, text)
        self.ln(2)

    def bold_text(self, text):
        self.set_font('NotoSans', 'B', 10)
        self.set_text_color(15, 52, 96)
        self.multi_cell(0, 6, text)
        self.set_font('NotoSans', '', 10)
        self.set_text_color(26, 26, 46)

    def code_block(self, code):
        self.set_fill_color(26, 26, 46)
        self.set_text_color(168, 230, 207)
        self.set_font('Consolas', '', 9)
        lines = code.split('\n')
        x = self.get_x()
        self.ln(2)
        for line in lines:
            if self.get_y() > 270:
                self.add_page()
            self.set_x(12)
            self.cell(186, 5.5, '  ' + line, 0, 1, 'L', True)
        self.ln(3)
        self.set_text_color(26, 26, 46)

    def add_table(self, headers, rows):
        self.set_font('NotoSans', 'B', 9)
        self.set_fill_color(15, 52, 96)
        self.set_text_color(255, 255, 255)
        
        col_count = len(headers)
        col_width = 190 / col_count
        
        for header in headers:
            self.cell(col_width, 8, header, 1, 0, 'C', True)
        self.ln()
        
        self.set_font('NotoSans', '', 9)
        self.set_text_color(26, 26, 46)
        fill = False
        for row in rows:
            if fill:
                self.set_fill_color(248, 249, 250)
            else:
                self.set_fill_color(255, 255, 255)
            for cell_text in row:
                self.cell(col_width, 7, cell_text, 1, 0, 'L', True)
            self.ln()
            fill = not fill
        self.ln(3)

    def qa_block(self, question, answer):
        if self.get_y() > 240:
            self.add_page()
        self.set_font('NotoSans', 'B', 10)
        self.set_text_color(233, 69, 96)
        self.multi_cell(0, 6, question)
        self.ln(1)
        self.set_font('NotoSans', '', 10)
        self.set_text_color(26, 26, 46)
        self.multi_cell(0, 6, answer)
        self.ln(4)


def build_pdf():
    pdf = PDFGuide()
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=20)
    
    # ---- COVER PAGE ----
    pdf.add_page()
    pdf.ln(50)
    pdf.set_font('NotoSans', 'B', 28)
    pdf.set_text_color(15, 52, 96)
    pdf.cell(0, 15, 'Privacy-First Indic SLM', 0, 1, 'C')
    pdf.ln(5)
    pdf.set_font('NotoSans', '', 16)
    pdf.set_text_color(83, 52, 131)
    pdf.cell(0, 10, 'Complete Concept Guide &', 0, 1, 'C')
    pdf.cell(0, 10, 'Interview Preparation', 0, 1, 'C')
    pdf.ln(10)
    pdf.set_draw_color(233, 69, 96)
    pdf.set_line_width(1)
    pdf.line(60, pdf.get_y(), 150, pdf.get_y())
    pdf.ln(15)
    pdf.set_font('NotoSans', '', 12)
    pdf.set_text_color(80, 80, 80)
    pdf.cell(0, 8, 'On-Device Multilingual Chat Summarization', 0, 1, 'C')
    pdf.cell(0, 8, '4-Bit Quantized | 2GB RAM | 100% Offline | 11 Indian Languages', 0, 1, 'C')
    pdf.ln(20)
    pdf.set_font('NotoSans', '', 11)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 8, 'IIITG (Indian Institute of Information Technology Guwahati)', 0, 1, 'C')
    pdf.cell(0, 8, 'EskillVeda AI Engineer Internship', 0, 1, 'C')

    # ---- TABLE OF CONTENTS ----
    pdf.add_page()
    pdf.chapter_title('Table of Contents', 1)
    toc_items = [
        '1. What is an LLM / SLM?',
        '2. Why "Small" Language Model?',
        '3. What is Quantization?',
        '4. What is GGUF Format?',
        '5. How Does On-Device Inference Work?',
        '6. Privacy Architecture',
        '7. Language Detection (Unicode-Based)',
        '8. Prompt Engineering & Bifurcated Pipeline',
        '9. The Summarization Pipeline (End-to-End)',
        '10. Model Selection Journey',
        '11. Benchmarking & Validation',
        '12. Mobile Deployment Strategy',
        '13. Tools & Frameworks Used',
        '14. Project File Structure',
        '15. Interview Questions & Answers (50+ Questions)',
    ]
    for item in toc_items:
        pdf.set_font('NotoSans', '', 11)
        pdf.set_text_color(26, 26, 46)
        pdf.cell(0, 8, item, 0, 1)

    # ---- SECTION 1: LLM/SLM ----
    pdf.add_page()
    pdf.chapter_title('1. What is an LLM / SLM?', 1)
    
    pdf.chapter_title('LLM (Large Language Model)', 3)
    pdf.body_text('A Large Language Model is a deep learning model trained on massive amounts of text data. It learns patterns in language -- grammar, facts, reasoning -- by predicting the next word in a sentence.')
    pdf.body_text('Examples: GPT-4 (1.8 Trillion parameters), Llama-3-70B, Gemini Pro')
    
    pdf.chapter_title('SLM (Small Language Model)', 3)
    pdf.body_text('A Small Language Model is the same concept, but with far fewer parameters (typically under 3 Billion). This makes it possible to run on phones, laptops, and edge devices without needing expensive GPUs.')
    pdf.body_text('Examples: Gemma-2-2B, Qwen2.5-1.5B, Phi-3-Mini')
    
    pdf.chapter_title('What are "Parameters"?', 3)
    pdf.body_text('Parameters are the numerical weights inside the neural network. Think of them as the "knowledge" of the model. More parameters = more knowledge but needs more RAM. Fewer parameters = faster but less capable.')
    
    pdf.add_table(
        ['Model', 'Parameters', 'RAM (FP16)', 'Phone?'],
        [
            ['GPT-4', '~1.8 Trillion', '~3.6 TB', 'No'],
            ['Llama-3-70B', '70 Billion', '~140 GB', 'No'],
            ['Gemma-2-2B', '2.6 Billion', '~5.2 GB', 'With quantization'],
            ['Qwen2.5-1.5B', '1.5 Billion', '~3 GB', 'Yes, quantized'],
        ]
    )

    # ---- SECTION 2: Why Small ----
    pdf.add_page()
    pdf.chapter_title('2. Why "Small" Language Model?', 1)
    pdf.body_text('Our project has a strict constraint: run within 2GB of RAM on a mobile device. A full-size LLM like GPT-4 needs 3.6 Terabytes. Even a 7B model needs ~14GB. So we chose models with 1.5B to 2.6B parameters, which after quantization fit inside 1-2GB.')
    
    pdf.chapter_title('The Trade-off', 3)
    pdf.body_text('Smaller models are less intelligent. They struggle with complex reasoning, following many instructions simultaneously, and understanding low-resource languages like Tamil and Telugu.')
    pdf.body_text('We discovered this first-hand: Qwen2.5-1.5B could handle English perfectly but hallucinated when processing Tamil and Telugu. This led us to upgrade to Gemma-2-2B-It.')

    # ---- SECTION 3: Quantization ----
    pdf.add_page()
    pdf.chapter_title('3. What is Quantization?', 1)
    
    pdf.chapter_title('The Problem', 3)
    pdf.body_text('Every parameter uses 16 bits (FP16) of storage by default. For a 2.6B parameter model: 2.6 billion x 2 bytes = 5.2 GB. That is too big for our 2GB budget.')
    
    pdf.chapter_title('The Solution', 3)
    pdf.body_text('Quantization compresses each parameter from 16 bits down to 4 bits. 2.6 billion x 0.5 bytes = 1.3 GB. It fits!')
    pdf.body_text('Analogy: Imagine storing pi (3.141592653589793). In FP16, you keep all decimal places. In 4-bit, you round to 3.14. Tiny precision loss, massive space savings.')
    
    pdf.add_table(
        ['Quant Type', 'Bits', 'Size (Gemma-2)', 'Quality Loss', 'Our Choice?'],
        [
            ['FP16', '16', '~5.2 GB', '0% (original)', 'Too big'],
            ['Q8_0', '8', '~2.6 GB', '~0.1%', 'Still too big'],
            ['Q4_K_M', '4', '~1.63 GB', '<1%', 'CHOSEN'],
            ['Q4_0', '4', '~1.4 GB', '~2%', 'Slightly worse'],
            ['Q2_K', '2', '~0.7 GB', '~10%', 'Too much loss'],
        ]
    )

    # ---- SECTION 4: GGUF ----
    pdf.chapter_title('4. What is GGUF Format?', 1)
    pdf.body_text('GGUF stands for GPT-Generated Unified Format. It is the standard file format used by llama.cpp to store quantized models.')
    pdf.body_text('Key advantages:')
    pdf.body_text('  - Single file: weights + config + tokenizer packed into one .gguf file')
    pdf.body_text('  - CPU-optimized: runs fast without a GPU')
    pdf.body_text('  - Cross-platform: Windows, Linux, macOS, Android, iOS')
    pdf.body_text('Our model file: gemma-2-2b-it-Q4_K_M.gguf (1,629 MB)')

    # ---- SECTION 5: On-Device Inference ----
    pdf.add_page()
    pdf.chapter_title('5. How Does On-Device Inference Work?', 1)
    pdf.body_text('Inference is the process of giving a trained model an input and getting an output. No training happens -- it is purely the prediction phase.')
    
    pdf.chapter_title('Our Inference Stack', 3)
    pdf.code_block('User Input (Chat Text)\n    |\n    v\nPython Application\n    |\n    v\nllama-cpp-python (Python bindings)\n    |\n    v\nllama.cpp (C/C++ inference engine)\n    |\n    v\nGGUF Model File (loaded into RAM)\n    |\n    v\nGenerated Summary Output')
    
    pdf.chapter_title('Token Generation (Autoregressive)', 3)
    pdf.body_text('The model generates one token at a time. For each token: (1) read all previous tokens, (2) calculate probability scores for every possible next token (~150,000+ options), (3) pick the most likely one, (4) append and repeat.')

    # ---- SECTION 6: Privacy ----
    pdf.add_page()
    pdf.chapter_title('6. Privacy Architecture', 1)
    pdf.body_text('Our app summarizes personal chat messages containing private conversations, financial info, medical details. Sending this to the cloud is unacceptable.')
    
    pdf.chapter_title('1. Socket-Level Network Blocking', 3)
    pdf.body_text('During inference, we literally disable Python\'s ability to make network connections by replacing socket.socket with a function that throws a PrivacyViolationError.')
    pdf.code_block('# Save the original socket\nself._original_socket = socket.socket\n\n# Replace with blocker\ndef blocked_socket(*args, **kwargs):\n    raise PrivacyViolationError(\n        "Network access blocked!"\n    )\nsocket.socket = blocked_socket')
    
    pdf.chapter_title('2. Memory-Only Processing', 3)
    pdf.body_text('Chat text is stored only in Python variables (RAM). Never written to disk. Garbage collected after summarization.')
    
    pdf.chapter_title('3. No Telemetry', 3)
    pdf.body_text('Zero analytics, usage data, or error reports sent to any server.')
    
    pdf.chapter_title('4. Android: No INTERNET Permission', 3)
    pdf.body_text('The Android app manifest does not request network access. The OS blocks all connections at the kernel level.')

    # ---- SECTION 7: Language Detection ----
    pdf.add_page()
    pdf.chapter_title('7. Language Detection (Unicode-Based)', 1)
    pdf.body_text('Every Indian script has a unique Unicode character range. We scan each character in the chat and count which script has the most characters.')
    
    pdf.add_table(
        ['Language', 'Script', 'Unicode Range'],
        [
            ['Hindi', 'Devanagari', 'U+0900 - U+097F'],
            ['Bengali', 'Bengali', 'U+0980 - U+09FF'],
            ['Tamil', 'Tamil', 'U+0B80 - U+0BFF'],
            ['Telugu', 'Telugu', 'U+0C00 - U+0C7F'],
            ['Gujarati', 'Gujarati', 'U+0A80 - U+0AFF'],
            ['Kannada', 'Kannada', 'U+0C80 - U+0CFF'],
            ['Malayalam', 'Malayalam', 'U+0D00 - U+0D7F'],
        ]
    )
    pdf.body_text('Why not ML-based detection? ML detectors need extra RAM, may make network calls, and require training data. Unicode detection is deterministic, fast, and zero-dependency.')

    # ---- SECTION 8: Prompt Engineering ----
    pdf.add_page()
    pdf.chapter_title('8. Prompt Engineering & Bifurcated Pipeline', 1)
    pdf.body_text('A single prompt doesn\'t work for all languages. So we built two separate pipelines:')
    pdf.body_text('  - English/Hinglish Pipeline (Stable): Uses English prompt templates')
    pdf.body_text('  - Indic Pipeline (Hindi/Bengali/Tamil/Telugu): Uses native-language prompts')
    
    pdf.chapter_title('Why Native Prompts?', 3)
    pdf.body_text('When you give a small model instructions in English but ask it to output in Hindi, the model\'s "brain" gets confused. Writing instructions in Hindi forces the model to stay in Hindi mode throughout.')

    # ---- SECTION 9: Pipeline ----
    pdf.chapter_title('9. The Summarization Pipeline', 1)
    pdf.body_text('Step 1: User pastes chat text')
    pdf.body_text('Step 2: Language Detection (Unicode script analysis)')
    pdf.body_text('Step 3: Prompt Building (select correct template)')
    pdf.body_text('Step 4: Privacy Lock (block all network sockets)')
    pdf.body_text('Step 5: Model Inference (Gemma-2 via llama.cpp)')
    pdf.body_text('Step 6: Post-Processing (clean formatting, validate)')
    pdf.body_text('Step 7: Privacy Unlock (restore sockets)')
    pdf.body_text('Step 8: Output summary to user')

    # ---- SECTION 10: Model Selection Journey ----
    pdf.add_page()
    pdf.chapter_title('10. Model Selection Journey', 1)
    
    pdf.chapter_title('Phase 1: Qwen2.5-1.5B-Instruct', 3)
    pdf.body_text('Smallest model with decent multilingual support. 986 MB after quantization. English/Hinglish: excellent. Tamil/Telugu: FAILING -- hallucinated completely unrelated topics.')
    
    pdf.chapter_title('Phase 2: Root Cause Analysis', 3)
    pdf.body_text('Tamil: model converted a meeting chat into "appointments at Ripport Port" (hallucinated).')
    pdf.body_text('Telugu: model confused "Repu" (Telugu for "tomorrow") with a place called "Repu mill".')
    pdf.body_text('Diagnosis: MODEL LIMITATION. 1.5B parameters is insufficient for South Indian scripts.')
    
    pdf.chapter_title('Phase 3: Native Prompt Experiment', 3)
    pdf.body_text('Tested native-language prompts. Hindi improved slightly. Tamil/Telugu still failed. Confirmed model limitation.')
    
    pdf.chapter_title('Phase 4: Upgraded to Gemma-2-2B-It', 3)
    pdf.body_text('Google\'s Gemma-2 has exceptionally dense multilingual alignment. 1.63 GB after Q4_K_M. All languages now produce coherent summaries.')
    pdf.bold_text('Key Takeaway: "We scientifically benchmarked, diagnosed failures, ran controlled experiments, and made a data-driven decision to upgrade."')

    # ---- SECTION 11: Benchmarking ----
    pdf.add_page()
    pdf.chapter_title('11. Benchmarking & Validation', 1)
    
    pdf.add_table(
        ['Language', 'Quality Score', 'Status'],
        [
            ['English', '1.00', 'Excellent'],
            ['Hinglish', '1.00', 'Excellent'],
            ['Hindi', '1.00', 'Excellent'],
            ['Bengali', '1.00', 'Excellent'],
            ['Tamil', '1.00', 'Excellent'],
            ['Telugu', '1.00', 'Excellent'],
        ]
    )
    pdf.body_text('If confidence score drops below 0.5, the system returns a graceful fallback message instead of a potentially wrong summary.')

    # ---- SECTION 12: Mobile Deployment ----
    pdf.chapter_title('12. Mobile Deployment Strategy', 1)
    pdf.code_block('Android App (Kotlin)\n    |\nJNI Bridge (Java <-> C)\n    |\nllama.cpp (C/C++)\n    |\nGGUF Model in Memory\n    |\nAndroid OS (No INTERNET permission)')

    # ---- SECTION 13: Tools ----
    pdf.add_page()
    pdf.chapter_title('13. Tools & Frameworks Used', 1)
    pdf.add_table(
        ['Tool', 'Purpose', 'Why Chosen'],
        [
            ['llama.cpp', 'Inference engine', 'Fastest CPU inference for GGUF'],
            ['llama-cpp-python', 'Python bindings', 'Easy prototyping'],
            ['HuggingFace Hub', 'Model download', 'Industry standard'],
            ['GGUF', 'Model format', 'Single-file, cross-platform'],
            ['Gradio', 'Web demo UI', 'Quick beautiful interfaces'],
            ['Unicode Analysis', 'Language detection', 'Zero-dependency, private'],
        ]
    )

    # ---- SECTION 14: File Structure ----
    pdf.chapter_title('14. Project File Structure', 1)
    pdf.code_block('SLM/\n+-- config/model_config.py      # Model configs, prompts\n+-- src/language_detector.py    # Unicode language detection\n+-- src/model_loader.py         # GGUF model loading\n+-- src/privacy_manager.py      # Socket blocking, privacy\n+-- src/quantizer.py            # Model download\n+-- src/summarizer.py           # Core pipeline\n+-- demo/app.py                 # Gradio Web UI\n+-- demo/cli_demo.py            # CLI demo\n+-- tests/run_multilingual_benchmark.py\n+-- docs/approach.md\n+-- docs/architecture.md\n+-- docs/benchmarks.md\n+-- README.md')

    # ---- SECTION 15: INTERVIEW Q&A ----
    pdf.add_page()
    pdf.chapter_title('15. Interview Questions & Answers', 1)
    
    pdf.chapter_title('Category A: Project-Specific', 2)
    
    pdf.qa_block(
        'Q1: What is your project about?',
        'I built a Privacy-First Indic SLM -- an on-device chat summarization engine that can summarize personal conversations in 6 Indian languages (English, Hinglish, Hindi, Bengali, Tamil, Telugu) without sending any data to the cloud. The model is 4-bit quantized and runs within 2GB of RAM.'
    )
    pdf.qa_block(
        'Q2: Why did you choose Gemma-2-2B-It?',
        'I initially started with Qwen2.5-1.5B (986 MB). Through systematic benchmarking, I discovered the 1.5B model hallucinated with Tamil and Telugu. I ran a Root Cause Analysis and confirmed this was a model limitation. Gemma-2-2B-It has denser multilingual alignment and fits within 2GB at Q4_K_M (1.63 GB).'
    )
    pdf.qa_block(
        'Q3: What is Q4_K_M quantization?',
        'Q4_K_M is a 4-bit quantization scheme from the K-quants family. The "K" stands for k-means clustering -- it uses k-means to find optimal quantization bins instead of uniform rounding. The "M" means Medium balance. It reduces model size by ~70% with less than 1% quality degradation.'
    )
    pdf.qa_block(
        'Q4: How do you ensure no data leaves the device?',
        'Three layers: (1) Socket blocking -- monkey-patch socket.socket to throw PrivacyViolationError during inference. (2) Memory-only -- chat text never written to disk. (3) On Android, no INTERNET permission in the manifest.'
    )
    pdf.qa_block(
        'Q5: How does language detection work?',
        'Unicode script analysis. Each Indian language uses a unique Unicode range. I scan each character, count which range has the most characters, and that determines the language. Deterministic, zero extra memory, no network calls.'
    )
    pdf.qa_block(
        'Q6: What was the biggest challenge?',
        'The Tamil/Telugu hallucination problem. Qwen-1.5B generated summaries about "Ripport Port" for Tamil chats and confused "Repu" (Telugu for tomorrow) with a place. Through controlled experiments, I proved it was a model limitation and upgraded to Gemma-2.'
    )
    pdf.qa_block(
        'Q7: Difference between system prompt and user prompt?',
        'A system prompt sets overall behavior ("You are a summarizer"). A user prompt contains the task ("Summarize this chat"). Not all models support system prompts -- Gemma-2 doesn\'t, so I merged both into a single user message.'
    )
    pdf.qa_block(
        'Q8: How do you handle Hinglish?',
        'Hinglish uses Latin characters, so Unicode detection classifies it as English. It goes through the English pipeline. The model understands Hinglish because it was trained on large amounts of mixed Hindi-English data.'
    )
    pdf.qa_block(
        'Q9: What is your confidence scoring system?',
        'Three checks: (1) Name Preservation -- are names from the chat in the summary? (2) Date/Time Preservation -- are dates preserved? (3) Hallucination Check -- did the model invent facts? Average score below 0.5 triggers a graceful fallback message.'
    )
    pdf.qa_block(
        'Q10: Can this run on a budget Android phone?',
        'Yes, the model needs ~1.7 GB RAM. Most phones from 2020 have 3-4 GB. For very budget phones with 2 GB total, we have a compact variant (Qwen2.5-0.5B, 398 MB).'
    )

    pdf.add_page()
    pdf.chapter_title('Category B: Core AI Concepts', 2)
    
    pdf.qa_block(
        'Q11: What is a Transformer?',
        'A neural network architecture from the 2017 "Attention Is All You Need" paper. It uses Self-Attention to let every word "look at" every other word for context. Unlike RNNs that process sequentially, Transformers process all words in parallel.'
    )
    pdf.qa_block(
        'Q12: What is Self-Attention?',
        'For each word, it calculates how much attention to pay to every other word. In "The cat sat because it was tired," "it" attends strongly to "cat." Computed using Query (Q), Key (K), and Value (V) vectors.'
    )
    pdf.qa_block(
        'Q13: Training vs Inference?',
        'Training: teaching the model by showing billions of examples and adjusting weights. Needs massive GPUs. Inference: using the trained model to predict. Much cheaper, can run on a single CPU. Our project only does inference.'
    )
    pdf.qa_block(
        'Q14: What is Tokenization?',
        'Converting text into numbers the model can process. "summarization" might become ["summar", "ization"] mapped to numbers [15234, 8921]. The model works with numbers internally.'
    )
    pdf.qa_block(
        'Q15: What is Temperature?',
        'Controls randomness. Temperature=0: always picks most probable word (deterministic). Temperature=1: normal randomness. >1: very random. We use 0.2 because summaries should be factual, not creative.'
    )
    pdf.qa_block(
        'Q16: What is Top-p (Nucleus Sampling)?',
        'Only considers tokens whose combined probability exceeds p. With top_p=0.9, the model considers tokens making up 90% of probability mass, ignoring unlikely tokens.'
    )
    pdf.qa_block(
        'Q17: What is the KV Cache?',
        'Stores Key/Value vectors from previous tokens so they don\'t need recomputation. Makes generation much faster. Uses extra RAM -- why our model needs ~1.7 GB despite 1.63 GB file size.'
    )
    pdf.qa_block(
        'Q18: What is RAG?',
        'Retrieval-Augmented Generation. Enhance an LLM by retrieving relevant documents from a database before answering. Reduces hallucinations. Useful for EdTech AI tutors answering from textbooks.'
    )
    pdf.qa_block(
        'Q19: Fine-Tuning vs Prompt Engineering?',
        'Prompt Engineering: change instructions without modifying the model. Quick but limited. Fine-Tuning: retrain the model on specific data. Expensive but powerful. We learned that when the model fundamentally can\'t understand a language, no prompt engineering can fix it.'
    )
    pdf.qa_block(
        'Q20: What is LoRA?',
        'Low-Rank Adaptation. Efficient fine-tuning that freezes the original model and adds small trainable adapter matrices (~1-10M params). Can fine-tune a 2.6B model on a single consumer GPU.'
    )

    pdf.add_page()
    pdf.chapter_title('Category C: Framework Questions', 2)
    
    pdf.qa_block(
        'Q21: What is LangChain?',
        'Python framework for LLM applications. Provides abstractions for prompt templates, chains (sequences of LLM calls), tools (calculator, web search), and memory (conversation history).'
    )
    pdf.qa_block(
        'Q22: What is LangGraph?',
        'Built on LangChain. Adds stateful, multi-step agent workflows with cycles. LangChain is linear (A->B->C). LangGraph allows looping, self-evaluation, and decision-making. Models workflows as graphs with nodes and edges.'
    )
    pdf.qa_block(
        'Q23: What is MCP (Model Context Protocol)?',
        'Open standard by Anthropic for AI assistants to connect to external data sources (files, databases, APIs). Like USB for AI -- a universal plug.'
    )
    pdf.qa_block(
        'Q24: What is HuggingFace?',
        'Largest open-source platform for ML models. Hosts 500,000+ pre-trained models. We download our Gemma-2 GGUF from HuggingFace. It\'s GitHub for AI models.'
    )

    pdf.add_page()
    pdf.chapter_title('Category D: Advanced Questions', 2)
    
    pdf.qa_block(
        'Q25: Why not use a cloud API?',
        'Three reasons: (1) Privacy -- cloud APIs transmit your data to third parties. (2) Offline access -- works without internet. (3) Cost -- on-device inference is free after model download.'
    )
    pdf.qa_block(
        'Q26: Decoder-Only vs Encoder-Decoder models?',
        'Encoder-Decoder (T5, BART): encoder reads input, decoder generates output. Decoder-Only (GPT, Gemma): reads input and continues generating. We chose decoder-only because the GGUF/llama.cpp ecosystem supports them, and modern decoder-only models match encoder-decoder quality.'
    )
    pdf.qa_block(
        'Q27: How would you improve this with more time?',
        '(1) LoRA fine-tuning on Indian chat data, (2) More languages (Marathi, Gujarati, Kannada), (3) Speech-to-text via Whisper, (4) Larger context window (8192 tokens), (5) Streaming real-time output.'
    )
    pdf.qa_block(
        'Q28: What is Hallucination in LLMs?',
        'When an LLM generates confident text that is factually wrong or made up. Our Qwen-1.5B hallucinated "Ripport Port" in Tamil -- a non-existent location. We mitigate with confidence scoring and fallback messages.'
    )
    pdf.qa_block(
        'Q29: What is Prompt Injection?',
        'When users craft input to override system instructions. Low risk in our case: (1) model only summarizes, no tool access, (2) worst case is a bad summary, not a security breach, (3) socket blocking prevents data exfiltration.'
    )
    pdf.qa_block(
        'Q30: What are Embeddings?',
        'Numerical vectors representing text meaning. Similar words are close together in vector space. Foundation of semantic search and RAG systems.'
    )
    pdf.qa_block(
        'Q31: What is an "Agentic AI" system?',
        'AI that autonomously plans, executes, evaluates, and retries tasks. Unlike chatbots, agents use tools, evaluate their own output, and complete multi-step workflows. LangGraph is the primary framework for this.'
    )

    pdf.add_page()
    pdf.chapter_title('Category E: Quick-Fire Questions', 2)
    
    pdf.qa_block('Q32: GGUF stands for?', 'GPT-Generated Unified Format.')
    pdf.qa_block('Q33: GPU vs CPU inference?', 'GPU is 10-50x faster but needs a graphics card. CPU is slower but works everywhere. We use CPU.')
    pdf.qa_block('Q34: What is batch size?', 'Tokens processed together in one forward pass. Larger batches = more RAM but faster. We use 256.')
    pdf.qa_block('Q35: What is repeat_penalty?', 'Discourages the model from repeating words. We use 1.1 (slight penalty).')
    pdf.qa_block('Q36: What is perplexity?', 'How "surprised" a model is by text. Lower = better understanding. Used to measure quantization quality.')
    pdf.qa_block('Q37: Context length 2048 tokens = how many words?', 'Approximately 1,500-1,800 English words (~3-4 pages).')
    pdf.qa_block('Q38: Abstractive vs Extractive summarization?', 'Extractive picks existing sentences. Abstractive generates new sentences. Our model does abstractive.')
    pdf.qa_block('Q39: Most important lesson from this project?', 'Prompt engineering has limits. If the model can\'t understand a language, no prompt can fix it. You need a better model or fine-tuning.')
    pdf.qa_block('Q40: How does this scale to millions of users?', 'On-device inference scales infinitely for free. Each phone runs its own copy. No servers, no API costs, no rate limits.')

    # ---- FINAL TIPS ----
    pdf.add_page()
    pdf.chapter_title('Final Interview Tips', 1)
    
    tips = [
        ('1. Be honest about limitations.', 'Tamil/Telugu had issues on 1.5B. I benchmarked, diagnosed, and upgraded.'),
        ('2. Show your debugging process.', 'Interviewers love systematic problem-solvers, not just coders.'),
        ('3. Connect to their work.', 'EskillVeda = EdTech + AI. Frame answers around helping students learn.'),
        ('4. Know your numbers.', 'Model: 1.63 GB. RAM: 1.7 GB. Quantization: 4-bit Q4_K_M. Params: 2.6B.'),
        ('5. Be confident.', 'You built a production-grade, privacy-first, multilingual AI system from scratch.'),
    ]
    for title, desc in tips:
        pdf.qa_block(title, desc)
    pdf.ln(10)
    pdf.set_draw_color(233, 69, 96)
    pdf.set_line_width(1)
    pdf.line(60, pdf.get_y(), 150, pdf.get_y())
    pdf.ln(8)
    pdf.set_font('NotoSans', 'I', 12)
    pdf.set_text_color(83, 52, 131)
    pdf.cell(0, 10, 'Good luck with your interview!', 0, 1, 'C')
    pdf.cell(0, 10, 'You have already proven you can build real AI systems.', 0, 1, 'C')

    # Save
    output = 'c:/Users/HARSH/Documents/SLM/docs/Interview_Preparation_Guide.pdf'
    pdf.output(output)
    print(f"PDF generated successfully: {output}")
    print(f"Total pages: {pdf.page_no()}")

if __name__ == '__main__':
    build_pdf()
