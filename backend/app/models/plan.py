from pydantic import BaseModel


class YouTubeResource(BaseModel):
    video_id: str
    title: str
    channel: str
    thumbnail: str
    url: str


class VisualAsset(BaseModel):
    image_url: str
    photographer: str


class PlanWeek(BaseModel):
    week: int
    topic: str
    description: str
    estimated_hours: int
    youtube_resources: list[YouTubeResource]
    visual_assets: list[VisualAsset]
    completed: bool = False


class PlanRequest(BaseModel):
    job_role: str
    skill_gaps: list[str]
    evaluation_id: str | None = None
    duration_weeks: int = 8


class TrainingPlan(BaseModel):
    id: str
    job_role: str
    total_weeks: int
    weeks: list[PlanWeek]
