from pydantic import BaseModel, Field
from typing import List


class AskRequest(BaseModel):
    doc_id: str
    question: str


class AskResponse(BaseModel):
    doc_id: str
    answer: str
    tools_used: List[str]


class SummarizeRequest(BaseModel):
    doc_id: str
    # style: 5 points, 10 points, or paragraph summary
    style: str = "5"


class SummarizeResponse(BaseModel):
    doc_id: str
    summary: str
    tools_used: List[str]


from enum import Enum


class BloomLevel(str, Enum):
    remembering = "Remembering"
    understanding = "Understanding"
    applying = "Applying"
    analyzing = "Analyzing"
    evaluating = "Evaluating"
    creating = "Creating"


class QuestionsRequest(BaseModel):
    doc_id: str
    level: BloomLevel = BloomLevel.understanding
    count: int = Field(default=10, ge=1, le=30)


class QuestionsResponse(BaseModel):
    doc_id: str
    questions: str
    tools_used: List[str]
