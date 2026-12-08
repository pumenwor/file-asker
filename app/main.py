from fastapi import FastAPI, File, HTTPException, UploadFile
from pydantic import BaseModel, Field
from pathlib import Path
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from uuid import uuid4
from app.documents import DocumentError, extract_document
from app.chunking import build_document_chunks
from app.database import create_tables, delete_document, list_documents, save_document, get_all_chunks
from app.retrieval import keyword_search

app = FastAPI()
create_tables()

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

app.mount(
    "/static",
    StaticFiles(directory=FRONTEND_DIR),
    name="static",
)

@app.get("/")
def home():
    return FileResponse(FRONTEND_DIR / "index.html")

class EchoRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)

class SearchRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/echo")
def echo_message(payload: EchoRequest):
    return {"message": payload.message}

MAX_FILE_BYTES = 5 * 1024 * 1024


@app.post("/documents")
async def upload_document(file: UploadFile = File(...)):
    """
    Validate and extract a document.

    Day 8 only: the document is not saved or indexed yet.
    """
    filename = file.filename or "unnamed"

    try:
        # Read only one byte beyond the limit so we can detect an oversized file.
        data = await file.read(MAX_FILE_BYTES + 1)
    finally:
        await file.close()

    if len(data) > MAX_FILE_BYTES:
        raise HTTPException(
            status_code=413,
            detail="The file is too large. The maximum size is 5 MB.",
        )

    if not data:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty.",
        )

    try:
        extracted = extract_document(filename, data)
    except DocumentError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    # Create one ID for this document.
    document_id = str(uuid4())

    # Split the extracted pages into chunks with source information.
    chunks = build_document_chunks(
        document_id=document_id,
        document_name=filename,
        pages=extracted["pages"],
    )

    save_document(
    document_id=document_id,
    filename=filename,
    chunks=chunks,
)
    
    return {
    "document_id": document_id,
    "filename": filename,
    "chunk_count": len(chunks),
    "message": "Document and chunks saved successfully.",
}

@app.get("/documents")
def get_documents():
    return {
        "documents": list_documents()
    }

@app.delete("/documents/{document_id}")
def remove_document(document_id: str):
    deleted = delete_document(document_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Document not found.",
        )

    return {
        "message": "Document and its chunks deleted successfully."
    }


@app.post("/search")
def search_documents(payload: SearchRequest):
    question = payload.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Please enter a question.",
        )

    chunks = get_all_chunks()
    results = keyword_search(question, chunks)

    return {
        "question": question,
        "result_count": len(results),
        "results": results,
    }