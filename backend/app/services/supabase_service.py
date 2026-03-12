"""
Supabase CRUD helpers — called by routers to persist and retrieve data.
Each function returns plain dicts that are converted to Pydantic models by the router.
"""

import uuid
from datetime import datetime, timezone

from supabase import Client


# ─── Resume ─────────────────────────────────────────────────────────────────

async def save_resume(db: Client, user_id: str, parsed: dict, raw_text: str) -> dict:
    record = {
        "id": str(uuid.uuid4()),
        "user_id": user_id,
        "candidate_name": parsed.get("candidate_name", ""),
        "email": parsed.get("email", ""),
        "phone": parsed.get("phone", ""),
        "skills": parsed.get("skills", []),
        "education": parsed.get("education", []),
        "experience": parsed.get("experience", []),
        "overall_score": parsed.get("overall_score", 0),
        "strengths": parsed.get("strengths", []),
        "improvements": parsed.get("improvements", []),
        "raw_text": raw_text[:5000],
        "parsed_at": datetime.now(timezone.utc).isoformat(),
    }
    db.table("resumes").insert(record).execute()
    return record


async def get_latest_resume(db: Client, user_id: str) -> dict | None:
    result = (
        db.table("resumes")
        .select("*")
        .eq("user_id", user_id)
        .order("parsed_at", desc=True)
        .limit(1)
        .execute()
    )
    return result.data[0] if result.data else None


# ─── Skill Evaluation ────────────────────────────────────────────────────────

async def save_evaluation(db: Client, user_id: str, payload, result: dict) -> dict:
    record = {
        "id": str(uuid.uuid4()),
        "user_id": user_id,
        "resume_id": payload.resume_id,
        "job_role": payload.job_role,
        "skill_match_percentage": result.get("skill_match_percentage", 0),
        "matched_skills": result.get("matched_skills", []),
        "skill_gaps": result.get("skill_gaps", []),
        "eligibility_level": result.get("eligibility_level", ""),
        "recommendation": result.get("recommendation", ""),
        "evaluated_at": datetime.now(timezone.utc).isoformat(),
    }
    db.table("skill_evaluations").insert(record).execute()
    return record


async def get_latest_evaluation(db: Client, user_id: str) -> dict | None:
    result = (
        db.table("skill_evaluations")
        .select("*")
        .eq("user_id", user_id)
        .order("evaluated_at", desc=True)
        .limit(1)
        .execute()
    )
    return result.data[0] if result.data else None


# ─── Training Plan ───────────────────────────────────────────────────────────

