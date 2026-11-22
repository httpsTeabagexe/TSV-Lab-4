from contextlib import asynccontextmanager
from pathlib import Path
from uuid import UUID
from fastapi import FastAPI, HTTPException, Response
from fastapi.responses import HTMLResponse
import storage
from models import Category, Note, NoteInput

@asynccontextmanager
async def lifespan(app):
    storage.open_storage()
    try:
        yield
    finally:
        storage.close_storage()

app = FastAPI(title="ТСВ ЛР4 — блокнот", lifespan=lifespan)

@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def index():
    return Path(__file__).with_name("index.html").read_text(encoding="utf-8")

@app.get("/notes")
def list_notes(category: Category | None = None) -> list[Note]:
    return storage.list_notes(category)

@app.post("/notes", status_code=201)
def create_note(data: NoteInput) -> Note:
    return storage.create_note(data)

@app.put("/notes/{note_id}")
def replace_note(note_id: UUID, data: NoteInput) -> Note:
    note = storage.replace_note(note_id, data)
    if note is None:
        raise HTTPException(status_code=404, detail="Заметка не найдена")
    return note

@app.delete("/notes/{note_id}", status_code=204)
def delete_note(note_id: UUID) -> Response:
    if not storage.delete_note(note_id):
        raise HTTPException(status_code=404, detail="Заметка не найдена")
    return Response(status_code=204)
