import os
from flask import Flask, render_template, request, jsonify, session
from werkzeug.utils import secure_filename

from config import Config
from db import run_query
from resume_parser import extract_resume_text
import gemini_service

app = Flask(__name__)
app.config.from_object(Config)
os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in Config.ALLOWED_RESUME_EXTENSIONS


# ---------- PAGE ROUTES ----------

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/interview")
def interview_page():
    return render_template("interview.html")


@app.route("/report")
def report_page():
    return render_template("report.html")


# ---------- API: SETUP ----------

@app.route("/api/start_session", methods=["POST"])
def start_session():
    """
    Accepts multipart/form-data: name, email, job_role, and optional resume file.
    Creates a candidate + interview_session, generates questions with Gemini,
    stores them, and returns session_id + questions to the frontend.
    """
    name = request.form.get("name", "")
    email = request.form.get("email", "")
    job_role = request.form.get("job_role", "").strip()

    if not job_role:
        return jsonify({"error": "job_role is required"}), 400

    resume_text = ""
    resume_filename = None
    resume_file = request.files.get("resume")
    if resume_file and resume_file.filename and allowed_file(resume_file.filename):
        resume_filename = secure_filename(resume_file.filename)
        filepath = os.path.join(Config.UPLOAD_FOLDER, resume_filename)
        resume_file.save(filepath)
        resume_text = extract_resume_text(filepath)

    candidate_id = run_query(
        "INSERT INTO candidates (name, email, job_role, resume_text, resume_filename) VALUES (%s, %s, %s, %s, %s)",
        (name, email, job_role, resume_text, resume_filename),
    )

    session_id = run_query(
        "INSERT INTO interview_sessions (candidate_id, job_role) VALUES (%s, %s)",
        (candidate_id, job_role),
    )

    try:
        questions = gemini_service.generate_questions(job_role, resume_text)
    except Exception as e:
        return jsonify({"error": f"Failed to generate questions: {e}"}), 500

    saved_questions = []
    for idx, q in enumerate(questions):
        qid = run_query(
            "INSERT INTO questions (session_id, question_text, question_type, question_order) VALUES (%s, %s, %s, %s)",
            (session_id, q["question"], q["type"], idx),
        )
        saved_questions.append({"id": qid, "type": q["type"], "question": q["question"]})

    session["session_id"] = session_id
    session["job_role"] = job_role

    return jsonify({"session_id": session_id, "questions": saved_questions})


# ---------- API: ANSWERING ----------

@app.route("/api/submit_answer", methods=["POST"])
def submit_answer():
    """
    Accepts JSON: {question_id, question_type, question_text, answer, language (optional)}
    Evaluates the answer with Gemini and stores the score/feedback.
    """
    data = request.get_json()
    question_id = data.get("question_id")
    question_type = data.get("question_type")
    question_text = data.get("question_text")
    answer = data.get("answer", "")
    job_role = session.get("job_role", "the role")

    if not answer.strip():
        return jsonify({"error": "answer cannot be empty"}), 400

    try:
        if question_type == "coding":
            result = gemini_service.evaluate_code(
                job_role, question_text, answer, data.get("language", "python")
            )
        else:
            result = gemini_service.evaluate_answer(job_role, question_text, answer)
    except Exception as e:
        return jsonify({"error": f"Evaluation failed: {e}"}), 500

    run_query(
        """INSERT INTO answers (question_id, answer_text, score, feedback, strengths, improvements)
           VALUES (%s, %s, %s, %s, %s, %s)""",
        (
            question_id,
            answer,
            result["score"],
            result["feedback"],
            result.get("strengths", ""),
            result.get("improvements", ""),
        ),
    )

    return jsonify(result)


# ---------- API: FINAL REPORT ----------

@app.route("/api/report/<int:session_id>", methods=["GET"])
def get_report(session_id):
    questions = run_query(
        "SELECT * FROM questions WHERE session_id = %s ORDER BY question_order",
        (session_id,),
        fetch=True,
    )

    qa_pairs = []
    total_score = 0
    scored_count = 0

    for q in questions:
        ans = run_query(
            "SELECT * FROM answers WHERE question_id = %s ORDER BY id DESC LIMIT 1",
            (q["id"],),
            fetch_one=True,
        )
        if ans:
            qa_pairs.append(
                {
                    "question": q["question_text"],
                    "type": q["question_type"],
                    "answer": ans["answer_text"],
                    "score": float(ans["score"]) if ans["score"] is not None else 0,
                    "feedback": ans["feedback"],
                    "strengths": ans["strengths"],
                    "improvements": ans["improvements"],
                }
            )
            if ans["score"] is not None:
                total_score += float(ans["score"])
                scored_count += 1

    job_role = session.get("job_role")
    if not job_role:
        sess_row = run_query(
            "SELECT job_role FROM interview_sessions WHERE id = %s", (session_id,), fetch_one=True
        )
        job_role = sess_row["job_role"] if sess_row else "the role"

    summary = {"overall_score": round(total_score / scored_count, 1) if scored_count else 0}
    try:
        ai_summary = gemini_service.generate_final_report(job_role, qa_pairs)
        summary.update(ai_summary)
    except Exception:
        pass  # fall back to just the numeric average if Gemini call fails

    run_query(
        "UPDATE interview_sessions SET status = 'completed', overall_score = %s WHERE id = %s",
        (summary["overall_score"], session_id),
    )

    return jsonify({"job_role": job_role, "qa_pairs": qa_pairs, "summary": summary})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
