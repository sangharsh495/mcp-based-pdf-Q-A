import asyncio
import uuid
from pathlib import Path
from typing import Dict

import aiofiles
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import uvicorn

from app.models import (
    AskRequest, AskResponse,
    SummarizeRequest, SummarizeResponse,
    QuestionsRequest, QuestionsResponse,
)
from app.mcp_client import extract_pdf_text
from app.groq_client import ask_question, summarize_document, generate_questions

app = FastAPI(title="PDF Q&A with MCP + Groq")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory stores
DOC_TEXT: Dict[str, str] = {}
DOC_META: Dict[str, dict] = {}
LAST_OUTPUT: Dict[str, dict] = {}

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"
OUTPUT_DIR = BASE_DIR / "outputs"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


@app.get("/health")
async def health():
    return {"status": "ok", "model": "llama-3.3-70b-versatile"}


@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted.")

    doc_id = str(uuid.uuid4())
    save_path = UPLOAD_DIR / f"{doc_id}.pdf"

    try:
        async with aiofiles.open(save_path, "wb") as f:
            while True:
                chunk = await file.read(1024 * 1024)
                if not chunk:
                    break
                await f.write(chunk)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"File save failed: {e}")

    try:
        text = await extract_pdf_text(str(save_path.resolve()))
        if not text or not text.strip():
            raise HTTPException(status_code=400, detail="No readable text found in this PDF.")
        DOC_TEXT[doc_id] = text
        DOC_META[doc_id] = {"filename": file.filename, "text_length": len(text)}
        LAST_OUTPUT[doc_id] = {"answer": "", "summary": "", "questions": ""}
        return {
            "doc_id": doc_id,
            "filename": file.filename,
            "text_length": len(text),
            "tools_used": ["read_pdf_text"],
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF processing failed: {e}")


@app.post("/ask", response_model=AskResponse)
async def ask(request: AskRequest):
    if request.doc_id not in DOC_TEXT:
        raise HTTPException(status_code=404, detail="doc_id not found. Upload a PDF first.")

    context = DOC_TEXT[request.doc_id]
    try:
        answer = await asyncio.to_thread(ask_question, context, request.question)
    except Exception as e:
        msg = str(e)
        if "rate limit" in msg.lower() or "tokens per" in msg.lower():
            # propagate rate limit as 429 so client can handle specifically
            raise HTTPException(status_code=429, detail=f"Groq rate limit: {msg}")
        raise HTTPException(status_code=500, detail=f"Groq error: {e}")

    LAST_OUTPUT.setdefault(request.doc_id, {})
    LAST_OUTPUT[request.doc_id]["answer"] = answer
    return AskResponse(doc_id=request.doc_id, answer=answer, tools_used=["read_pdf_text"])


@app.post("/summarize", response_model=SummarizeResponse)
async def summarize(request: SummarizeRequest):
    if request.doc_id not in DOC_TEXT:
        raise HTTPException(status_code=404, detail="doc_id not found. Upload a PDF first.")

    context = DOC_TEXT[request.doc_id]
    try:
        summary = await asyncio.to_thread(summarize_document, context, request.style)
    except Exception as e:
        msg = str(e)
        if "rate limit" in msg.lower() or "tokens per" in msg.lower():
            raise HTTPException(status_code=429, detail=f"Groq rate limit: {msg}")
        raise HTTPException(status_code=500, detail=f"Groq error: {e}")

    LAST_OUTPUT.setdefault(request.doc_id, {})
    LAST_OUTPUT[request.doc_id]["summary"] = summary
    return SummarizeResponse(doc_id=request.doc_id, summary=summary, tools_used=["read_pdf_text"])


@app.post("/questions", response_model=QuestionsResponse)
async def questions(request: QuestionsRequest):
    if request.doc_id not in DOC_TEXT:
        raise HTTPException(status_code=404, detail="doc_id not found. Upload a PDF first.")

    context = DOC_TEXT[request.doc_id]
    try:
        qs = await asyncio.to_thread(generate_questions, context, request.level, request.count)
    except Exception as e:
        msg = str(e)
        if "rate limit" in msg.lower() or "tokens per" in msg.lower():
            raise HTTPException(status_code=429, detail=f"Groq rate limit: {msg}")
        raise HTTPException(status_code=500, detail=f"Groq error: {e}")

    LAST_OUTPUT.setdefault(request.doc_id, {})
    LAST_OUTPUT[request.doc_id]["questions"] = qs
    return QuestionsResponse(doc_id=request.doc_id, questions=qs, tools_used=["read_pdf_text"])


@app.get("/download/{doc_id}")
async def download(doc_id: str):
    if doc_id not in LAST_OUTPUT:
        raise HTTPException(status_code=404, detail="doc_id not found.")

    data = LAST_OUTPUT[doc_id]
    out_path = OUTPUT_DIR / f"{doc_id}.txt"

    content = []
    if data.get("summary"):
        content.append("=== SUMMARY ===\n" + data["summary"])
    if data.get("answer"):
        content.append("\n\n=== ANSWER ===\n" + data["answer"])
    if data.get("questions"):
        content.append("\n\n=== QUESTIONS ===\n" + data["questions"])

    out_path.write_text("\n".join(content) if content else "No output generated yet.", encoding="utf-8")

    return FileResponse(
        path=str(out_path),
        filename=f"{doc_id}.txt",
        media_type="text/plain",
    )


@app.get("/download-pdf/{doc_id}")
async def download_pdf(doc_id: str):
    if doc_id not in LAST_OUTPUT:
        raise HTTPException(status_code=404, detail="doc_id not found.")

    from fpdf import FPDF

    data = LAST_OUTPUT[doc_id]
    meta = DOC_META.get(doc_id, {})
    source_name = meta.get("filename", "Unknown")

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()

    # Title
    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 12, "PDF Q&A Report", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.ln(4)

    # Source file info
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(120, 120, 120)
    pdf.cell(0, 6, f"Source: {source_name}", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.ln(8)
    pdf.set_text_color(0, 0, 0)

    def add_section(title: str, body: str):
        if not body:
            return
        # Section heading
        pdf.set_font("Helvetica", "B", 14)
        pdf.set_fill_color(59, 130, 246)
        pdf.set_text_color(255, 255, 255)
        pdf.cell(0, 10, f"  {title}", new_x="LMARGIN", new_y="NEXT", fill=True)
        pdf.ln(4)
        # Section body
        pdf.set_font("Helvetica", "", 11)
        pdf.set_text_color(30, 30, 30)
        # Replace characters that latin-1 can't encode
        safe_body = body.encode("latin-1", errors="replace").decode("latin-1")
        pdf.multi_cell(0, 6, safe_body)
        pdf.ln(6)

    add_section("Summary", data.get("summary", ""))
    add_section("Answer", data.get("answer", ""))
    add_section("Generated Questions", data.get("questions", ""))

    if not any(data.get(k) for k in ("summary", "answer", "questions")):
        pdf.set_font("Helvetica", "I", 12)
        pdf.cell(0, 10, "No output generated yet.", new_x="LMARGIN", new_y="NEXT", align="C")

    out_path = OUTPUT_DIR / f"{doc_id}.pdf"
    pdf.output(str(out_path))

    return FileResponse(
        path=str(out_path),
        filename=f"report-{doc_id[:8]}.pdf",
        media_type="application/pdf",
    )


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
