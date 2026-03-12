from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import auth, resume, evaluate, plan, quiz, interview, jobs, progress

app = FastAPI(
    title="VidyaMitra API",
    description="AI-powered career guidance platform — resume parsing, skill evaluation, training plans, quizzes, and mock interviews.",
    version="1.0.0",
)

# CORS — allow React dev server and production domain
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Feature routers
app.include_router(auth.router,      prefix="/auth",      tags=["Authentication"])
app.include_router(resume.router,    prefix="/resume",    tags=["Resume"])
app.include_router(evaluate.router,  prefix="/evaluate",  tags=["Skill Evaluation"])
app.include_router(plan.router,      prefix="/plan",      tags=["Training Plan"])
app.include_router(quiz.router,      prefix="/quiz",      tags=["Quiz"])
app.include_router(interview.router, prefix="/interview", tags=["Mock Interview"])
app.include_router(jobs.router,      prefix="/jobs",      tags=["Job Recommendations"])
app.include_router(progress.router,  prefix="/progress",  tags=["Progress"])


@app.get("/", tags=["Health"])
async def root():
    return {"message": "VidyaMitra API is running", "version": "1.0.0", "status": "healthy"}
