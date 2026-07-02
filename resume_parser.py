import os
from PyPDF2 import PdfReader


def extract_resume_text(filepath):
    ext = filepath.rsplit(".", 1)[-1].lower()

    if ext == "pdf":
        reader = PdfReader(filepath)
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
        return text.strip()

    if ext == "txt":
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            return f.read().strip()
    return ""