async def save_training_plan(db: Client, user_id: str, payload, weeks: list[dict]) -> dict:
    record = {
        "id": str(uuid.uuid4()),
        "user_id": user_id,
        "evaluation_id": payload.evaluation_id,
        "job_role": payload.job_role,
        "total_weeks": payload.duration_weeks,
        "weeks": weeks,
        "is_active": True,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    # Deactivate previous plans
    db.table("training_plans").update({"is_active": False}).eq("user_id", user_id).execute()
    db.table("training_plans").insert(record).execute()
    return record


async def get_active_plan(db: Client, user_id: str) -> dict | None:
    result = (
        db.table("training_plans")
        .select("*")
        .eq("user_id", user_id)
        .eq("is_active", True)
        .limit(1)
        .execute()
    )
    return result.data[0] if result.data else None


# ─── Quiz ────────────────────────────────────────────────────────────────────

async def create_quiz_session(db: Client, user_id: str, domain: str, difficulty: str, questions: list[dict]) -> str:
    session_id = str(uuid.uuid4())
    db.table("quiz_results").insert({
        "id": session_id,
        "user_id": user_id,
        "domain": domain,
        "difficulty": difficulty,
        "total_questions": len(questions),
        "score": 0,
        "percentage": 0,
        "questions": questions,
        "submitted_at": datetime.now(timezone.utc).isoformat(),
    }).execute()
    return session_id


async def score_and_save_quiz(db: Client, user_id: str, quiz_id: str, answers: dict) -> dict:
    result = db.table("quiz_results").select("*").eq("id", quiz_id).eq("user_id", user_id).single().execute()
    if not result.data:
        return {"error": "Quiz session not found"}

    questions = result.data["questions"]
    scored = []
    correct_count = 0
    for q in questions:
        q_id = str(q["id"])
        user_ans = answers.get(q_id, "")
        is_correct = user_ans == q.get("correct_answer", "")
        if is_correct:
            correct_count += 1
        scored.append({
            "question_id": q["id"],
            "user_answer": user_ans,
            "correct_answer": q.get("correct_answer"),
            "is_correct": is_correct,
            "explanation": q.get("explanation", ""),
        })

    percentage = round((correct_count / len(questions)) * 100, 2) if questions else 0
    db.table("quiz_results").update({
        "score": correct_count,
        "percentage": percentage,
    }).eq("id", quiz_id).execute()

    return {
        "quiz_id": quiz_id,
        "score": correct_count,
        "total": len(questions),
        "percentage": percentage,
        "results": scored,
        "submitted_at": datetime.now(timezone.utc).isoformat(),
    }


# ─── Interview ───────────────────────────────────────────────────────────────

async def create_interview_session(
    db: Client, user_id: str, job_role: str, experience_level: str, total_rounds: int
) -> str:
    session_id = str(uuid.uuid4())
    db.table("interview_sessions").insert({
        "id": session_id,
        "user_id": user_id,
        "job_role": job_role,
        "experience_level": experience_level,
        "total_rounds": total_rounds,
        "completed_rounds": 0,
        "rounds": [],
        "status": "in_progress",
        "started_at": datetime.now(timezone.utc).isoformat(),
    }).execute()
    return session_id


async def get_interview_session(db: Client, session_id: str, user_id: str) -> dict:
    result = (
        db.table("interview_sessions")
        .select("*")
        .eq("id", session_id)
        .eq("user_id", user_id)
        .single()
        .execute()
    )
    return result.data or {}


async def save_interview_round(db: Client, session_id: str, round_num: int, answer: str, feedback: dict):
    result = db.table("interview_sessions").select("rounds, completed_rounds").eq("id", session_id).single().execute()
    rounds = result.data.get("rounds", [])
    rounds.append({"round": round_num, "answer": answer, "feedback": feedback})
    db.table("interview_sessions").update({
        "rounds": rounds,
        "completed_rounds": round_num,
    }).eq("id", session_id).execute()


async def finalize_interview_session(db: Client, session_id: str, user_id: str) -> dict:
    result = db.table("interview_sessions").select("*").eq("id", session_id).eq("user_id", user_id).single().execute()
    session = result.data or {}
    rounds = session.get("rounds", [])

    avg_score = round(
        sum(r.get("feedback", {}).get("score", 0) for r in rounds) / len(rounds) * 10
        if rounds else 0,
        1,
    )
    db.table("interview_sessions").update({
        "overall_score": int(avg_score),
        "status": "completed",
        "completed_at": datetime.now(timezone.utc).isoformat(),
    }).eq("id", session_id).execute()

    return {
        "session_id": session_id,
        "total_rounds": len(rounds),
        "overall_score": int(avg_score),
        "completed_at": datetime.now(timezone.utc).isoformat(),
    }


# ─── Progress ────────────────────────────────────────────────────────────────

async def get_progress_summary(db: Client, user_id: str) -> dict:
    quizzes = db.table("quiz_results").select("score, percentage, domain, submitted_at").eq("user_id", user_id).execute().data or []
    interviews = db.table("interview_sessions").select("overall_score, job_role, completed_at").eq("user_id", user_id).eq("status", "completed").execute().data or []

    avg_quiz = round(sum(q["percentage"] for q in quizzes) / len(quizzes), 1) if quizzes else 0
    best_quiz = max((q["percentage"] for q in quizzes), default=0)
    avg_interview = round(sum(i["overall_score"] for i in interviews if i["overall_score"]) / len(interviews), 1) if interviews else 0

    recent = []
    for q in quizzes[-3:]:
        recent.append({"type": "quiz", "domain": q["domain"], "score": q["percentage"], "date": q["submitted_at"]})
    for i in interviews[-3:]:
        recent.append({"type": "interview", "job_role": i["job_role"], "score": i["overall_score"], "date": i["completed_at"]})
    recent.sort(key=lambda x: x["date"] or "", reverse=True)

    return {
        "user_id": user_id,
        "summary": {
            "quizzes_taken": len(quizzes),
            "average_quiz_score": avg_quiz,
            "best_quiz_score": best_quiz,
            "interviews_completed": len(interviews),
            "average_interview_score": avg_interview,
        },
        "recent_activities": recent[:5],
    }
