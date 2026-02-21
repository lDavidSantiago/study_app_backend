from pydantic import BaseModel
from typing import Optional

class QuizRequest(BaseModel):
    message: str
    notes_text: Optional[str] = None