import json
import re
import google.generativeai as genai
from config import Config

genai.configure(api_key=Config.GEMINI_API_KEY)
MODEL_NAME = "gemini-2.5-flash"


def _extract_json(text):
    cleaned = re.sub(r"```json|```", "", text).strip()
    return json.loads(cleaned)


def generate_questions(job_role, resume_text="", num_behavioral=4, num_coding=2):

    model = genai.GenerativeModel(MODEL_NAME)

    resume_context = f"\nCandidate resume summary:\n{resume_text[:3000]}" if resume_text else ""

    prompt = f"""
You are an expert technical interviewer. Generate interview questions for the role: "{job_role}".
{resume_context}

Return ONLY valid JSON (no markdown fences, no extra text) in this exact format:
{{
  "questions": [
    {{"type": "behavioral", "question": "..."}},
    {{"type": "technical", "question": "..."}},
    {{"type": "coding", "question": "..."}}
  ]
}}

Rules:
- Generate exactly {num_behavioral} "behavioral" or "technical" questions relevant to the role.
- Generate exactly {num_coding} "coding" questions solvable in 15-20 minutes, relevant to the role's tech stack.
- If a resume summary was provided, tailor at least 2 questions to the candidate's background.
- Keep each question concise (1-3 sentences).
"""
    response = model.generate_content(prompt)
    data = _extract_json(response.text)
    return data["questions"]


def evaluate_answer(job_role, question, answer):

    model = genai.GenerativeModel(MODEL_NAME)

    prompt = f"""
You are an expert interviewer evaluating a candidate for the role: "{job_role}".

Question: {question}
Candidate's answer: {answer}

Return ONLY valid JSON (no markdown fences) in this exact format:
{{
  "score": <integer 0-100>,
  "feedback": "<2-3 sentence overall assessment>",
  "strengths": "<short comma-separated list>",
  "improvements": "<short comma-separated list>"
}}
Score based on: relevance, clarity, structure (e.g. STAR method for behavioral), and depth of knowledge.
"""
    response = model.generate_content(prompt)
    return _extract_json(response.text)


def evaluate_code(job_role, question, code, language="python"):

    model = genai.GenerativeModel(MODEL_NAME)

    prompt = f"""
You are a senior software engineer conducting a coding interview for the role: "{job_role}".

Coding question: {question}
Candidate's code ({language}):
{code}

Return ONLY valid JSON (no markdown fences) in this exact format:
{{
  "score": <integer 0-100>,
  "feedback": "<2-3 sentence assessment covering correctness, efficiency, and code quality>",
  "strengths": "<short comma-separated list>",
  "improvements": "<short comma-separated list>"
}}
"""
    response = model.generate_content(prompt)
    return _extract_json(response.text)


def generate_final_report(job_role, qa_pairs):

    model = genai.GenerativeModel(MODEL_NAME)

    transcript = "\n\n".join(
        f"Q: {qa['question']}\nA: {qa['answer']}\nScore: {qa['score']}"
        for qa in qa_pairs
    )

    prompt = f"""
You are summarizing a mock interview for a "{job_role}" candidate.

Full transcript with per-question scores:
{transcript}

Return ONLY valid JSON (no markdown fences) in this exact format:
{{
  "overall_score": <integer 0-100>,
  "summary": "<3-4 sentence overall performance summary>",
  "strengths": "<comma-separated list of key strengths>",
  "weaknesses": "<comma-separated list of areas to improve>",
  "recommendation": "<1-2 sentence hiring-readiness recommendation>"
}}
"""
    response = model.generate_content(prompt)
    return _extract_json(response.text)
