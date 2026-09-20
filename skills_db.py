# ============================================================
# skills_db.py – Massar AI Unified Skills System
# ============================================================

# ────────────────────────────────────────────────────────────
# ALL SKILLS (Unified Naming Standard)
# ────────────────────────────────────────────────────────────

ALL_SKILLS = [

    # Soft Skills
    "Communication", "Teamwork", "Time Management",
    "Critical Thinking", "Self Learning", "Presentation Skills",
    "Problem Solving", "Adaptability", "Leadership",
    "Attention to Detail", "Creativity", "Work Ethic",

    # Fundamentals
    "Python", "Git", "Linux Basics",
    "Math & Statistics", "Data Structures", "Algorithms",
    "OOP", "Clean Code", "Debugging",

    # Data Science / AI
    "SQL", "Pandas", "NumPy", "Data Visualization",
    "Machine Learning", "Deep Learning", "NLP",
    "Feature Engineering", "Model Evaluation",
    "TensorFlow", "Scikit-learn", "Keras",
    "Data Cleaning", "Statistics", "Power BI",
    "Big Data Basics", "MLOps Basics",

    # Web Development
    "HTML", "CSS", "JavaScript", "TypeScript",
    "React", "Node.js", "REST APIs", "Databases",
    "Docker", "System Design", "GraphQL",
    "Testing", "Redis", "CI/CD",
    "Responsive Design", "Web Security Basics",

    # Cybersecurity
    "Networking Basics", "OS Security", "Cryptography",
    "Ethical Hacking", "Penetration Testing",
    "Incident Response", "SIEM Tools", "Malware Analysis",
    "Cloud Security", "Forensics", "Vulnerability Assessment",
    "Security Compliance", "Firewall Management",

    # Mobile Development
    "Dart", "Flutter", "Mobile UI/UX",
    "State Management", "Firebase",
    "REST APIs Mobile", "App Publishing",
    "Testing Mobile", "CI/CD Mobile",
    "Push Notifications", "Offline Storage",
]

# ────────────────────────────────────────────────────────────
# CAREER TRACKS with PHASES (for roadmap)
# ────────────────────────────────────────────────────────────

TRACKS_WITH_PHASES = {
    "Data Science": {
        "phases": [
            {"phase": 1, "skill": "Python", "prerequisites": [], "difficulty": "beginner", "estimated_weeks": 4},
            {"phase": 2, "skill": "SQL", "prerequisites": ["Python"], "difficulty": "beginner", "estimated_weeks": 2},
            {"phase": 3, "skill": "Pandas", "prerequisites": ["Python"], "difficulty": "intermediate", "estimated_weeks": 2},
            {"phase": 4, "skill": "NumPy", "prerequisites": ["Python"], "difficulty": "intermediate", "estimated_weeks": 1},
            {"phase": 5, "skill": "Data Visualization", "prerequisites": ["Pandas"], "difficulty": "intermediate", "estimated_weeks": 2},
            {"phase": 6, "skill": "Statistics", "prerequisites": ["Python"], "difficulty": "intermediate", "estimated_weeks": 3},
            {"phase": 7, "skill": "Machine Learning", "prerequisites": ["Python", "Statistics", "Pandas"], "difficulty": "advanced", "estimated_weeks": 4},
        ]
    },
    "Web Development": {
        "phases": [
            {"phase": 1, "skill": "HTML", "prerequisites": [], "difficulty": "beginner", "estimated_weeks": 1},
            {"phase": 2, "skill": "CSS", "prerequisites": ["HTML"], "difficulty": "beginner", "estimated_weeks": 2},
            {"phase": 3, "skill": "JavaScript", "prerequisites": ["HTML", "CSS"], "difficulty": "beginner", "estimated_weeks": 4},
            {"phase": 4, "skill": "React", "prerequisites": ["JavaScript"], "difficulty": "intermediate", "estimated_weeks": 3},
            {"phase": 5, "skill": "Node.js", "prerequisites": ["JavaScript"], "difficulty": "intermediate", "estimated_weeks": 3},
            {"phase": 6, "skill": "REST APIs", "prerequisites": ["Node.js"], "difficulty": "intermediate", "estimated_weeks": 2},
            {"phase": 7, "skill": "Git", "prerequisites": [], "difficulty": "beginner", "estimated_weeks": 1},
        ]
    },
    "Cybersecurity": {
        "phases": [
            {"phase": 1, "skill": "Networking Basics", "prerequisites": [], "difficulty": "beginner", "estimated_weeks": 3},
            {"phase": 2, "skill": "Linux Basics", "prerequisites": [], "difficulty": "beginner", "estimated_weeks": 2},
            {"phase": 3, "skill": "OS Security", "prerequisites": ["Linux Basics"], "difficulty": "intermediate", "estimated_weeks": 2},
            {"phase": 4, "skill": "Cryptography", "prerequisites": ["Networking Basics"], "difficulty": "intermediate", "estimated_weeks": 2},
            {"phase": 5, "skill": "Ethical Hacking", "prerequisites": ["Networking Basics", "Linux Basics"], "difficulty": "advanced", "estimated_weeks": 3},
        ]
    },
    "Mobile Development": {
        "phases": [
            {"phase": 1, "skill": "Dart", "prerequisites": [], "difficulty": "beginner", "estimated_weeks": 2},
            {"phase": 2, "skill": "Flutter", "prerequisites": ["Dart"], "difficulty": "beginner", "estimated_weeks": 3},
            {"phase": 3, "skill": "Mobile UI/UX", "prerequisites": ["Flutter"], "difficulty": "intermediate", "estimated_weeks": 2},
            {"phase": 4, "skill": "State Management", "prerequisites": ["Flutter"], "difficulty": "intermediate", "estimated_weeks": 2},
            {"phase": 5, "skill": "Firebase", "prerequisites": ["Flutter"], "difficulty": "intermediate", "estimated_weeks": 2},
        ]
    },
    "Artificial Intelligence": {
        "phases": [
            {"phase": 1, "skill": "Python", "prerequisites": [], "difficulty": "beginner", "estimated_weeks": 4},
            {"phase": 2, "skill": "Statistics", "prerequisites": ["Python"], "difficulty": "intermediate", "estimated_weeks": 3},
            {"phase": 3, "skill": "Machine Learning", "prerequisites": ["Python", "Statistics"], "difficulty": "advanced", "estimated_weeks": 4},
            {"phase": 4, "skill": "Deep Learning", "prerequisites": ["Machine Learning"], "difficulty": "advanced", "estimated_weeks": 4},
        ]
    }
}

