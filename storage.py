import os
from uuid import UUID, uuid4
from pymongo import MongoClient, ReturnDocument
from models import Category, Note, NoteInput

client = MongoClient(
    os.environ.get("MONGO_URI", "mongodb://127.0.0.1:27017"),
    serverSelectionTimeoutMS=5000,
)
notes = client["tsv_lab"]["notes"]

def open_storage():
    client.admin.command("ping")
    # По этому UUID клиент находит заметку для изменения и удаления.
    notes.create_index("id", unique=True)

def close_storage():
    client.close()

def list_notes(category: Category | None) -> list[Note]:
    query = {"category": category} if category is not None else {}
    return [Note.model_validate(doc) for doc in notes.find(query, {"_id": 0}).sort("_id")]

def create_note(data: NoteInput) -> Note:
    note = Note(id=uuid4(), **data.model_dump())
    notes.insert_one(note.model_dump(mode="json"))
    return note

def replace_note(note_id: UUID, data: NoteInput) -> Note | None:
    # Возвращаем обновлённую заметку без внутреннего ключа MongoDB.
    doc = notes.find_one_and_update(
        {"id": str(note_id)},
        {"$set": data.model_dump()},
        projection={"_id": 0},
        return_document=ReturnDocument.AFTER,
    )
    return Note.model_validate(doc) if doc is not None else None

def delete_note(note_id: UUID) -> bool:
    return notes.delete_one({"id": str(note_id)}).deleted_count == 1
