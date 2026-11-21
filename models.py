from typing import Annotated, Literal
from uuid import UUID
from pydantic import BaseModel, ConfigDict, StringConstraints

Category = Literal["Учёба", "Работа", "Личное"]

class NoteInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]
    text: Annotated[str, StringConstraints(max_length=500)] = ""
    category: Category = "Личное"

class Note(NoteInput):
    id: UUID