# Simple TRACKS for compatibility
TRACKS = {
    track: [phase["skill"] for phase in data["phases"]]
    for track, data in TRACKS_WITH_PHASES.items()
}

# ────────────────────────────────────────────────────────────
# INDEXING
# ────────────────────────────────────────────────────────────

SKILL_INDEX = {skill: i for i, skill in enumerate(ALL_SKILLS)}
NUM_SKILLS = len(ALL_SKILLS)

# ────────────────────────────────────────────────────────────
# SOFT SKILLS
# ────────────────────────────────────────────────────────────

SOFT_SKILLS = [
    "Communication", "Teamwork", "Time Management",
    "Critical Thinking", "Self Learning", "Presentation Skills",
    "Problem Solving", "Adaptability", "Leadership",
    "Attention to Detail", "Creativity", "Work Ethic",
]

# ────────────────────────────────────────────────────────────
# MARKET NEWS (for fallback)
# ────────────────────────────────────────────────────────────

MARKET_NEWS = {
    "Data Science": [
        {"title": "AI Job Market Grows 40% in 2024", "content": "Demand for ML engineers increased significantly...", "date": "2024-12-01", "link": "#"},
        {"title": "Top 10 Data Science Skills for 2025", "content": "Python, SQL, and cloud computing lead the list...", "date": "2024-11-25", "link": "#"}
    ],
    "Web Development": [
        {"title": "React 19 Released with New Features", "content": "Server components and improved performance...", "date": "2024-11-20", "link": "#"},
        {"title": "Web Development Trends 2025", "content": "AI-powered development tools are rising...", "date": "2024-11-15", "link": "#"}
    ],
    "Cybersecurity": [
        {"title": "New Cybersecurity Threats in 2025", "content": "AI-powered attacks are becoming common...", "date": "2024-12-01", "link": "#"}
    ],
    "Mobile Development": [
        {"title": "Flutter 3.24 Released", "content": "Better performance and new widgets...", "date": "2024-11-28", "link": "#"}
    ],
    "Artificial Intelligence": [
        {"title": "GPT-5 Coming Soon", "content": "Expected to revolutionize AI applications...", "date": "2024-12-01", "link": "#"}
    ]
}

# ────────────────────────────────────────────────────────────
# HELPER FUNCTIONS
# ────────────────────────────────────────────────────────────

def get_all_track_names():
    return list(TRACKS.keys())


def get_track_skills(track_name: str):
    return TRACKS.get(track_name, [])


def get_track_phases(track_name: str):
    track_data = TRACKS_WITH_PHASES.get(track_name)
    if track_data:
        return track_data.get("phases", [])
    return []


def detect_track(user_skills: list):
    """Detect best matching career track"""
    best_track = None
    best_score = 0
    user_set = set([s.lower() for s in user_skills])

    for track, skills in TRACKS.items():
        track_set = set([s.lower() for s in skills])
        score = len(user_set.intersection(track_set))
        if score > best_score:
            best_score = score
            best_track = track

    return best_track or "Data Science"


def is_soft_skill(skill: str):
    return skill in SOFT_SKILLS


def get_market_news(track: str):
    return MARKET_NEWS.get(track, MARKET_NEWS["Data Science"])


# ============================================================
# NEW FUNCTIONS ADDED FOR SKILL GAP ANALYSIS
# ============================================================

def get_skill_difficulty(skill: str, track: str) -> str:
    """Get difficulty level for a skill in a specific track"""
    phases = get_track_phases(track)
    for phase in phases:
        if phase.get("skill") == skill:
            return phase.get("difficulty", "beginner")
    return "beginner"


def get_skill_estimated_weeks(skill: str, track: str) -> int:
    """Get estimated weeks needed to learn a skill"""
    phases = get_track_phases(track)
    for phase in phases:
        if phase.get("skill") == skill:
            return phase.get("estimated_weeks", 2)
    return 2


def get_prerequisites(skill: str, track: str) -> list:
    """Get prerequisites for a specific skill in a track"""
    phases = get_track_phases(track)
    for phase in phases:
        if phase.get("skill") == skill:
            return phase.get("prerequisites", [])
    return []