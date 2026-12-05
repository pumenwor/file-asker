from fastapi import FastAPI
from pydantic import BaseModel, Field

from pathlib import Path

from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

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