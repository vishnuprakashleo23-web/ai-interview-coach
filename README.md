# 🎯 AI Interview Coach

An AI-powered mock interview platform that generates role-specific interview questions, lets candidates answer by voice or text, evaluates responses in real time using Google Gemini, and produces a full performance report — including a coding round with automated scoring.

Built to simulate a real interview experience end-to-end: **resume upload → tailored questions → voice/coding answers → AI evaluation → performance report.**

## ✨ Features
- **Role-based question generation** — Gemini generates behavioral, technical, and coding questions tailored to the target job role (and resume, if uploaded).
- **Resume upload & parsing** — extracts text from PDF/TXT resumes to personalize questions.
- **Voice interview mode** — answer by speaking, using the browser's Web Speech API (no extra API cost).
- **AI answer evaluation** — each answer is scored 0–100 with structured feedback (strengths + areas to improve).
- **Coding questions & scoring** — dedicated coding round with an in-browser code editor, evaluated by Gemini for correctness, efficiency, and code quality.
- **Performance report** — end-of-interview summary with overall score, strengths, weaknesses, and a hiring-readiness recommendation.
- **Responsive UI** — clean, mobile-friendly interface built with vanilla HTML/CSS/JS.

## 🛠️ Tech Stack
**Backend:** Python, Flask, Google Gemini API, MySQL
**Frontend:** HTML5, CSS3, JavaScript (Web Speech API)
**Other:** PyPDF2 (resume parsing), python-dotenv (config)

## 📂 Project Structure
```
ai_interview_coach/
├── app.py                 # Flask routes
├── config.py               # Env-based configuration
├── db.py                   # MySQL connection helper
├── gemini_service.py       # All Gemini API calls (questions, scoring, report)
├── resume_parser.py        # PDF/TXT resume text extraction
├── database.sql            # MySQL schema
├── requirements.txt
├── templates/               # index.html, interview.html, report.html
└── static/                  # CSS and JS
```

## 📸 Demo
*(Add a screenshot or GIF of the interview flow here — recruiters engage far more with repos that show a visual preview.)*

## 🗺️ Roadmap
- Sandboxed code execution for real test-case scoring (e.g. via Judge0)
- User authentication and interview history
- Deployment guide (Render / PlanetScale)

## 📄 License
MIT — feel free to fork and build on this.
