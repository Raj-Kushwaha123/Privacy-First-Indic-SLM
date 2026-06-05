# Complete Code Explanation — Beginner Friendly

I will explain every single file in your project as if you have never written Python before. After reading this, you will be able to explain any line of code to an interviewer.

---

## File 1: `config/model_config.py` — The Settings File

**What it does:** This is like the "Settings app" of your project. It stores all the configuration values — which model to use, what languages to support, what instructions to give the AI, etc. No actual logic runs here. It just stores data.

### The Important Parts:

```python
MODEL_CONFIG = {
    "primary": {
        "name": "Qwen2.5-1.5B-Instruct",
        "hf_repo": "Qwen/Qwen2.5-1.5B-Instruct-GGUF",
        "hf_filename": "qwen2.5-1.5b-instruct-q4_k_m.gguf",
        ...
    },
    "gemma_2b": {
        "name": "Gemma-2-2B-It",
        "hf_repo": "bartowski/gemma-2-2b-it-GGUF",
        "hf_filename": "gemma-2-2b-it-Q4_K_M.gguf",
        ...
    },
}
```

**In simple words:** This is a Python dictionary (like a phone book). It stores info about each model we can use. `hf_repo` is the address on HuggingFace (the website where we download the model). `hf_filename` is the actual file name of the model.

```python
ACTIVE_MODEL = "gemma_2b"
```

**In simple words:** This single line decides which model runs. Change it to `"primary"` and the app switches to Qwen. Change it to `"gemma_2b"` and it uses Gemma. Like a switch.

```python
SUPPORTED_LANGUAGES = {
    "hi": {
        "name": "Hindi",
        "native_name": "हिन्दी",
        "script": "Devanagari",
        "unicode_range": (0x0900, 0x097F),
    },
    "bn": { ... },
    "ta": { ... },
    ...
}
```

**In simple words:** This is a list of all Indian languages we support. For each language, we store:
- Its English name ("Hindi")
- Its native name ("हिन्दी")
- Which script it uses ("Devanagari")
- The Unicode number range where its characters live (0x0900 to 0x097F)

The `0x` prefix means the number is in hexadecimal (base-16). `0x0900` = 2304 in normal decimal. So Hindi characters have code numbers between 2304 and 2431.

```python
SYSTEM_PROMPT = """You are a helpful assistant that summarizes chat conversations..."""
```

**In simple words:** This is the instruction we give to the AI before showing it the chat. Think of it like telling a new employee: "Your job is to read chats and write short summaries. Here are the rules you must follow..."

```python
NATIVE_INDIC_PROMPTS = {
    "hi": """आप एक बहुभाषी चैट सारांशकर्ता हैं। ...""",
    "bn": """আপনি একজন চ্যাট সারসংক্ষেপকারী। ...""",
    "ta": """நீங்கள் ஒரு அரட்டை சுருக்காளர். ...""",
    "te": """మీరు చాట్ సారాంశకర్త. ...""",
}
```

**In simple words:** These are the same instructions but written in each native language. We write them in Hindi/Bengali/Tamil/Telugu because when you give a small AI model English instructions but expect Hindi output, it gets confused and outputs English instead.

---

## File 2: `src/language_detector.py` — The Language Identifier

**What it does:** When a user pastes a chat, this file figures out which language the chat is written in. It does this by looking at the characters used.

### How it works, line by line:

```python
SCRIPT_RANGES = {
    "Devanagari": (0x0900, 0x097F),   # Hindi characters live here
    "Bengali":    (0x0980, 0x09FF),    # Bengali characters live here
    "Tamil":      (0x0B80, 0x0BFF),    # Tamil characters live here
    ...
}
```

**In simple words:** Every character in the world has a unique number (called Unicode). Hindi characters have numbers 2304-2431. Bengali characters have numbers 2432-2559. This dictionary maps each script to its number range.

```python
def _identify_script(char: str) -> Optional[str]:
    code_point = ord(char)                    # Get the number of this character
    for script_name, (start, end) in SCRIPT_RANGES.items():
        if start <= code_point <= end:         # Is this number within a known range?
            return script_name                 # Yes! Return which script it belongs to
    return None                                # Not an Indian or English character
```

**In simple words:** Give this function any single character (like "क" or "த"). It converts the character to its Unicode number using `ord()`. Then it checks: "Is this number between 2304-2431? If yes, it's Devanagari. Is it between 2944-3071? If yes, it's Tamil." And so on.

`ord("क")` returns `2325`. That falls in the range 2304-2431, so it returns "Devanagari".

```python
def _count_script_chars(text: str) -> Counter:
    script_counts = Counter()
    for char in text:                      # Loop through every character
        script = _identify_script(char)    # What script is this character?
        if script:
            script_counts[script] += 1     # Add 1 to that script's count
    return script_counts
```

