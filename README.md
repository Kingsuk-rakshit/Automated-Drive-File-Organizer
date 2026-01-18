# AI-Powered Google Drive Organizer

An AI-based automated Google Drive organizer that understands the content and context of files and organizes them into meaningful folders without manual intervention.

The system supports documents, spreadsheets, and videos, using specialized AI services for content extraction and a large language model for reasoning and classification.

---

## Objective

To design an AI-powered system that:

- Understands the semantic context of files in Google Drive  
- Automatically creates category-wise folders  
- Automatically moves files into the correct folders  
- Handles uncertain cases gracefully  
- Demonstrates real-world AI system design  

---

## Problem Statement

Google Drive often contains a large number of unorganized files such as:

- PDFs  
- Documents  
- Spreadsheets  
- Videos  
- Images  

Manual organization is time-consuming and inconsistent.

This project solves the problem by using AI and NLP to analyze file content and context, and then automatically organizing files into structured folders.

---

## Key Features

- Reads file metadata (name, type)  
- Extracts text content from documents  
- Extracts tabular summaries from CSV and Excel files  
- Transcribes MP4 video files using AssemblyAI  
- Uses Groq LLM for semantic classification  
- Generates confidence scores for each decision  
- Automatically creates folders in Google Drive  
- Automatically moves files into folders  
- Routes low-confidence files to `Needs_Review`  
- Simple and clean Streamlit UI  
- Fully automated inside a scoped Drive folder  

---

## Supported File Types

| File Type | Extraction Method | AI Classification |
|---------|------------------|------------------|
| PDF | PyPDF2 | Groq LLM |
| DOCX | python-docx | Groq LLM |
| TXT | Plain text | Groq LLM |
| CSV | Pandas (sample rows) | Groq LLM |
| XLS / XLSX | Pandas (sample rows) | Groq LLM |
| MP4 | AssemblyAI transcription | Groq LLM |
| Images | Metadata only | Needs_Review |

---

## AI Approach Used

### Content Extraction

- Documents → Text extraction  
- Spreadsheets → Column headers and sample rows  
- Videos (MP4) → Speech-to-text using AssemblyAI  

### Semantic Classification

- Model: LLaMA-3.3-70B (via Groq API)  
- Input:
  - File name  
  - File type  
  - Extracted content  

Output:

```json
{
  "category": "Academics",
  "confidence": 0.91
}
````

### Confidence-Based Automation

* Confidence ≥ threshold → Auto-organize
* Confidence < threshold → Needs_Review

This ensures safe and explainable automation.

---

## Folder Organization

The system organizes files into the following folders:

* HR
* Finance
* Academics
* Projects
* Marketing
* Personal
* Needs_Review

---

## Google Drive Scope

The system operates only inside a dedicated folder:

```
AI_Drive_Organizer_Test
```

* Automatically created if it does not exist
* Prevents interference with other Drive files
* Safe and demo-friendly

---

## System Architecture

![System Architecture](diagrams/architecture.png)

---

## User Interface (Streamlit)

The Streamlit UI allows users to:

* Run the AI organizer with a single click
* View processing status
* See classification results per file
* Inspect confidence scores
* Understand system decisions clearly

---

## Sample Workflow

### Input Files

* A survey of FinLLMs.pdf
* AI in Finance.docx
* research_data.csv
* lecture_recording.mp4
* nature_image.jpg

### AI Output

* Academic files → Academics
* Financial spreadsheets → Finance
* Video lecture → Academics
* Image → Needs_Review

### Result

Files are automatically moved into appropriate folders.

---

## Tech Stack

* Python
* Streamlit
* Groq API
* AssemblyAI
* Google Drive API
* PyPDF2
* python-docx
* Pandas

---

## Project Structure

```
ai-drive-organizer/
│
├── app.py                  # Streamlit UI
├── core.py                 # AI + Drive logic
├── requirements.txt
├── README.md
├── .gitignore
├── .env                    # API keys (ignored)
├── credentials.json        # Google OAuth (ignored)
│
└── diagrams/
    └── architecture.png
```

---

## How to Run

### Clone Repository

```bash
git clone <repo-url>
cd ai-drive-organizer
```

### Create Virtual Environment

```bash
python -m venv venv
venv\Scripts\activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Environment Variables

Create a `.env` file:

```env
GROQ_API_KEY=your_groq_key
ASSEMBLYAI_API_KEY=your_assemblyai_key
```

### Google OAuth

* Place `credentials.json` in project root
* OAuth flow runs on first execution

### Run Application

```bash
streamlit run app.py
```

---

## Security Considerations

* API keys stored in `.env`
* OAuth credentials excluded via `.gitignore`
* No secrets committed to GitHub

---

## Limitations

* Image content is not semantically analyzed
* Very large files are truncated for efficiency
* Batch execution requires manual trigger
* Dependent on LLM output quality

---

## Future Improvements

* Real-time auto-organization on file upload
* Image classification using vision models
* Custom user-defined categories
* Background scheduling and webhooks
* Multi-language document support

---

## Conclusion

This project demonstrates how AI orchestration, large language models, and automation can be combined to build a practical, real-world system for intelligent file organization in Google Drive.

---


