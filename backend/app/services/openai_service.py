import json
import io

from openai import AsyncOpenAI

from app.config import settings

_client = AsyncOpenAI(api_key=settings.openai_api_key)


def extract_text_from_bytes(content: bytes, content_type: str) -> str:
    """Extract raw text from PDF or DOCX bytes."""
    if content_type == "application/pdf":
        import fitz  # PyMuPDF
        doc = fitz.open(stream=content, filetype="pdf")
        return "\n".join(page.get_text() for page in doc)
    else:
        import docx
        doc = docx.Document(io.BytesIO(content))
        return "\n".join(p.text for p in doc.paragraphs)


async def parse_resume(raw_text: str) -> dict:
    """Use GPT-4 to extract structured resume data."""
    system_prompt = (
        "You are an expert resume analyser. Given resume text, extract structured information "
        "and return ONLY a valid JSON object with these keys: "
        "candidate_name, email, phone, skills (list), education (list of {degree, institution, year}), "
        "experience (list of {role, company, duration, description}), overall_score (0-100), "
        "strengths (list), improvements (list)."
    )
    response = await _client.chat.completions.create(
        model="gpt-4",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": raw_text[:6000]},
        ],
        response_format={"type": "json_object"},
        temperature=0.2,
    )
    return json.loads(response.choices[0].message.content)


async def evaluate_skills(job_role: str, user_skills: list[str]) -> dict:
    """Compare user skills against a job role and return gap analysis."""
    system_prompt = (
        "You are a career coach. Compare the user's skills to the requirements for a given job role. "
        "Return ONLY a JSON object with: skill_match_percentage (int 0-100), "
        "matched_skills (list), skill_gaps (list), eligibility_level (Beginner/Intermediate/Advanced), "
        "recommendation (string)."
    )
    user_msg = f"Job Role: {job_role}\nUser Skills: {', '.join(user_skills)}"
    response = await _client.chat.completions.create(
        model="gpt-4",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_msg},
        ],
        response_format={"type": "json_object"},
        temperature=0.2,
    )
    return json.loads(response.choices[0].message.content)


async def generate_training_plan(job_role: str, skill_gaps: list[str], duration_weeks: int) -> list[dict]:
    """Generate a week-by-week training plan for given skill gaps."""
    system_prompt = (
        "You are a learning path designer. Create a structured training plan. "
        f"Return ONLY a JSON array of {duration_weeks} week objects, each with: "
        "week (int), topic (str), description (str), estimated_hours (int)."
    )
    user_msg = f"Job Role: {job_role}\nSkill Gaps: {', '.join(skill_gaps)}\nDuration: {duration_weeks} weeks"
    response = await _client.chat.completions.create(
        model="gpt-4",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_msg},
        ],
        response_format={"type": "json_object"},
        temperature=0.4,
    )
    data = json.loads(response.choices[0].message.content)
    return data.get("weeks", data) if isinstance(data, dict) else data


async def generate_quiz(domain: str, difficulty: str, question_count: int) -> list[dict]:
    """Generate multiple-choice quiz questions."""
    system_prompt = (
        f"Generate {question_count} multiple-choice questions for the domain '{domain}' "
        f"at {difficulty} level. Return ONLY a JSON array where each element has: "
        "id (int), question (str), options ({A, B, C, D}), correct_answer (str), explanation (str)."
    )
    response = await _client.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "system", "content": system_prompt}],
        response_format={"type": "json_object"},
        temperature=0.5,
    )
    data = json.loads(response.choices[0].message.content)
    return data.get("questions", data) if isinstance(data, dict) else data


async def generate_interview_question(job_role: str, experience_level: str, round_number: int) -> str:
    """Generate a single interview question for the given round."""
    prompt = (
        f"Generate one {experience_level}-level interview question for a {job_role} role "
        f"(round {round_number}). Return only the question text, no extra commentary."
    )
    response = await _client.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.6,
    )
    return response.choices[0].message.content.strip()


async def evaluate_interview_answer(job_role: str, round_number: int, answer: str) -> dict:
    """Evaluate a mock interview answer and return structured feedback."""
    system_prompt = (
        "You are an expert interviewer. Evaluate the candidate's answer and return ONLY a JSON object with: "
        "score (int 0-10), strengths (list of strings), improvements (list of strings), overall (str)."
    )
    user_msg = f"Job Role: {job_role}\nRound: {round_number}\nAnswer: {answer}"
    response = await _client.chat.completions.create(
        model="gpt-4",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_msg},
        ],
        response_format={"type": "json_object"},
        temperature=0.3,
    )
    return json.loads(response.choices[0].message.content)


async def recommend_jobs(user_skills: list[str]) -> list[dict]:
    """Recommend job roles based on user's skill set."""
    system_prompt = (
        "You are a career advisor. Based on the user's skills, recommend 5 job roles. "
        "Return ONLY a JSON array, each element with: role (str), match_percentage (int), "
        "rationale (str), skill_gaps_remaining (list)."
    )
    response = await _client.chat.completions.create(
        model="gpt-4",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"User Skills: {', '.join(user_skills)}"},
        ],
        response_format={"type": "json_object"},
        temperature=0.4,
    )
    data = json.loads(response.choices[0].message.content)
    return data.get("recommended_roles", data) if isinstance(data, dict) else data