**In simple words:** This loops through every character in the entire chat text and counts how many characters belong to each script. If a chat has 200 Devanagari characters and 50 Latin characters, the counter will say `{"Devanagari": 200, "Latin": 50}`.

```python
def detect_language(text: str) -> str:
    script_counts = _count_script_chars(text)
    dominant_script = script_counts.most_common(1)[0][0]  # Which script has the most characters?
    
    if dominant_script == "Devanagari":
        return _distinguish_hindi_marathi(text)  # Special case: Hindi and Marathi use same script!
    
    return SCRIPT_TO_LANG.get(dominant_script, "en")  # Map script to language code
```

**In simple words:** This is the main function. It counts all characters, finds which script appears the most, and maps it to a language code ("hi", "bn", "ta", etc.). 

There's one tricky part: Hindi and Marathi both use the Devanagari script. So if we detect Devanagari, we call a special function that looks for unique Marathi words (like "आहे", "नाही") vs Hindi words (like "है", "नहीं") to tell them apart.

---

## File 3: `src/privacy_manager.py` — The Security Guard

**What it does:** This file makes sure that while the AI is reading your private messages, absolutely no data can escape to the internet.

### The Core Trick:

```python
def _block_network(self):
    self._original_connect = socket.socket.connect   # Save the original "connect to internet" function
    
    def blocked_connect(sock_self, address):
        # Allow localhost (our own computer) — needed for the web UI
        if address[0] in ("127.0.0.1", "localhost"):
            return _orig_conn(sock_self, address)    # OK, allow local connections
        
        # Block everything else!
        raise PrivacyViolationError(
            f"Network access blocked! Attempted to connect to {address}"
        )
    
    socket.socket.connect = blocked_connect   # Replace the real function with our blocker!
```

**In simple words:** Every time any Python program wants to connect to the internet, it uses a function called `socket.socket.connect`. This code does something very clever — it **replaces** that function with our own version that throws an error. 

It's like replacing the front door of a building with a brick wall. Anyone who tries to walk through it (connect to the internet) will hit the wall (get an error).

We do allow connections to `127.0.0.1` (localhost = your own computer) because the Gradio web UI needs that to show the interface in your browser.

```python
def _unblock_network(self):
    socket.socket.connect = self._original_connect   # Put the original function back
```

**In simple words:** After summarization is done, we put the real door back. The internet works normally again.

```python
@contextmanager
def private_session(self):
    self._block_network()      # Block internet
    try:
        yield self             # Run the summarization code here
    finally:
        self._unblock_network()  # Always unblock, even if there's an error
```

**In simple words:** This is a "context manager" (the `with` keyword in Python). It's like a sandwich: 
1. Top bread: Block the internet
2. Filling: Run the AI summarization
3. Bottom bread: Unblock the internet

The `finally` keyword guarantees step 3 always happens, even if step 2 crashes. So the internet always gets restored.

**Usage:**
```python
with privacy_manager.private_session():
    # Inside here, internet is blocked!
    summary = model.generate(chat_text)
# Outside here, internet is normal again
```

---

## File 4: `src/model_loader.py` — The Model Manager

**What it does:** This file handles downloading the AI model from HuggingFace (one time only) and loading it into RAM so it's ready to generate summaries.

### Key Parts:

```python
def download_model(self):
    from huggingface_hub import hf_hub_download
    
    downloaded_path = hf_hub_download(
        repo_id=self.config["hf_repo"],       # "bartowski/gemma-2-2b-it-GGUF"
        filename=self.config["hf_filename"],   # "gemma-2-2b-it-Q4_K_M.gguf"
        local_dir=str(MODELS_DIR),             # Save to ./models/ folder
    )
```

**In simple words:** This uses the `huggingface_hub` library to download the model file. It's like downloading a movie from a website — you give it the URL (`repo_id`) and filename, and it downloads the file to your `models/` folder. This only happens once. After that, the model lives on your computer forever.

```python
def load_model(self):
    from llama_cpp import Llama
    
    self._model = Llama(
        model_path=str(self.model_path),         # Path to the .gguf file
        n_ctx=INFERENCE_CONFIG["n_ctx"],          # 1024 = context window size
        n_threads=INFERENCE_CONFIG["n_threads"],  # Use all CPU cores
        n_gpu_layers=0,                           # No GPU, CPU only
        n_batch=256,                              # Process 256 tokens at a time
        use_mmap=True,                            # Memory-map for efficiency
    )
```

**In simple words:** This loads the 1.63 GB model file into RAM using the `Llama` class from `llama-cpp-python`. 

Key settings:
- `n_ctx=1024`: The model can "see" up to 1024 tokens at once (about 750 words)
- `n_threads`: Uses all your CPU cores for faster processing
- `n_gpu_layers=0`: We don't use a GPU — pure CPU mode
- `use_mmap=True`: "Memory mapping" — instead of loading the entire 1.63 GB into RAM at once, it loads parts on-demand. Very efficient!

