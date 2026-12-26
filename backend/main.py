import io, os
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from matcher import analyse

MAX_BYTES = 2 * 1024 * 1024
app = FastAPI(title="Resume Screener API")
app.add_middleware(CORSMiddleware,
    allow_origins=["http://localhost:5173", "https://resumescreener-phi.vercel.app"],
    allow_methods=["*"], allow_headers=["*"])

def read_text(name: str, data: bytes) -> str:
    if name.endswith(".pdf"):
        from pypdf import PdfReader
        return "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(data)).pages)
    if name.endswith(".docx"):
        from docx import Document
        return "\n".join(p.text for p in Document(io.BytesIO(data)).paragraphs)
    raise HTTPException(415, "Upload a PDF or DOCX file.")

@app.get("/health")
def health():
    return {"ok": True}

@app.post("/analyse")
def run(resume: UploadFile = File(...), job: str = Form(..., min_length=50, max_length=20000)):
    data = resume.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "The file must be under 2 MB.")
    try:
        text = read_text((resume.filename or "").lower(), data)
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(422, "That file couldn't be read. Try exporting it again.")
    if len(text.strip()) < 50:
        raise HTTPException(422, "No text found. Scanned image CVs aren't supported.")
    return analyse(text, job)
