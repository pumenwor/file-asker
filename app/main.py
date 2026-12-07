from fastapi import FastAPI, File, HTTPException, UploadFile
from pydantic import BaseModel, Field
from pathlib import Path
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from uuid import uuid4
from app.documents import DocumentError, extract_document

app = FastAPI()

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

    first_readable_page = next(
        page for page in extracted["pages"] if page["text"].strip()
    )

    return {
        "document_id": str(uuid4()),
        "filename": filename,
        "file_type": extracted["file_type"],
        "page_count": len(extracted["pages"]),
        "preview": first_readable_page["text"].strip()[:300],
        "message": (
            "Text extracted successfully. "
            "The document has not been saved or indexed yet."
        ),
    }