```python
def generate_chat(self, messages: list) -> str:
    output = self._model.create_chat_completion(
        messages=messages,    # The instructions + chat text
        max_tokens=256,       # Maximum words in the summary
        temperature=0.2,      # Low = more predictable, less creative
    )
    return output["choices"][0]["message"]["content"].strip()
```

**In simple words:** This sends the instructions to the model and gets the summary back. 
- `messages` is a list containing our prompt (instructions + chat text)
- `temperature=0.2` makes the AI very predictable and factual (good for summaries)
- The model returns a complex dictionary, and we extract just the text from it

---

## File 5: `src/summarizer.py` — The Brain (Main Pipeline)

**What it does:** This is the BOSS file. It connects everything together: language detection → prompt building → privacy locking → AI inference → validation. This is where the magic happens.

### The Main Flow:

```python
class ChatSummarizer:
    def __init__(self):
        self.model_loader = ModelLoader()        # Create the model manager
        self.privacy_manager = PrivacyManager()  # Create the security guard
```

**In simple words:** When you create a `ChatSummarizer`, it creates a `ModelLoader` (to handle the AI model) and a `PrivacyManager` (to handle privacy). These are the two main workers.

```python
def setup(self):
    if not self.model_loader.is_model_downloaded():
        self.model_loader.download_model()    # Download if not present
    
    self.model_loader.load_model()            # Load into RAM
    self.privacy_manager.verify_environment() # Check privacy is OK
```

**In simple words:** This is called once when the app starts. It downloads the model (if needed), loads it into RAM, and verifies the privacy setup.

### The Core Function — `summarize()`:

```python
def summarize(self, chat_text, language=None, summary_length="medium", enforce_privacy=True):
```

This is the function that does everything. Let me walk through it:

**Step 1: Detect the language**
```python
if language is None:
    language = detect_language(chat_text)   # Auto-detect using Unicode analysis
```
If the user didn't specify a language, auto-detect it by scanning the characters.

**Step 2: Build the prompt**
```python
messages = self._build_prompt(chat_text, language, summary_length)
```
Create the instructions for the AI (explained below).

**Step 3: Run inference with privacy**
```python
if enforce_privacy:
    with self.privacy_manager.private_session():     # Block internet!
        raw_summary = self.model_loader.generate_chat(messages)  # Ask the AI
```
Block the internet, then ask the AI to generate the summary.

**Step 4: Validate the output (for Indian languages)**
```python
if language != "en":
    validation = self._validate_summary(chat_text, raw_summary)
    confidence_score = (name_score + date_score + hallucination_score) / 3.0
    
    if confidence_score < 0.5:
        final_summary = "Unable to generate a reliable summary..."
```
For Indian languages, check if the summary is any good. If the confidence score is below 50%, show a fallback message instead of a bad summary.

### The Prompt Builder — `_build_prompt()`:

```python
def _build_prompt(self, chat_text, language, summary_length):
    # English / Hinglish Pipeline
    if language == "en":
        messages = [{
            "role": "user",
            "content": f"{SYSTEM_PROMPT}\n\n{summarize_instruction}\n\n--- Chat Start ---\n{chat_text}\n--- Chat End ---",
        }]
        return messages
    
    # Indic Languages Pipeline
    if language in NATIVE_INDIC_PROMPTS:
        prompt = NATIVE_INDIC_PROMPTS[language].format(chat_text=chat_text)
    else:
        prompt = MULTILINGUAL_INDIC_PROMPT.format(chat_text=chat_text)
    
    messages = [{"role": "user", "content": prompt}]
    return messages
```

**In simple words:** This function creates the "instructions document" that we send to the AI. It works in two paths:

**Path 1 (English/Hinglish):** Uses the English system prompt + English summarization instructions + the chat text. All wrapped between `--- Chat Start ---` and `--- Chat End ---` markers.

**Path 2 (Hindi/Bengali/Tamil/Telugu):** Uses the native-language prompt template. For example, for Hindi, it picks the Hindi prompt that starts with "आप एक बहुभाषी चैट सारांशकर्ता हैं" and inserts the chat text into it using `.format(chat_text=chat_text)`.

### The Validator — `_validate_summary()`:

```python
def _validate_summary(self, chat_text, summary):
    names = set(re.findall(r'^([\w\u0900-\u0D7F]+):', chat_text, re.MULTILINE))
```

**In simple words:** This regex (pattern matching) extracts names from the chat. In a chat like `"राज: कल मीटिंग है"`, the name "राज" appears before the colon (`:`). The pattern `[\w\u0900-\u0D7F]+` means "one or more characters that are either English letters/numbers (`\w`) or Indian Unicode characters (`\u0900-\u0D7F`)".

