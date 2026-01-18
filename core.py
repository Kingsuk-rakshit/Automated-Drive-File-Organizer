import os
import json
import pickle
import tempfile
from typing import List, Dict

from dotenv import load_dotenv
from groq import Groq

from PyPDF2 import PdfReader
from docx import Document
import pandas as pd
import assemblyai as aai


from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

import io


# ENV & CONFIG

load_dotenv()

ASSEMBLYAI_API_KEY = os.getenv("ASSEMBLYAI_API_KEY")
if not ASSEMBLYAI_API_KEY:
    raise ValueError("ASSEMBLYAI_API_KEY not found in .env")

aai.settings.api_key = ASSEMBLYAI_API_KEY


GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY not found in .env")

client = Groq(api_key=GROQ_API_KEY)

MODEL_NAME = "llama-3.3-70b-versatile"

SCOPES = ["https://www.googleapis.com/auth/drive"]

DRIVE_ROOT_FOLDER = "AI_Drive_Organizer_Test"

CONFIDENCE_THRESHOLD = 0.6

CATEGORIES = [
    "HR",
    "Finance",
    "Academics",
    "Projects",
    "Marketing",
    "Personal",
    "Needs_Review"
]

SUPPORTED_TEXT_MIME_TYPES = {
    "application/pdf": ".pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": ".docx",
    "text/plain": ".txt",
    "text/csv": ".csv",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": ".xlsx",
    "video/mp4": ".mp4"
}



# PROMPT

CLASSIFICATION_PROMPT = """
You are an AI system that classifies documents into one of the following categories:

{categories}

Analyze the file name, file type, and extracted content.

Return ONLY valid JSON:
{{
  "category": "<one category>",
  "confidence": <number between 0 and 1>
}}

File Name: {file_name}
File Type: {file_type}

Content:
{text}
"""


# TEXT EXTRACTION

def extract_text(file_path: str, max_chars: int = 1500) -> str:
    ext = os.path.splitext(file_path)[1].lower()
    text = ""

    try:
        if ext == ".txt":
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()

        elif ext == ".pdf":
            reader = PdfReader(file_path)
            text = " ".join(page.extract_text() or "" for page in reader.pages)

        elif ext == ".docx":
            doc = Document(file_path)
            text = " ".join(p.text for p in doc.paragraphs)
            
        elif ext == ".csv":
            df = pd.read_csv(file_path)
            text = df.head(20).to_string()

        elif ext == ".xlsx":
            df = pd.read_excel(file_path)
            text = df.head(20).to_string()

    except Exception as e:
        print(f"Text extraction error: {e}")

    return text[:max_chars]


#   ASSEMBLYAI TRANSCRIPTION FOR VIDEO FILES
def transcribe_video(file_path: str) -> str:
    try:
        transcriber = aai.Transcriber()
        transcript = transcriber.transcribe(file_path)

        if transcript.status == aai.TranscriptStatus.error:
            print("AssemblyAI error:", transcript.error)
            return ""

        return transcript.text[:2000]

    except Exception as e:
        print("Video transcription failed:", e)
        return ""



# LLM CLASSIFICATION

def classify_document(file_name: str, file_type: str, text: str) -> Dict:
    prompt = CLASSIFICATION_PROMPT.format(
        categories=", ".join(CATEGORIES[:-1]),
        file_name=file_name,
        file_type=file_type,
        text=text if text else "No readable text extracted."
    )

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        response_format={"type": "json_object"}
    )
    raw_output = response.choices[0].message.content.strip()
    print("LLM RAW OUTPUT:", raw_output)

    
    try:
        return json.loads(response.choices[0].message.content.strip())
    except Exception:
        return {"category": "Needs_Review", "confidence": 0.0}


# GOOGLE DRIVE AUTH

def get_drive_service():
    creds = None

    if os.path.exists("token.pickle"):
        with open("token.pickle", "rb") as token:
            creds = pickle.load(token)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                "credentials.json", SCOPES
            )
            creds = flow.run_local_server(port=0)

        with open("token.pickle", "wb") as token:
            pickle.dump(creds, token)

    return build("drive", "v3", credentials=creds)


# DRIVE HELPERS

def get_or_create_folder(service, name, parent_id=None):
    query = f"name='{name}' and mimeType='application/vnd.google-apps.folder' and trashed=false"
    if parent_id:
        query += f" and '{parent_id}' in parents"

    files = service.files().list(q=query, fields="files(id)").execute().get("files", [])
    if files:
        return files[0]["id"]

    metadata = {"name": name, "mimeType": "application/vnd.google-apps.folder"}
    if parent_id:
        metadata["parents"] = [parent_id]

    return service.files().create(body=metadata, fields="id").execute()["id"]

def list_files(service, parent_id):
    return service.files().list(
        q=f"'{parent_id}' in parents and trashed=false",
        fields="files(id, name, mimeType)"
    ).execute().get("files", [])

def move_file(service, file_id, target_folder_id):
    parents = service.files().get(fileId=file_id, fields="parents").execute().get("parents", [])
    service.files().update(
        fileId=file_id,
        addParents=target_folder_id,
        removeParents=",".join(parents),
        fields="id"
    ).execute()


# DOWNLOAD & CLASSIFY

def download_drive_file(service, file_id, suffix):
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        request = service.files().get_media(fileId=file_id)
        downloader = MediaIoBaseDownload(tmp, request)
        done = False
        while not done:
            _, done = downloader.next_chunk()
        return tmp.name



# MAIN ORGANIZER

def organize_google_drive() -> List[Dict]:
    service = get_drive_service()
    root_id = get_or_create_folder(service, DRIVE_ROOT_FOLDER)

    category_folders = {
        c: get_or_create_folder(service, c, root_id) for c in CATEGORIES
    }

    results = []

    for file in list_files(service, root_id):

        # Skip folders
        if file["mimeType"] == "application/vnd.google-apps.folder":
            continue

        file_id = file["id"]
        file_name = file["name"]
        mime_type = file["mimeType"]

        text = ""

        if mime_type in SUPPORTED_TEXT_MIME_TYPES:
            temp_path = download_drive_file(service, file_id, SUPPORTED_TEXT_MIME_TYPES[mime_type])

            if mime_type == "video/mp4":
                text = transcribe_video(temp_path)
            else:
                text = extract_text(temp_path)

            try:
                os.remove(temp_path)
            except PermissionError:
                pass

            

        classification = classify_document(file_name, mime_type, text)
        category = classification.get("category", "Needs_Review")
        confidence = classification.get("confidence", 0.0)

        if confidence < CONFIDENCE_THRESHOLD:
            category = "Needs_Review"

        move_file(service, file_id, category_folders[category])

        results.append({
            "file_name": file_name,
            "predicted_category": category,
            "confidence": round(confidence, 2),
            "status": "Moved"
        })
        print(f"Extracted text length for {file_name}: {len(text)}")

    return results


# LOCAL TEST

if __name__ == "__main__":
    for r in organize_google_drive():
        print(r)
