from pydantic import BaseModel


class ProgressSummary(BaseModel):
    user_id: str
    summary: dict
    recent_activities: list[dict]
