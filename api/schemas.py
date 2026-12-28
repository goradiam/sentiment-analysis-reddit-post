from pydantic import BaseModel, Field, field_validator
from src.data.prompt_guard import validate_prompt

class PredictionRequest(BaseModel):
    text: str = Field(min_length=1, max_length=5000)

    @field_validator("text")
    @classmethod
    def screen_text(cls, value: str) -> str:
        return validate_prompt(value)

class PredictionResponse(BaseModel):
    text: str
    sentiment: str
    confidence: float
    known_word_share: float
    warning: str | None = None
