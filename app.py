import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
import warnings
warnings.filterwarnings('ignore')

import streamlit as st
import tempfile
import random
import time
import json
import numpy as np
from datetime import datetime, timedelta
import plotly.graph_objects as go
import plotly.express as px
from collections import Counter
import requests

from cv_analyzer import analyze_cv, analyze_cv_with_genai, read_cv
from skills_db import get_all_track_names, TRACKS_WITH_PHASES
from knowledge_engine import get_course, generate_ai_roadmap
from code_validator import CodeValidator
from market_api import LiveDataEngine
from level_assessor import LevelAssessor

# ============================================
# PAGE CONFIG
# ============================================
st.set_page_config(
    page_title="Massar AI — Smart Career Platform",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================
# SESSION STATE
# ============================================
defaults = {
    "stage": "landing",
    "result": None,
    "user_profile": None,
    "quiz_answers": {},
    "quiz_submitted": False,
    "quiz_track": None,
    "current_quiz_questions": None,
    "quiz_score": 0,
    "quiz_level": "beginner",
    "phase_completions": {},
    "edit_mode": False,
    "custom_phases": [],
    "project_submissions": {},
    "news_cache": {},
    "jobs_cache": {},
    "code_validator": None,
    "level_assessor": None,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# Initialize components
if st.session_state.code_validator is None:
    st.session_state.code_validator = CodeValidator()

if st.session_state.level_assessor is None:
    try:
        st.session_state.level_assessor = LevelAssessor()
        if not st.session_state.level_assessor.model:
            st.info("ℹ️ AI model not loaded. Run train_level_assessor.py first.")
    except Exception as e:
        st.warning(f"Level Assessor not available: {e}")
        st.session_state.level_assessor = None

live_engine = LiveDataEngine()

# ============================================
# MODERN CSS
# ============================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500&display=swap');

:root {
    --bg: #0a0a0f;
    --surface: #13131a;
    --surface2: #1c1c28;
    --border: rgba(255,255,255,0.07);
    --accent: #6c63ff;
    --accent2: #ff6584;
    --accent3: #43e97b;
    --text: #f0f0f6;
    --muted: #8888a0;
    --card-shadow: 0 4px 24px rgba(0,0,0,0.4);
}

html, body, .stApp {
    background: var(--bg) !important;
    font-family: 'DM Sans', sans-serif;
    color: var(--text);
}

[data-testid="stSidebar"] {
    background: var(--surface) !important;
    border-right: 1px solid var(--border) !important;
}
[data-testid="stSidebar"] * { color: var(--text) !important; }
[data-testid="stSidebar"] .stButton > button {
    background: rgba(108,99,255,0.15) !important;
    border: 1px solid rgba(108,99,255,0.3) !important;
    color: var(--text) !important;
}

h1, h2, h3 { font-family: 'Syne', sans-serif; }

.hero-title {
    font-family: 'Syne', sans-serif;
    font-size: clamp(2.5rem, 5vw, 4.5rem);
    font-weight: 800;
    line-height: 1.1;
    background: linear-gradient(135deg, #6c63ff 0%, #ff6584 50%, #43e97b 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0;
    animation: fadeInUp 0.8s ease-out;
}

@keyframes fadeInUp {
    from { opacity: 0; transform: translateY(30px); }
    to { opacity: 1; transform: translateY(0); }
}

@keyframes glow {
    0%, 100% { box-shadow: 0 0 0 0 rgba(108,99,255,0); }
    50% { box-shadow: 0 0 20px rgba(108,99,255,0.2); }
}

.hero-sub {
    color: var(--muted);
    font-size: 1.1rem;
    margin-top: 0.75rem;
    font-weight: 300;
}

.glass-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 1.5rem;
    box-shadow: var(--card-shadow);
    transition: border-color 0.3s, transform 0.2s;
    margin-bottom: 1rem;
    animation: fadeInUp 0.5s ease-out;
}
.glass-card:hover {
    border-color: rgba(108,99,255,0.4);
    transform: translateY(-2px);
}

.stat-card {
    background: linear-gradient(135deg, var(--surface) 0%, var(--surface2) 100%);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 1.25rem;
    text-align: center;
}
.stat-card .stat-value {
    font-family: 'Syne', sans-serif;
    font-size: 2rem;
    font-weight: 800;
    background: linear-gradient(135deg, #6c63ff, #ff6584);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.stat-card .stat-label {
    color: var(--muted);
    font-size: 0.8rem;
    margin-top: 0.25rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}

.phase-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 1.2rem 1.5rem;
    margin-bottom: 0.75rem;
    border-left: 4px solid transparent;
    transition: all 0.3s;
}
.phase-done { border-left-color: #43e97b !important; }
.phase-active { border-left-color: #6c63ff !important; animation: glow 2.5s infinite; }
.phase-locked { opacity: 0.45; border-left-color: #444 !important; }

.skill-pill {
    display: inline-block;
    background: rgba(108,99,255,0.15);
    border: 1px solid rgba(108,99,255,0.3);
    color: #a89fff;
    padding: 0.3rem 0.85rem;
    border-radius: 100px;
    font-size: 0.78rem;
    font-weight: 500;
    margin: 0.2rem;
    transition: all 0.2s;
}
.skill-pill:hover {
    background: rgba(108,99,255,0.35);
    transform: translateY(-1px);
}

.news-card {
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 1rem 1.25rem;
    margin-bottom: 0.75rem;
    transition: border-color 0.2s;
}
.news-card:hover { border-color: rgba(108,99,255,0.35); }
.news-source { color: var(--accent); font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.08em; font-weight: 600; }
.news-title { font-family: 'Syne', sans-serif; font-size: 0.95rem; margin: 0.3rem 0; font-weight: 600; }
.news-date { color: var(--muted); font-size: 0.75rem; }

.job-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 1.25rem;
    margin-bottom: 1rem;
    transition: all 0.3s;
}
.job-card:hover { border-color: rgba(108,99,255,0.4); transform: translateY(-2px); }
.job-title { font-family: 'Syne', sans-serif; font-size: 1.1rem; font-weight: 700; }
.job-company { color: var(--accent); font-weight: 600; }
.job-meta { color: var(--muted); font-size: 0.85rem; margin: 0.3rem 0; }
.match-high { color: #43e97b; font-weight: 700; }

.level-badge {
    display: inline-block;
    padding: 0.25rem 0.75rem;
    border-radius: 100px;
    font-size: 0.75rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}
.level-beginner { background: rgba(67,233,123,0.15); color: #43e97b; border: 1px solid rgba(67,233,123,0.3); }
.level-intermediate { background: rgba(255,165,0,0.15); color: #ffa500; border: 1px solid rgba(255,165,0,0.3); }
.level-advanced { background: rgba(255,101,132,0.15); color: #ff6584; border: 1px solid rgba(255,101,132,0.3); }

.stButton > button {
    background: linear-gradient(135deg, #6c63ff 0%, #9c63ff 100%) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 0.6rem 1.5rem !important;
    font-weight: 600 !important;
    font-family: 'DM Sans', sans-serif !important;
    transition: all 0.3s !important;
}
.stButton > button:hover { opacity: 0.88 !important; transform: scale(1.01) !important; }

.stTabs [data-baseweb="tab-list"] {
    background: var(--surface) !important;
    border-radius: 14px !important;
    padding: 6px !important;
    gap: 4px !important;
    border: 1px solid var(--border) !important;
}
.stTabs [data-baseweb="tab"] {
    color: var(--muted) !important;
    border-radius: 10px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 500 !important;
}
.stTabs [aria-selected="true"] {
    background: rgba(108,99,255,0.25) !important;
    color: #a89fff !important;
}

.stSelectbox > div > div, .stTextInput > div > div > input, .stTextArea > div > div > textarea {
    background: var(--surface2) !important;
    border: 1px solid var(--border) !important;
    color: var(--text) !important;
    border-radius: 10px !important;
}

.tip-card {
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 1rem 1.25rem;
    margin-bottom: 0.75rem;
}
.tip-card .tip-num {
    font-family: 'Syne', sans-serif;
    font-size: 2rem;
    font-weight: 800;
    color: rgba(108,99,255,0.25);
    line-height: 1;
}

.resource-row {
    display: flex;
    align-items: center;
    gap: 0.6rem;
    padding: 0.5rem 0;
    border-bottom: 1px solid var(--border);
}
.res-type-badge {
    font-size: 0.7rem;
    padding: 0.15rem 0.5rem;
    border-radius: 6px;
    font-weight: 700;
    text-transform: uppercase;
}
.res-course { background: rgba(67,233,123,0.15); color: #43e97b; }
.res-video { background: rgba(255,101,132,0.15); color: #ff6584; }
.res-book { background: rgba(255,165,0,0.15); color: #ffa500; }
.res-practice { background: rgba(108,99,255,0.15); color: #a89fff; }
.res-reading { background: rgba(100,200,255,0.15); color: #64c8ff; }
</style>
""", unsafe_allow_html=True)

# ============================================
# SIDEBAR
# ============================================
with st.sidebar:
    st.markdown("""
    <div style="padding:1.5rem 0 0.5rem; text-align:center;">
        <div style="font-size:2.5rem;">🧭</div>
        <div style="font-family:'Syne',sans-serif;font-size:1.4rem;font-weight:800;margin-top:0.3rem;">Massar AI</div>
        <div style="color:#8888a0;font-size:0.8rem;">Smart Career Platform</div>
    </div>
    """, unsafe_allow_html=True)

    if st.session_state.user_profile:
        p = st.session_state.user_profile
        lvl = p.get("level", "beginner")
        st.markdown(f"""
        <div class="glass-card" style="margin-top:1rem;">
            <div style="font-size:0.75rem;color:#8888a0;text-transform:uppercase;letter-spacing:0.08em;">Active Profile</div>
            <div style="font-family:'Syne',sans-serif;font-size:1.1rem;font-weight:700;margin:0.4rem 0 0.2rem;">{p.get("name","User")}</div>
            <div class="level-badge level-{lvl}">{lvl}</div>
            <div style="color:#a89fff;font-size:0.85rem;margin-top:0.5rem;">📍 {p.get("recommended_track","—")}</div>
            <div style="color:#43e97b;font-size:0.85rem;">⭐ XP: {p.get("xp",0)}</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("🔄 Reset & Start Over", use_container_width=True):
            for k in list(st.session_state.keys()):
                del st.session_state[k]
            st.rerun()
    else:
        st.info("Complete your assessment to see your profile here.")

    st.markdown("<div style='margin-top:2rem;color:#8888a0;font-size:0.72rem;text-align:center;'>© 2026 Massar AI</div>", unsafe_allow_html=True)

# ============================================
# HELPERS
# ============================================

def get_random_quiz_questions(track: str) -> list:
    question_bank = {
        "Web Development": [
            {"question": "What does API stand for?", "options": ["Application Programming Interface", "Application Program Integration", "Advanced Programming Interface", "Application Protocol Interface"], "correct": "Application Programming Interface"},
            {"question": "Which of the following is a JavaScript UI framework?", "options": ["Django", "Flask", "React", "Laravel"], "correct": "React"},
            {"question": "What is the purpose of Git?", "options": ["Version Control", "Database Management", "Server Deployment", "Code Compilation"], "correct": "Version Control"},
            {"question": "What does CSS stand for?", "options": ["Creative Style Sheets", "Computer Style Sheets", "Cascading Style Sheets", "Colorful Style Sheets"], "correct": "Cascading Style Sheets"},
            {"question": "What does REST stand for in REST API?", "options": ["Remote Execution State Transfer", "Representational State Transfer", "Remote State Technology", "Real-time Sync Transfer"], "correct": "Representational State Transfer"},
        ],
        "Data Science": [
            {"question": "What is Pandas primarily used for?", "options": ["Data manipulation", "Machine Learning", "Visualization only", "Web development"], "correct": "Data manipulation"},
            {"question": "What does SQL stand for?", "options": ["Structured Query Language", "Simple Query Language", "Standard Query Language", "System Query Language"], "correct": "Structured Query Language"},
            {"question": "What is overfitting in ML?", "options": ["Model performs well on training but poorly on test", "Model performs poorly on both", "Model is too simple", "Model is too slow"], "correct": "Model performs well on training but poorly on test"},
            {"question": "Which library is used for numerical computing in Python?", "options": ["Pandas", "NumPy", "Matplotlib", "Scikit-learn"], "correct": "NumPy"},
            {"question": "What is the purpose of cross-validation?", "options": ["Speed up training", "Estimate model performance on unseen data", "Reduce dataset size", "Visualize data"], "correct": "Estimate model performance on unseen data"},
        ],
        "Artificial Intelligence": [
            {"question": "What is supervised learning?", "options": ["Learning with labeled data", "Learning without labels", "Learning by rewards", "Learning from rules only"], "correct": "Learning with labeled data"},
            {"question": "What is a Transformer in AI?", "options": ["An electrical component", "An attention-based neural network architecture", "A data preprocessing tool", "A type of decision tree"], "correct": "An attention-based neural network architecture"},
            {"question": "What does NLP stand for?", "options": ["Natural Language Processing", "Neural Language Protocol", "Network Learning Protocol", "Non-linear Programming"], "correct": "Natural Language Processing"},
            {"question": "What is TensorFlow?", "options": ["ML framework by Google", "A database system", "A web framework", "A UI library"], "correct": "ML framework by Google"},
            {"question": "What is fine-tuning an LLM?", "options": ["Training from scratch", "Adjusting a pre-trained model on domain-specific data", "Deleting model layers", "Increasing model size"], "correct": "Adjusting a pre-trained model on domain-specific data"},
        ],
        "Cybersecurity": [
            {"question": "What is a firewall?", "options": ["A type of virus", "Network security system that filters traffic", "A coding language", "A database tool"], "correct": "Network security system that filters traffic"},
            {"question": "What does VPN stand for?", "options": ["Virtual Private Network", "Very Private Node", "Verified Protocol Network", "Virtual Public Node"], "correct": "Virtual Private Network"},
            {"question": "What is phishing?", "options": ["A fishing hobby", "Social engineering attack via fake emails/sites", "Network scanning tool", "Password recovery method"], "correct": "Social engineering attack via fake emails/sites"},
            {"question": "What is the OWASP Top 10?", "options": ["10 best coding practices", "List of top 10 web application security risks", "Top 10 programming languages", "10 fastest algorithms"], "correct": "List of top 10 web application security risks"},
            {"question": "What is the purpose of penetration testing?", "options": ["Improving UI design", "Finding system vulnerabilities before attackers do", "Speeding up databases", "Optimizing code performance"], "correct": "Finding system vulnerabilities before attackers do"},
        ],
        "Mobile Development": [
            {"question": "What language is Flutter built on?", "options": ["Java", "Kotlin", "Dart", "Swift"], "correct": "Dart"},
            {"question": "What is Flutter?", "options": ["A database", "A cross-platform mobile UI framework by Google", "A server language", "A CSS framework"], "correct": "A cross-platform mobile UI framework by Google"},
            {"question": "What is Firebase?", "options": ["Google's backend platform for mobile/web apps", "A mobile testing tool only", "A UI component library", "A programming language"], "correct": "Google's backend platform for mobile/web apps"},
            {"question": "What is state management in Flutter?", "options": ["Managing app file storage", "Managing and sharing UI state across widgets", "Managing app icons and assets", "Managing device permissions only"], "correct": "Managing and sharing UI state across widgets"},
            {"question": "What does CI/CD stand for in mobile dev?", "options": ["Code Integration / Code Deployment", "Continuous Integration / Continuous Delivery", "Central Interface / Central Design", "Code Inspection / Code Delivery"], "correct": "Continuous Integration / Continuous Delivery"},
        ],
    }

    questions = question_bank.get(track, question_bank["Web Development"]).copy()
    for q in questions:
        original_correct = q["correct"]
        random.shuffle(q["options"])
        q["correct"] = original_correct
    return questions


def build_dynamic_roadmap(track, level, known_skills, custom_phases=None):
    base_phases = TRACKS_WITH_PHASES.get(track, {}).get("phases", [])
    if custom_phases:
        base_phases = base_phases + custom_phases

    roadmap = []
    for i, phase in enumerate(base_phases[:15]):
        is_locked = i > 0 and not roadmap[i-1].get("completed", False)
        roadmap.append({
            "phase": i + 1,
            "skill": phase.get("skill", f"Skill {i+1}"),
            "description": f"Master {phase.get('skill', 'this skill')} — phase {i+1} of your {track} journey",
            "completed": False,
            "locked": is_locked,
            "level": phase.get("difficulty", "beginner"),
            "test_cases": [{"input": 5, "expected": 10}],
            "expected_concepts": ["function", "return"]
        })
    return roadmap


def get_course_resources(skill: str, ai_resources=None) -> dict:
    if ai_resources:
        return {
            "sources": ai_resources,
            "project": "See project above",
            "tasks": []
        }
    return get_course(skill)


def type_badge(level: str) -> str:
    return f'<span class="level-badge level-{level}">{level}</span>'


# ============================================
# LANDING
# ============================================
if st.session_state.stage == "landing":
    st.markdown("""
    <div style="padding: 4rem 0 2rem; text-align:center;">
        <p class="hero-sub" style="letter-spacing:0.15em;text-transform:uppercase;font-size:0.85rem;color:#6c63ff;font-weight:600;">AI-Powered Career Platform • 2026</p>
        <h1 class="hero-title">Your Career Path,<br>Designed by AI</h1>
        <p class="hero-sub" style="max-width:520px;margin:1rem auto 0;">Massar analyzes your skills, maps market demand, and builds your personalized learning roadmap — all in under 2 minutes.</p>
    </div>
    """, unsafe_allow_html=True)

    # ✅ تم إزالة الاحصائيات الثابتة

    col1, col2 = st.columns(2, gap="large")
    with col1:
        st.markdown("""
        <div class="glass-card" style="text-align:center;padding:2rem;">
            <div style="font-size:3rem;">📄</div>
            <h3 style="font-family:'Syne',sans-serif;margin:0.5rem 0;">Upload Your CV</h3>
            <p style="color:#8888a0;font-size:0.9rem;">AI extracts your skills, detects your level automatically, and maps you to the right career track.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Upload CV →", use_container_width=True):
            st.session_state.stage = "cv"
            st.rerun()

    with col2:
        st.markdown("""
        <div class="glass-card" style="text-align:center;padding:2rem;">
            <div style="font-size:3rem;">🧠</div>
            <h3 style="font-family:'Syne',sans-serif;margin:0.5rem 0;">Take the Quiz</h3>
            <p style="color:#8888a0;font-size:0.9rem;">Answer 5 questions per track. The system auto-detects your level — no self-selection needed.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Start Quiz →", use_container_width=True):
            st.session_state.stage = "quiz_track_selection"
            st.rerun()

# ============================================
# QUIZ TRACK SELECTION
# ============================================
elif st.session_state.stage == "quiz_track_selection":
    st.markdown('<div style="text-align:center;padding:2rem 0 1rem;"><h2 style="font-family:Syne,sans-serif;">Choose Your Career Track</h2><p style="color:#8888a0;">The quiz will be tailored to your chosen field</p></div>', unsafe_allow_html=True)

    tracks = get_all_track_names()
    icons = {"Data Science": "📊", "Web Development": "🌐", "Cybersecurity": "🔐", "Mobile Development": "📱", "Artificial Intelligence": "🤖"}

    cols = st.columns(len(tracks))
    for i, (col, track) in enumerate(zip(cols, tracks)):
        with col:
            st.markdown(f"""
            <div class="glass-card" style="text-align:center;padding:1.5rem 1rem;cursor:pointer;">
                <div style="font-size:2rem;">{icons.get(track, "🎯")}</div>
                <div style="font-family:'Syne',sans-serif;font-weight:700;font-size:0.9rem;margin-top:0.5rem;">{track}</div>
            </div>
            """, unsafe_allow_html=True)
            if st.button(f"Select", key=f"tr_{i}", use_container_width=True):
                st.session_state.quiz_track = track
                st.session_state.quiz_answers = {}
                st.session_state.quiz_submitted = False
                st.session_state.current_quiz_questions = get_random_quiz_questions(track)
                st.session_state.stage = "quiz_questions"
                st.rerun()

    if st.button("← Back to Home"):
        st.session_state.stage = "landing"
        st.rerun()

# ============================================
# QUIZ QUESTIONS
# ============================================
elif st.session_state.stage == "quiz_questions":
    track = st.session_state.quiz_track or "Web Development"
    questions = st.session_state.current_quiz_questions or get_random_quiz_questions(track)

    st.markdown(f'<div style="padding:1.5rem 0 1rem;"><h2 style="font-family:Syne,sans-serif;">🧠 {track} Knowledge Check</h2><p style="color:#8888a0;">5 questions — be honest! The system will auto-detect your level from your answers.</p></div>', unsafe_allow_html=True)

    answers = {}
    for i, q in enumerate(questions):
        st.markdown(f"""
        <div class="glass-card" style="margin-bottom:0.5rem;">
            <div style="color:#8888a0;font-size:0.75rem;text-transform:uppercase;letter-spacing:0.08em;font-weight:600;">Question {i+1} of {len(questions)}</div>
            <div style="font-family:'Syne',sans-serif;font-size:1.05rem;font-weight:600;margin-top:0.4rem;">{q['question']}</div>
        </div>
        """, unsafe_allow_html=True)
        answer = st.radio("", q["options"], key=f"q_{i}", index=None, label_visibility="collapsed")
        if answer:
            answers[i] = answer
        st.markdown("<br>", unsafe_allow_html=True)

    col1, col2 = st.columns([1, 2])
    with col1:
        if st.button("← Back"):
            st.session_state.stage = "quiz_track_selection"
            st.rerun()
    with col2:
        if st.button("Submit & Get My Results →", use_container_width=True):
            if len(answers) == len(questions):
                correct = sum(1 for i, ans in answers.items() if ans == questions[i]["correct"])
                score_pct = (correct / len(questions)) * 100
                level = "advanced" if score_pct >= 85 else ("intermediate" if score_pct >= 55 else "beginner")
                st.session_state.quiz_score = score_pct
                st.session_state.quiz_level = level
                st.session_state.quiz_submitted = True
                st.session_state.stage = "quiz_results"
                st.rerun()
            else:
                st.warning(f"Please answer all {len(questions)} questions.")

# ============================================
# QUIZ RESULTS
# ============================================
elif st.session_state.stage == "quiz_results":
    track = st.session_state.quiz_track or "Web Development"
    score = st.session_state.quiz_score
    level = st.session_state.quiz_level

    level_msg = {"beginner": "You're at the start of your journey — perfect place to build a strong foundation!", "intermediate": "Solid fundamentals! Time to level up to professional grade.", "advanced": "Impressive! You're ready for senior-level challenges and real-world projects."}
    level_color = {"beginner": "#43e97b", "intermediate": "#ffa500", "advanced": "#ff6584"}

    st.markdown(f"""
    <div style="text-align:center;padding:2rem 0 1.5rem;">
        <h2 style="font-family:'Syne',sans-serif;">Assessment Complete</h2>
        <div style="font-size:4rem;font-family:'Syne',sans-serif;font-weight:800;color:{level_color.get(level,'#6c63ff')};">{score:.0f}%</div>
        <div style="margin:0.5rem 0;">{type_badge(level)}</div>
        <p style="color:#8888a0;max-width:460px;margin:0.75rem auto 0;font-size:0.95rem;">{level_msg.get(level,'')}</p>
        <p style="color:#6c63ff;font-size:0.8rem;margin-top:0.5rem;">⚡ Level auto-detected based on your answers — no guessing needed</p>
    </div>
    """, unsafe_allow_html=True)

    st.divider()
    st.markdown("### ✏️ Confirm Your Profile")
    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("Your Name", "Learner")
        tracks = get_all_track_names()
        selected_track = st.selectbox("Career Track", tracks, index=tracks.index(track) if track in tracks else 0)
    with col2:
        st.markdown(f"""
        <div class="glass-card">
            <div style="color:#8888a0;font-size:0.8rem;">Detected Level</div>
            <div style="font-family:'Syne',sans-serif;font-size:1.5rem;font-weight:800;color:{level_color.get(level,'#6c63ff')};margin:0.3rem 0;">{level.capitalize()}</div>
            <div style="color:#8888a0;font-size:0.8rem;">Detected from quiz performance — not self-reported</div>
        </div>
        """, unsafe_allow_html=True)

    if st.button("🚀 Build My Personalized Roadmap →", use_container_width=True):
        roadmap = build_dynamic_roadmap(selected_track, level, [])
        result = {
            "user_data": {"name": name, "level": level, "track": selected_track, "recommended_track": selected_track, "skills": [], "xp": 0},
            "roadmap": roadmap
        }
        st.session_state.result = result
        st.session_state.user_profile = result["user_data"]
        st.session_state.phase_completions = {}
        st.session_state.stage = "dashboard"
        st.rerun()

# ============================================
# CV UPLOAD
# ============================================
elif st.session_state.stage == "cv":
    st.markdown('<div style="padding:2rem 0 1rem;"><h2 style="font-family:Syne,sans-serif;">📄 Upload Your CV</h2><p style="color:#8888a0;">AI will extract your skills, detect your track and level automatically.</p></div>', unsafe_allow_html=True)

    uploaded_file = st.file_uploader("Upload PDF or DOCX file", type=["pdf", "docx"])

    if uploaded_file:
        if st.button("🤖 Analyze with AI →", use_container_width=True):
            with st.spinner("Analyzing your CV..."):
                with tempfile.NamedTemporaryFile(delete=False, suffix=f".{uploaded_file.name.split('.')[-1]}") as tmp:
                    tmp.write(uploaded_file.read())
                    tmp_path = tmp.name

                genai_analysis = None
                try:
                    cv_text = read_cv(tmp_path)
                    genai_analysis = analyze_cv_with_genai(cv_text)
                    detected_track = genai_analysis.get("recommended_track", "Web Development")
                    detected_level = genai_analysis.get("level", "beginner")
                    detected_skills = genai_analysis.get("skills", [])

                    # ✅ Show real GenAI-powered analysis
                    st.success("Powered by Generative AI — Live analysis via LLM")
                    st.markdown("### 🤖 AI-Powered CV Analysis")
                    st.markdown(f"**🎯 Recommended Track:** {detected_track}")
                    st.markdown(f"*{genai_analysis.get('track_reasoning', '')}*")
                    st.markdown(f"**📈 Level:** {detected_level.capitalize()}")
                    st.markdown(f"*{genai_analysis.get('level_reasoning', '')}*")

                    strengths = genai_analysis.get("strengths", [])
                    gaps = genai_analysis.get("gaps", [])
                    if strengths:
                        st.markdown("**💪 Strengths:** " + ", ".join(strengths))
                    if gaps:
                        st.markdown("**🎯 Growth Areas:** " + ", ".join(gaps))

                    time.sleep(2)

                except Exception as e:
                    st.warning(f"AI analysis unavailable, using standard analysis: {e}")
                    cv_data = analyze_cv(tmp_path)
                    detected_track = cv_data.get("recommended_track", "Web Development")
                    detected_level = cv_data.get("level", "beginner")
                    detected_skills = cv_data.get("skills", [])

                # ✅ Generate a personalized roadmap with GenAI when possible
                if genai_analysis:
                    try:
                        roadmap = generate_ai_roadmap(genai_analysis)
                        for i, phase in enumerate(roadmap):
                            phase.setdefault("completed", False)
                            phase.setdefault("locked", i > 0)
                            phase.setdefault("level", detected_level)
                            phase.setdefault("test_cases", [{"input": "test", "expected": "output"}])
                            phase.setdefault("expected_concepts", ["function", "return"])
                    except Exception as e:
                        st.warning(f"AI roadmap generation failed, using standard roadmap: {e}")
                        roadmap = build_dynamic_roadmap(detected_track, detected_level, detected_skills)
                else:
                    roadmap = build_dynamic_roadmap(detected_track, detected_level, detected_skills)

                result = {
                    "user_data": {"name": uploaded_file.name.rsplit(".", 1)[0], "level": detected_level, "track": detected_track, "recommended_track": detected_track, "skills": detected_skills, "xp": 0, "genai_powered": bool(genai_analysis)},
                    "roadmap": roadmap
                }
                    
                st.session_state.result = result
                st.session_state.user_profile = result["user_data"]
                st.session_state.phase_completions = {}
                st.session_state.stage = "dashboard"
                st.rerun()

    if st.button("← Back"):
        st.session_state.stage = "landing"
        st.rerun()

# ============================================
# DASHBOARD
# ============================================
elif st.session_state.stage == "dashboard":
    if not st.session_state.result or not st.session_state.user_profile:
        st.warning("No data found. Please complete your assessment first.")
        if st.button("← Go Back"):
            st.session_state.stage = "landing"
            st.rerun()
        st.stop()

    result = st.session_state.result
    user_data = st.session_state.user_profile
    roadmap = result.get("roadmap", [])
    track = user_data.get("recommended_track", "Web Development")
    level = user_data.get("level", "beginner")

    # Sync completions
    for phase in roadmap:
        ps = st.session_state.phase_completions.get(phase["phase"], {})
        if ps.get("submitted"):
            phase["completed"] = True

    total_phases = len(roadmap)
    completed_phases = sum(1 for p in roadmap if p.get("completed", False))
    progress_pct = (completed_phases / total_phases * 100) if total_phases > 0 else 0
    if user_data.get("genai_powered"):
        st.success("✨ This roadmap was generated live by Generative AI based on your unique CV analysis")

    # Header

    # Header
    st.markdown(f"""
    <div style="padding:1.5rem 0 0.5rem;display:flex;align-items:center;gap:1rem;flex-wrap:wrap;">
        <div>
            <p style="color:#8888a0;font-size:0.8rem;margin:0;text-transform:uppercase;letter-spacing:0.08em;">Dashboard</p>
            <h2 style="font-family:'Syne',sans-serif;margin:0.2rem 0 0;">{user_data.get("name","Learner")}'s Career Path</h2>
        </div>
        <div style="margin-left:auto;">{type_badge(level)}</div>
    </div>
    """, unsafe_allow_html=True)

    # ✅ 4 TABS ONLY (removed AI Insights)
    tab1, tab2, tab3, tab4 = st.tabs(["🗺️ Roadmap", "📊 Analytics", "💼 Jobs & News", "👤 Profile"])

    # ==================== TAB 1: ROADMAP ====================
    with tab1:
        c1, c2, c3, c4 = st.columns(4)
        for col, (val, lbl) in zip([c1, c2, c3, c4], [(total_phases, "Total Phases"), (completed_phases, "Completed"), (f"{progress_pct:.0f}%", "Progress"), (user_data.get("xp", 0), "XP Earned")]):
            col.markdown(f'<div class="stat-card"><div class="stat-value">{val}</div><div class="stat-label">{lbl}</div></div>', unsafe_allow_html=True)

        # Progress bar
        st.markdown(f"""
        <div style="background:rgba(255,255,255,0.05);border-radius:100px;height:10px;margin:1.5rem 0 2rem;overflow:hidden;">
            <div style="width:{progress_pct}%;height:100%;background:linear-gradient(90deg,#6c63ff,#ff6584);border-radius:100px;transition:width 1s;"></div>
        </div>
        """, unsafe_allow_html=True)

        for i, phase in enumerate(roadmap):
            phase_num = phase["phase"]
            skill = phase["skill"]
            is_completed = phase.get("completed", False)
            is_locked = phase.get("locked", False)

            if i > 0 and roadmap[i-1].get("completed", False) and is_locked:
                phase["locked"] = False
                is_locked = False

            icon = "✅" if is_completed else ("🔒" if is_locked else "▶️")
            css = "phase-done" if is_completed else ("phase-locked" if is_locked else "phase-active")

            st.markdown(f"""
            <div class="phase-card {css}">
                <div style="display:flex;align-items:center;gap:0.75rem;flex-wrap:wrap;">
                    <span style="font-size:1.3rem;">{icon}</span>
                    <div style="flex:1;">
                        <div style="font-family:'Syne',sans-serif;font-weight:700;">Phase {phase_num}: {skill}</div>
                        <div style="color:#8888a0;font-size:0.82rem;margin-top:2px;">{phase.get("description","")}</div>
                    </div>
                    <span class="level-badge level-{phase.get('level','beginner')}">{phase.get('level','beginner')}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

            if not is_locked:
                with st.expander(f"📚 Resources & Project for {skill}"):
                    resources = get_course_resources(skill, phase.get("resources"))

                    st.markdown("#### 📖 Learning Resources")
                    for r in resources.get("sources", []):
                        rtype = r.get("type", "course")
                        badge_class = f"res-{rtype}"
                        st.markdown(f"""
                        <div class="resource-row">
                            <span class="res-type-badge {badge_class}">{rtype}</span>
                            <a href="{r['url']}" target="_blank" style="color:#a89fff;text-decoration:none;flex:1;">{r['name']}</a>
                        </div>
                        """, unsafe_allow_html=True)

                    st.markdown(f"<br>**🛠️ Project Challenge:** {resources.get('project','Build a project')}", unsafe_allow_html=True)

                    st.markdown("#### ✅ Task Checklist")
                    tasks = resources.get("tasks", [])
                    ps = st.session_state.phase_completions.get(phase_num, {"tasks_done": set(), "submitted": False, "attempts": 0})
                    tasks_done = set(ps.get("tasks_done", []))

                    for ti, task in enumerate(tasks):
                        checked = st.checkbox(task, value=ti in tasks_done, key=f"task_{phase_num}_{ti}", disabled=is_completed)
                        if checked:
                            tasks_done.add(ti)
                        else:
                            tasks_done.discard(ti)

                    st.markdown("---")
                    st.markdown("**📤 Submit Your Project**")
                    project_code = st.text_area("Paste your project code or GitHub link:", key=f"project_{phase_num}", height=130, disabled=is_completed)

                    if not is_completed:
                        if st.button(f"🚀 Submit Phase {phase_num}", key=f"submit_{phase_num}"):
                            if len(tasks_done) == len(tasks):
                                if project_code:
                                    validator = st.session_state.code_validator
                                    validation = validator.validate(
                                        project_code, 
                                        phase.get("test_cases", []), 
                                        phase.get("expected_concepts", ["function", "return"])
                                    )
                                    code_score = validation["score"]
                                    
                                    bonus_xp = 100
                                    decision = "continue"
                                    reason = ""
                                    
                                    if st.session_state.level_assessor and st.session_state.level_assessor.model:
                                        try:
                                            level_result = st.session_state.level_assessor.decide_next_action({
                                                "code_quality_score": code_score,
                                                "quiz_score": 70,
                                                "num_of_prev_attempts": ps.get("attempts", 0),
                                                "phase_number": phase_num,
                                                "active_days": 30,
                                                "weekly_logins": 3,
                                                "total_clicks": 500,
                                                "avg_clicks_per_day": 15,
                                                "has_activity": 1,
                                                "days_taken": 40,
                                                "time_ratio": 0.3,
                                                "on_time": 1,
                                                "engagement_score": 50,
                                                "activity_x_score": 60,
                                                "assessments_count": 5,
                                                "on_time_high_score": 0,
                                                "studied_credits": 60,
                                                "age_encoded": 0,
                                                "education_encoded": 2,
                                                "gender_encoded": 1,
                                                "disability_encoded": 0,
                                            })
                                            decision = level_result["decision"]
                                            reason = level_result.get("reason", "")
                                            bonus_xp = level_result.get("bonus_xp", 100)
                                        except Exception as e:
                                            print(f"Level assessor error: {e}")
                                            if code_score >= 85:
                                                decision = "advance"
                                                reason = "Excellent! Ready for next phase."
                                            elif code_score >= 60:
                                                decision = "continue"
                                                reason = "Good work! Keep going."
                                            else:
                                                decision = "retry"
                                                reason = "Needs improvement. Review and try again."
                                    else:
                                        if code_score >= 85:
                                            decision = "advance"
                                            reason = "Excellent code quality!"
                                        elif code_score >= 60:
                                            decision = "continue"
                                            reason = "Good work! Keep going."
                                        else:
                                            decision = "retry"
                                            reason = "Code needs improvement. Review the concepts."
                                    
                                    if decision == "advance" or (decision == "continue" and code_score >= 60):
                                        st.session_state.phase_completions[phase_num] = {"tasks_done": tasks_done, "submitted": True, "grade": validation, "attempts": ps.get("attempts", 0)}
                                        user_data["xp"] = user_data.get("xp", 0) + bonus_xp
                                        if decision == "advance":
                                            user_data["xp"] += 50
                                            st.balloons()
                                        st.session_state.user_profile = user_data
                                        st.success(f"🎉 Phase {phase_num} passed! Score: {code_score}/100")
                                        st.info(f"💡 {reason}")
                                        if validation.get("suggestions"):
                                            for sug in validation["suggestions"][:2]:
                                                st.info(f"📝 {sug}")
                                        st.rerun()
                                    else:
                                        new_attempts = ps.get("attempts", 0) + 1
                                        st.session_state.phase_completions[phase_num] = {"tasks_done": tasks_done, "submitted": False, "grade": validation, "attempts": new_attempts}
                                        st.error(f"❌ Phase {phase_num} needs improvement. Score: {code_score}/100")
                                        st.warning(f"💡 {reason}")
                                        if validation.get("errors"):
                                            for err in validation["errors"][:2]:
                                                st.error(f"Error: {err}")
                                        if decision == "provide_alternative":
                                            st.info("🔄 Try different learning resources or approach the problem from a different angle.")
                                else:
                                    st.warning("Please add your project code or GitHub link.")
                            else:
                                st.warning(f"Complete all {len(tasks) - len(tasks_done)} remaining tasks first.")
                    else:
                        grade = st.session_state.phase_completions.get(phase_num, {}).get("grade", {})
                        if grade:
                            st.success(f"✅ Phase completed with {grade.get('score',0)}/100")

        st.markdown("---")
        if st.button("➕ Add Custom Phase"):
            st.session_state.edit_mode = True

        if st.session_state.get("edit_mode", False):
            with st.form("custom_phase_form"):
                st.subheader("Add a Custom Learning Phase")
                custom_skill = st.text_input("Skill / Topic Name")
                custom_desc = st.text_area("What will you build or learn?")
                custom_level = st.selectbox("Difficulty", ["beginner", "intermediate", "advanced"])
                if st.form_submit_button("➕ Add Phase"):
                    roadmap.append({"phase": len(roadmap) + 1, "skill": custom_skill, "description": custom_desc, "completed": False, "locked": True, "level": custom_level})
                    st.session_state.result["roadmap"] = roadmap
                    st.session_state.edit_mode = False
                    st.rerun()

    # ==================== TAB 2: ANALYTICS ====================
    with tab2:
        st.markdown("<h3 style='font-family:Syne,sans-serif;'>📊 Progress Analytics</h3>", unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            fig_donut = go.Figure(data=[go.Pie(
                labels=["Completed", "Remaining"],
                values=[completed_phases, max(0, total_phases - completed_phases)],
                hole=0.55,
                marker_colors=["#43e97b", "#1c1c28"],
                textfont=dict(color="white")
            )])
            fig_donut.update_layout(
                title="Phase Completion", plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#8888a0"), height=320, margin=dict(l=0, r=0, t=40, b=0),
                showlegend=True, legend=dict(font=dict(color="#8888a0"))
            )
            st.plotly_chart(fig_donut, use_container_width=True)

        with col2:
            diff_counts = {}
            for p in roadmap:
                d = p.get("level", "beginner")
                diff_counts[d] = diff_counts.get(d, 0) + 1

            fig_bar = go.Figure(data=[go.Bar(
                x=list(diff_counts.keys()),
                y=list(diff_counts.values()),
                marker_color=["#43e97b", "#ffa500", "#ff6584"][:len(diff_counts)],
                text=list(diff_counts.values()),
                textposition="auto"
            )])
            fig_bar.update_layout(
                title="Phases by Difficulty", plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#8888a0"), height=320, margin=dict(l=0, r=0, t=40, b=0),
                yaxis=dict(gridcolor="rgba(255,255,255,0.05)")
            )
            st.plotly_chart(fig_bar, use_container_width=True)

        # Skill tags
        st.markdown("#### 🎯 Your Current Skills")
        skills = user_data.get("skills", [])
        if skills:
            pills = " ".join([f'<span class="skill-pill">{s}</span>' for s in skills])
            st.markdown(f'<div style="margin:0.5rem 0;">{pills}</div>', unsafe_allow_html=True)
        else:
            st.markdown('<p style="color:#8888a0;">Complete phases to earn skills</p>', unsafe_allow_html=True)

        # XP chart
        st.markdown("#### ⭐ XP Progress")
        xp = user_data.get("xp", 0)
        xp_simulate = [max(0, xp - 400), max(0, xp - 250), max(0, xp - 100), xp]
        fig_xp = go.Figure()
        fig_xp.add_trace(go.Scatter(
            x=["Start", "-2 Sessions", "Last Session", "Now"],
            y=xp_simulate, mode="lines+markers",
            line=dict(color="#43e97b", width=3),
            marker=dict(size=10, color="#6c63ff"),
            fill="tozeroy", fillcolor="rgba(67,233,123,0.08)"
        ))
        fig_xp.update_layout(
            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#8888a0"), height=280, margin=dict(l=0, r=0, t=10, b=0),
            yaxis=dict(gridcolor="rgba(255,255,255,0.05)"),
        )
        st.plotly_chart(fig_xp, use_container_width=True)

    # ==================== TAB 3: JOBS & NEWS ====================
    with tab3:
        st.markdown("<h3 style='font-family:Syne,sans-serif;'>💼 Live Jobs & Market News</h3>", unsafe_allow_html=True)

        sub1, sub2 = st.tabs(["🔥 Job Opportunities", "📰 Market News"])

        with sub1:
            jobs = live_engine.get_live_jobs(track)
            st.markdown(f"<p style='color:#8888a0;font-size:0.85rem;'>Showing top {track} roles — updated regularly</p>", unsafe_allow_html=True)
            for job in jobs:
                if job.get("title", "").startswith("⚠️"):
                    st.warning(job["title"])
                else:
                    st.markdown(f"""
                    <div class="job-card">
                        <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:0.5rem;">
                            <div>
                                <div class="job-title">{job['title']}</div>
                                <div class="job-company">{job['company']}</div>
                                <div class="job-meta">📍 {job['location']} &nbsp;|&nbsp; 💰 {job['salary']}</div>
                            </div>
                            <div style="text-align:right;">
                                <span class="match-high">{job.get('match', 85)}% Match</span>
                            </div>
                        </div>
                        <div style="margin-top:0.75rem;display:flex;flex-wrap:wrap;gap:0.3rem;">
                            {''.join([f"<span class='skill-pill'>{s}</span>" for s in job.get('skills', [])])}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    st.markdown(f"[🔗 Apply Now]({job['apply_url']})", unsafe_allow_html=True)

        with sub2:
            with st.spinner("Fetching latest news..."):
                news = live_engine.get_track_news(track)

            st.markdown(f"<p style='color:#8888a0;font-size:0.85rem;'>Latest in {track} — pulling from live sources</p>", unsafe_allow_html=True)
            for item in news:
                if item.get("title", "").startswith("⚠️"):
                    st.warning(item["title"])
                else:
                    st.markdown(f"""
                    <div class="news-card">
                        <div class="news-source">{item.get('source','News')}</div>
                        <div class="news-title">{item.get('title','')}</div>
                        <div class="news-date">{item.get('date','')}</div>
                        <a href="{item.get('url','#')}" target="_blank" style="color:#6c63ff;">Read more →</a>
                    </div>
                    """, unsafe_allow_html=True)

        st.divider()
        st.markdown("### 🎤 Interview Prep & CV Tips")
        tips_tab1, tips_tab2 = st.tabs(["💬 Interview Tips", "📄 CV / Resume Tips"])

        with tips_tab1:
            interview_tips = [

                {"tip": "Practice 30 min daily on LeetCode (Easy→Medium progression)", "link": "https://leetcode.com", "link_text": "LeetCode"},
                {"tip": "Do mock interviews on Pramp — free peer-to-peer practice sessions", "link": "https://pramp.com", "link_text": "Pramp"},
                {"tip": "Use STAR method for behavioral questions (Situation, Task, Action, Result)", "link": "https://www.google.com/search?q=STAR+method+interview+technique", "link_text": "STAR Method Guide"},
                {"tip": "Watch system design walkthroughs for senior-level prep", "link": "https://www.youtube.com/results?search_query=system+design+interview", "link_text": "System Design Videos"},
                {"tip": "Review top company-specific interview prep threads on Glassdoor", "link": "https://www.glassdoor.com/Interview/index.htm", "link_text": "Glassdoor Interview Reviews"},
                {"tip": "Follow tech hiring managers on LinkedIn — they share real insights", "link": "https://www.linkedin.com/search/results/people/?keywords=tech%20hiring%20manager", "link_text": "LinkedIn Search"},
                {"tip": "Study company engineering blogs before your interview", "link": "https://github.com/kilimchoi/engineering-blogs", "link_text": "Engineering Blogs List on GitHub"},
            ]
                
            for t in interview_tips:
                st.markdown(f"""
                <div class="tip-card">
                    <div style="display:flex;justify-content:space-between;align-items:center;gap:1rem;flex-wrap:wrap;">
                        <div style="font-size:0.93rem;flex:1;">✅ {t['tip']}</div>
                        <a href="{t['link']}" target="_blank" style="color:#6c63ff;font-size:0.8rem;white-space:nowrap;text-decoration:none;">→ {t['link_text']}</a>
                    </div>
                </div>
                """, unsafe_allow_html=True)

        with tips_tab2:
            cv_tips = [

                {"tip": "Keep your CV to 1 page if under 5 years experience — recruiters scan in 6 seconds", "link": "https://www.jobscan.co/blog/one-page-resume/", "link_text": "One-Page Resume Guide"},
                {"tip": "Use ATS-friendly format: simple layouts, no tables or graphics in header", "link": "https://www.jobscan.co/", "link_text": "Jobscan ATS Checker"},
                {"tip": "Quantify everything: 'improved performance by 40%' beats 'improved performance'", "link": "https://resumeworded.com/", "link_text": "Resume Worded"},
                {"tip": "Add a GitHub profile link with pinned repos showing your best projects", "link": "https://docs.github.com/en/account-and-profile/setting-up-and-managing-your-github-profile", "link_text": "GitHub Profile Guide"},
                {"tip": "Tailor keywords per job — mirror the job description's language for ATS", "link": "https://www.jobscan.co/blog/resume-keywords/", "link_text": "Keyword Strategy Guide"},
                {"tip": "Put your most relevant experience/projects first — not necessarily most recent", "link": "https://enhancv.com/blog/functional-resume/", "link_text": "Enhancv Resume Tips"},
                {"tip": "Use a clean template — Novoresume, Overleaf LaTeX, or Google Docs Serif template", "link": "https://www.overleaf.com/gallery/tagged/cv", "link_text": "Overleaf CV Templates"},
            ]
            for t in cv_tips:
                st.markdown(f"""
                <div class="tip-card">
                    <div style="display:flex;justify-content:space-between;align-items:center;gap:1rem;flex-wrap:wrap;">
                        <div style="font-size:0.93rem;flex:1;">📌 {t['tip']}</div>
                        <a href="{t['link']}" target="_blank" style="color:#6c63ff;font-size:0.8rem;white-space:nowrap;text-decoration:none;">→ {t['link_text']}</a>
                    </div>
                </div>
                """, unsafe_allow_html=True)

    # ==================== TAB 4: PROFILE ====================
    with tab4:
        st.markdown("<h3 style='font-family:Syne,sans-serif;'>👤 Your Profile</h3>", unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("#### Edit Profile")
            name = st.text_input("Full Name", value=user_data.get("name", "Learner"))
            tracks = get_all_track_names()
            new_track = st.selectbox("Career Track", tracks, index=tracks.index(track) if track in tracks else 0)
            st.markdown(f"""
            <div class="glass-card" style="margin-top:0.5rem;">
                <div style="color:#8888a0;font-size:0.75rem;text-transform:uppercase;letter-spacing:0.08em;">Auto-Detected Level</div>
                <div style="font-family:'Syne',sans-serif;font-size:1.3rem;font-weight:800;margin:0.4rem 0;">{level.capitalize()}</div>
                <div style="color:#8888a0;font-size:0.8rem;">Detected from quiz/CV — not self-selected</div>
            </div>
            """, unsafe_allow_html=True)

            if st.button("💾 Save Profile"):
                user_data["name"] = name
                user_data["recommended_track"] = new_track
                user_data["track"] = new_track
                st.session_state.user_profile = user_data
                new_roadmap = build_dynamic_roadmap(new_track, level, user_data.get("skills", []))
                st.session_state.result["roadmap"] = new_roadmap
                st.success("Profile updated and roadmap rebuilt!")
                st.rerun()

        with col2:
            st.markdown("#### Stats")
            st.markdown(f'<div class="glass-card" style="padding:0.8rem 1rem;display:flex;justify-content:space-between;"><span style="color:#8888a0;">⭐ XP</span><span style="font-weight:700;">{user_data.get("xp", 0)}</span></div>', unsafe_allow_html=True)
            st.markdown(f'<div class="glass-card" style="padding:0.8rem 1rem;display:flex;justify-content:space-between;"><span style="color:#8888a0;">✅ Phases Done</span><span style="font-weight:700;">{completed_phases}/{total_phases}</span></div>', unsafe_allow_html=True)
            st.markdown(f'<div class="glass-card" style="padding:0.8rem 1rem;display:flex;justify-content:space-between;"><span style="color:#8888a0;">📈 Progress</span><span style="font-weight:700;">{progress_pct:.0f}%</span></div>', unsafe_allow_html=True)

        st.markdown("#### 🎯 Your Skills")
        skills = user_data.get("skills", [])
        if skills:
            pills = " ".join([f'<span class="skill-pill">{s}</span>' for s in skills])
            st.markdown(f'<div style="margin:0.5rem 0 1rem;">{pills}</div>', unsafe_allow_html=True)
        else:
            st.markdown('<p style="color:#8888a0;">Complete phases to add skills to your profile</p>', unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("#### 📥 Export Your Progress Report")
        if st.button("📊 Download Progress Report (JSON)"):
            report = {
                "user": user_data,
                "progress_pct": round(progress_pct, 1),
                "completed_phases": completed_phases,
                "total_phases": total_phases,
                "generated_at": datetime.now().isoformat(),
            }
            st.download_button(
                "⬇️ Download JSON",
                data=json.dumps(report, indent=2),
                file_name=f"massar_report_{datetime.now().strftime('%Y%m%d')}.json",
                mime="application/json"
            )