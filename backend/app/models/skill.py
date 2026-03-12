from pydantic import BaseModel


class EvaluationRequest(BaseModel):
    job_role: str
    user_skills: list[str]
    resume_id: str | None = None


class SkillGapResponse(BaseModel):
    id: str
    job_role: str
    skill_match_percentage: int
    matched_skills: list[str]
    skill_gaps: list[str]
    eligibility_level: str
    recommendation: str
