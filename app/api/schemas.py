from pydantic import BaseModel, Field
from typing import Literal, Optional


class EnhanceOptions(BaseModel):
    max_words: Optional[int] = None
    tone_override: Optional[str] = None


class EnhanceRequest(BaseModel):
    role: str = Field(..., min_length=2)
    experience_level: Literal["fresher", "experienced"]
    text: str = Field(..., min_length=10)
    options: Optional[EnhanceOptions] = None


class MetaInfo(BaseModel):
    model: str
    processing: str


class EnhanceResponse(BaseModel):
    section: str
    enhanced_text: str
    word_count: int
    mode_used: str
    meta: MetaInfo

class APIResponse(BaseModel):
    success: bool
    data: EnhanceResponse