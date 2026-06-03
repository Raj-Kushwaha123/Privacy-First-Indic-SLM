import sys
import io
import time
from pathlib import Path

# Force UTF-8 encoding for Windows terminal printing
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.summarizer import ChatSummarizer

test_cases = {
    "English": {
        "language": "en",
        "chat": "Alice: Meeting tomorrow at 10 AM to discuss the project.\nBob: Sounds good. I will submit the report by then."
    },
    "Hinglish": {
        "language": "en", # Hinglish routed to English pipeline
        "chat": "Rahul: Kal meeting hai 10 AM ko planning ke liye.\nAnjali: Theek hai, main task assignment kal tak bhej dungi."
    },
    "Hindi": {
        "language": "hi",
        "chat": "राज: कल सुबह 10 बजे मीटिंग है।\nप्रिया: ठीक है, रिपोर्ट लगभग पूरी हो गई है।"
    },
    "Bengali": {
        "language": "bn",
        "chat": "রাজ: আগামীকাল সকাল ১০টায় মিটিং আছে।\nপ্রিয়া: ঠিক আছে, আমি রিপোর্ট নিয়ে আসব।"
    },
    "Tamil": {
        "language": "ta",
        "chat": "ராஜ்: நாளைக்கு மீட்டிங் இருக்கு.\nபிரியா: சரி, மீட்டிங் முடிஞ்சதும் ரிப்போர்ட் சப்மிட் பண்றேன்."
    },
    "Telugu": {
        "language": "te",
        "chat": "రాజ్: రేపు మీటింగ్ ఉంది.\nప్రియా: సరే, రిపోర్ట్ దాదాపు పూర్తయింది."
    }
}

def generate_report(results):
    report = "# Multilingual Benchmark Report\n\n"
    
    report += "## A. English & Hinglish (Stable Pipeline)\n\n"
    for name in ["English", "Hinglish"]:
        if name in results:
            result = results[name]
            v = result.get("validation", {})
            name_score = v.get("name_preservation_score", 1.0)
            date_score = v.get("date_preservation_score", 1.0)
            hallucination_score = v.get("hallucination_score", 1.0)
            overall = (name_score + date_score + hallucination_score) / 3.0
            
            report += f"### {name}\n"
            report += f"- **Language**: {result['language']}\n"
            report += f"- **Overall Quality Score**: {overall:.2f}\n"
            report += f"- **Summary Output**:\n> {result['summary']}\n\n"

    report += "## B. Indic Languages (New Validation Pipeline)\n\n"
    for name in ["Hindi", "Bengali", "Tamil", "Telugu"]:
        if name in results:
            result = results[name]
            v = result.get("validation", {})
            name_score = v.get("name_preservation_score", 1.0)
            date_score = v.get("date_preservation_score", 1.0)
            hallucination_score = v.get("hallucination_score", 1.0)
            overall = result.get("confidence_score", (name_score + date_score + hallucination_score) / 3.0)
            
            report += f"### {name}\n"
            report += f"- **Language**: {result['language']}\n"
            report += f"- **Name Preservation Score**: {name_score}\n"
            report += f"- **Date/Time Preservation Score**: {date_score}\n"
            report += f"- **Hallucination Score**: {hallucination_score}\n"
            report += f"- **Confidence Score**: {overall:.2f}\n"
            report += f"- **Summary Output**:\n> {result['summary']}\n\n"
    
    report_path = Path("C:/Users/HARSH/.gemini/antigravity/brain/0c599e78-23b9-405f-b047-de50c511b01c/benchmark_report.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report)
    print(f"Benchmark report generated at {report_path}")

def main():
    print("Loading model...")
    summarizer = ChatSummarizer(auto_load=True)
    
    results = {}
    for name, data in test_cases.items():
        print(f"Running benchmark for {name}...")
        result = summarizer.summarize(
            data["chat"], 
            language=data["language"], 
            summary_length="short", 
            enforce_privacy=False,
            benchmark_mode=True
        )
        results[name] = result
        
    generate_report(results)

if __name__ == "__main__":
    main()