```python
    dates_in_chat = set(re.findall(r'\b(\d+|AM|PM|tomorrow|today)\b', chat_text))
    dates_in_summary = set(re.findall(r'\b(\d+|AM|PM|tomorrow|today)\b', summary))
    missing_dates = dates_in_chat - dates_in_summary
```

**In simple words:** This checks if dates/times mentioned in the original chat (like "10", "AM", "tomorrow") also appear in the summary. If the chat says "meeting at 10 AM" but the summary doesn't mention "10" or "AM", something is wrong.

`dates_in_chat - dates_in_summary` uses set subtraction — it finds items that are in the chat but NOT in the summary.

---

## File 6: `demo/app.py` — The Web Interface

**What it does:** This creates the beautiful web page where users can paste chats and see summaries. It uses the Gradio library.

### How Gradio Works:

Gradio is like a drag-and-drop website builder for AI apps. You define inputs (text boxes, dropdowns) and outputs (text boxes), connect them to Python functions, and Gradio automatically creates a web page.

```python
with gr.Blocks() as demo:
    # This creates a web page
    
    chat_input = gr.Textbox(label="Paste your chat here", lines=12)
    # This creates a big text box for input
    
    summarize_btn = gr.Button("✨ Summarize Chat")
    # This creates a button
    
    summary_output = gr.Textbox(label="Generated Summary", lines=6)
    # This creates a text box for the output
    
    summarize_btn.click(
        fn=summarize_chat,                    # When button is clicked, run this function
        inputs=[chat_input, language, length], # Pass these as inputs
        outputs=[summary_output, stats, privacy], # Show results in these boxes
    )
```

**In simple words:** 
1. `gr.Textbox` = a text box on the web page
2. `gr.Button` = a clickable button
3. `gr.Dropdown` = a dropdown menu
4. `.click()` = "When this button is clicked, run this Python function"

The `initialize_model()` function loads the AI model when you click "Load Model". The `summarize_chat()` function runs the full pipeline when you click "Summarize Chat".

```python
demo.launch(
    server_name="0.0.0.0",    # Listen on all network interfaces
    server_port=7860,          # Use port 7860
    theme=gr.themes.Soft(...)  # Use a pretty purple theme
)
```

**In simple words:** This starts the web server. After running `python demo/app.py`, you open `http://127.0.0.1:7860` in your browser and see the full app.

---

## File 7: `src/quantizer.py` — The Model Downloader

**What it does:** This file handles downloading pre-quantized models from HuggingFace. You run it from the command line.

```python
def download_prebuilt_gguf(model_variant="primary"):
    config = MODEL_CONFIG[model_variant]        # Get the model settings
    
    from huggingface_hub import hf_hub_download
    output_path = hf_hub_download(
        repo_id=config["hf_repo"],              # Download from this HuggingFace repo
        filename=config["hf_filename"],          # Download this specific file
        local_dir=str(MODELS_DIR),              # Save it here
    )
```

**How to use it:**
```
python -m src.quantizer download --variant gemma_2b
```
This downloads the Gemma-2 model. You only need to do this once.

---

## How All Files Connect Together

Here's the flow when a user clicks "Summarize":

```
User clicks "Summarize" button
        |
        v
demo/app.py: summarize_chat() is called
        |
        v
src/summarizer.py: summarize() is called
        |
        |---> src/language_detector.py: detect_language()
        |         "What language is this chat?"
        |         Returns: "hi" (Hindi)
        |
        |---> src/summarizer.py: _build_prompt()
        |         "Build the instructions for the AI"
        |         Picks Hindi prompt from config/model_config.py
        |
        |---> src/privacy_manager.py: private_session()
        |         "Block the internet!"
        |
        |---> src/model_loader.py: generate_chat()
        |         "Send the prompt to Gemma-2 via llama.cpp"
        |         "Get back the summary"
        |
        |---> src/privacy_manager.py: unblock network
        |         "Restore the internet"
        |
        |---> src/summarizer.py: _validate_summary()
        |         "Is this summary any good?"
        |
        v
Summary is displayed to the user!
```

---

## Quick Reference: What Each File Does

| File | One-Line Purpose |
|------|-----------------|
| `config/model_config.py` | Stores all settings (model names, languages, prompts) |
| `src/language_detector.py` | Detects chat language by checking Unicode characters |
| `src/privacy_manager.py` | Blocks internet during AI inference for privacy |
| `src/model_loader.py` | Downloads and loads the AI model into RAM |
| `src/summarizer.py` | The main pipeline — connects everything together |
| `src/quantizer.py` | Command-line tool to download models |
| `demo/app.py` | The web interface (Gradio) |
| `demo/cli_demo.py` | Command-line interface (alternative to web) |

---

*Now you can explain every line of your project to any interviewer!*
