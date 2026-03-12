from typing import Any
from pydantic import BaseModel


class EducationEntry(BaseModel):
    degree: str
    institution: str
    year: str


class ExperienceEntry(BaseModel):
    role: str
    company: str
    duration: str
    description: str


class ParsedResume(BaseModel):
    id: str
    user_id: str
    parsed_at: str
    candidate_name: str
    email: str
    phone: str
    skills: list[str]
    education: list[EducationEntry]
    experience: list[ExperienceEntry]
    overall_score: int
    strengths: list[str]
    improvements: list[str]
