"""
knowledge_engine.py - Knowledge Based System for prerequisites and course recommendations
"""

from skills_db import TRACKS_WITH_PHASES, get_track_phases, SOFT_SKILLS, get_prerequisites, get_skill_difficulty


def normalize(x):
    return x.strip().lower() if isinstance(x, str) else x


class KnowledgeEngine:
    def __init__(self):
        self.tracks = TRACKS_WITH_PHASES

    def can_unlock(self, skill, completed_skills, track_name):
        completed_lower = [normalize(s) for s in completed_skills]
        prereqs = get_prerequisites(skill, track_name)
        prereqs = [p for p in prereqs if p not in SOFT_SKILLS]
        return all(normalize(p) in completed_lower for p in prereqs)

    def decide_next_action(self, assessment_result):
        """
        Decide whether to advance, continue, or retry based on assessment.
        This is the KBS decision layer.
        """
        prediction = assessment_result.get("prediction", 1)
        code_score = assessment_result.get("code_score", 0)
        attempts = assessment_result.get("attempts", 0)
        
        # If struggling, always retry
        if prediction == 0:  # struggling
            return {
                "decision": "retry",
                "action": "review_and_retry",
                "reason": "Based on assessment, you need more practice.",
                "next_phase_unlock": False
            }
        
        # If excelling with good scores, advance
        if prediction == 2 and code_score >= 75:
            return {
                "decision": "advance",
                "action": "unlock_next_phase",
                "reason": "Excellent performance! Moving to next phase.",
                "next_phase_unlock": True,
                "bonus_xp": 50
            }
        
        # If on_track or borderline, continue
        if prediction == 1 and code_score >= 60:
            return {
                "decision": "continue",
                "action": "stay_in_phase",
                "reason": "Good progress. Keep working on this phase.",
                "next_phase_unlock": False,
                "bonus_xp": 25
            }
        
        # Default: need more practice
        return {
            "decision": "retry",
            "action": "practice_more",
            "reason": "Score needs improvement. Review and try again.",
            "next_phase_unlock": False
        }


# Courses Database
COURSES_DB = {
    "Python": {
        "sources": [
            {"name": "CS50P – Harvard (Free)", "url": "https://cs50.harvard.edu/python/", "type": "course"},
            {"name": "Python for Everybody – Coursera", "url": "https://www.coursera.org/specializations/python", "type": "course"},
            {"name": "Corey Schafer Python Tutorials", "url": "https://www.youtube.com/playlist?list=PL-osiE80TeTt2d9bfVyTiXJA-UTHn6WwU", "type": "video"},
        ],
        "project": "Build a CLI task manager with file storage",
        "tasks": ["Learn basic syntax & data types", "Master functions and OOP", "Work with files and exceptions", "Build and publish your CLI project"]
    },
    "SQL": {
        "sources": [
            {"name": "SQL for Data Analysis – Mode", "url": "https://mode.com/sql-tutorial/", "type": "course"},
            {"name": "SQLZoo – Interactive Practice", "url": "https://sqlzoo.net/", "type": "practice"},
        ],
        "project": "Design and query an e-commerce database with 5+ tables",
        "tasks": ["Master SELECT, WHERE, GROUP BY", "Learn JOINs (INNER, LEFT, RIGHT)", "Understand indexes", "Design a full relational schema"]
    },
    "JavaScript": {
        "sources": [
            {"name": "JavaScript.info – Free Tutorial", "url": "https://javascript.info/", "type": "reading"},
            {"name": "The Odin Project – JS", "url": "https://www.theodinproject.com/paths/full-stack-javascript", "type": "course"},
        ],
        "project": "Build an interactive To-Do app with local storage",
        "tasks": ["Learn DOM manipulation", "Handle events", "Use Fetch API", "Deploy on Netlify"]
    },
    "HTML": {
        "sources": [
            {"name": "freeCodeCamp Responsive Web Design", "url": "https://www.freecodecamp.org/learn/2022/responsive-web-design/", "type": "course"},
            {"name": "MDN Web Docs – HTML", "url": "https://developer.mozilla.org/en-US/docs/Web/HTML", "type": "reading"},
        ],
        "project": "Build a personal portfolio page",
        "tasks": ["Learn semantic tags", "Build forms with validation", "Add accessible attributes", "Validate with W3C Validator"]
    },
    "CSS": {
        "sources": [
            {"name": "CSS Tricks – Flexbox Guide", "url": "https://css-tricks.com/snippets/css/a-guide-to-flexbox/", "type": "reading"},
            {"name": "Kevin Powell CSS (YouTube)", "url": "https://www.youtube.com/kepowob", "type": "video"},
        ],
        "project": "Style your portfolio with Flexbox and Grid",
        "tasks": ["Master Flexbox and CSS Grid", "Add animations", "Make fully responsive", "Use CSS variables"]
    },
    "Git": {
        "sources": [
            {"name": "Git & GitHub – freeCodeCamp", "url": "https://www.youtube.com/watch?v=RGOj5yH7evk", "type": "video"},
            {"name": "Pro Git Book", "url": "https://git-scm.com/book/en/v2", "type": "book"},
        ],
        "project": "Manage a team project with branches and PRs",
        "tasks": ["Master commit, push, pull", "Resolve merge conflicts", "Use GitHub Flow", "Set up CI pipeline"]
    },
    "React": {
        "sources": [
            {"name": "React Official Docs", "url": "https://react.dev/learn", "type": "reading"},
            {"name": "Full Stack Open – React", "url": "https://fullstackopen.com/en/", "type": "course"},
        ],
        "project": "Build a weather dashboard using OpenWeather API",
        "tasks": ["Master components and JSX", "useState and useEffect hooks", "Fetch data from API", "Add routing with React Router"]
    },
    "Node.js": {
        "sources": [
            {"name": "Node.js Official Guide", "url": "https://nodejs.org/en/learn/", "type": "reading"},
            {"name": "Node.js API Masterclass", "url": "https://www.udemy.com/course/nodejs-api-masterclass/", "type": "course"},
        ],
        "project": "Build a RESTful CRUD API with Express",
        "tasks": ["Understand event loop", "Build Express server", "Connect to MongoDB", "Add JWT authentication"]
    },
    "Machine Learning": {
        "sources": [
            {"name": "ML Specialization – Andrew Ng", "url": "https://www.coursera.org/specializations/machine-learning-introduction", "type": "course"},
            {"name": "Fast.ai Practical DL", "url": "https://course.fast.ai/", "type": "course"},
        ],
        "project": "Train a classifier on Titanic dataset",
        "tasks": ["Understand supervised learning", "Implement regression", "Train and evaluate model", "Deploy with Flask"]
    },
    "Flutter": {
        "sources": [
            {"name": "Flutter Official Docs", "url": "https://flutter.dev/learn", "type": "reading"},
            {"name": "Flutter Crash Course – YouTube", "url": "https://www.youtube.com/watch?v=1gDhl4leEzA", "type": "video"},
        ],
        "project": "Build a cross-platform note-taking app",
        "tasks": ["Learn Dart fundamentals", "Build UI with widgets", "Manage state with Provider", "Deploy to Android/iOS"]
    },
    "Dart": {
        "sources": [
            {"name": "Dart Official Language Tour", "url": "https://dart.dev/language", "type": "reading"},
            {"name": "Dart Tutorial – freeCodeCamp", "url": "https://www.youtube.com/watch?v=Ej_Pcr4uC2Q", "type": "video"},
        ],
        "project": "Write a Dart CLI calculator with OOP",
        "tasks": ["Learn Dart syntax", "Master OOP", "Understand async/await", "Use packages from pub.dev"]
    },
    "Networking Basics": {
        "sources": [
            {"name": "Computer Networking Full Course", "url": "https://www.youtube.com/watch?v=IPvYjXCsTg8", "type": "video"},
            {"name": "Professor Messer Network+", "url": "https://www.professormesser.com/network-plus/n10-008/", "type": "course"},
        ],
        "project": "Set up a virtual home lab",
        "tasks": ["Understand OSI model", "Learn subnetting", "Configure routers", "Analyze traffic with Wireshark"]
    },
    "Linux Basics": {
        "sources": [
            {"name": "Linux for Beginners – YouTube", "url": "https://www.youtube.com/watch?v=VbEx7B_PTOE", "type": "video"},
            {"name": "Linux Journey", "url": "https://linuxjourney.com/", "type": "course"},
        ],
        "project": "Master essential Linux commands",
        "tasks": ["Navigate file system", "Manage permissions", "Process management", "Write bash scripts"]
    },
    "Docker": {
        "sources": [
            {"name": "Docker Official Guide", "url": "https://docs.docker.com/get-started/", "type": "reading"},
            {"name": "Docker for Beginners – YouTube", "url": "https://www.youtube.com/watch?v=3c-iBn73dDE", "type": "video"},
        ],
        "project": "Dockerize a Node.js + MongoDB app",
        "tasks": ["Write Dockerfile", "Use docker-compose", "Manage volumes", "Push to Docker Hub"]
    },
    "_default": {
        "sources": [
            {"name": "Search on Coursera", "url": "https://coursera.org", "type": "course"},
            {"name": "Search on YouTube", "url": "https://youtube.com", "type": "video"},
        ],
        "project": "Build a practical project using this skill",
        "tasks": ["Study fundamentals", "Practice exercises", "Build a mini-project", "Share on GitHub"]
    },
}


def get_course(skill: str) -> dict:
    return COURSES_DB.get(skill, COURSES_DB["_default"])


def get_phase_details(track, phase_num):
    """Get detailed phase information including project and tasks"""
    phases = TRACKS_WITH_PHASES.get(track, {}).get("phases", [])
    for phase in phases:
        if phase.get("phase") == phase_num:
            return phase
    return None


def generate_user_roadmap(user_data: dict, recommended_skills: list) -> list:
    from skills_db import get_track_phases, get_skill_difficulty
    
    engine = KnowledgeEngine()
    track = user_data.get("recommended_track", "Data Science")
    user_level = user_data.get("level", "beginner")
    completed_raw = user_data.get("skills", [])
    completed = [s.lower() for s in completed_raw]

    # Get ordered phases from track
    phases = get_track_phases(track)
    
    skip = 0
    if user_level == "intermediate":
        skip = 2
    elif user_level == "advanced":
        skip = 4

    roadmap = []
    for i, phase in enumerate(phases[:15]):
        phase_num = phase.get("phase", i + 1)
        skill = phase.get("skill", "")
        difficulty = phase.get("difficulty", "beginner")
        
        is_completed = skill.lower() in completed
        is_locked = not engine.can_unlock(skill, completed, track) and not is_completed and phase_num > skip
        
        if phase_num <= skip and not is_completed:
            is_locked = False
            is_completed = True

        roadmap.append({
            "phase": phase_num,
            "skill": skill,
            "locked": is_locked,
            "completed": is_completed,
            "difficulty": difficulty,
            "description": phase.get("description", f"Master {skill}"),
            "project": phase.get("project", "Build a project using this skill"),
            "tasks": phase.get("tasks", ["Learn fundamentals", "Practice exercises", "Build a mini-project"]),
            "test_cases": [{"input": "test", "expected": "output"}],
            "expected_concepts": ["function", "syntax"]
        })

    return roadmap


from ai_engine import ask_llm
import json

def generate_ai_roadmap(genai_analysis):
    system_prompt = """You are an expert curriculum designer. Generate a personalized 
    learning roadmap as a JSON object with this exact structure, no extra text:
    {
        "roadmap": [
            {
                "phase": 1,
                "skill": "skill name",
                "description": "why this phase matters for this specific person",
                "project": "a specific, detailed project idea matched to the person's level - be concrete about scope and complexity",
                "tasks": ["task1", "task2", "task3"],
                "resources": [
                    {"name": "specific real resource name", "url": "real URL", "type": "course"},
                    {"name": "specific real resource name", "url": "real URL", "type": "video"}
                ]
            }
        ]
    }
    Generate 6-8 phases, ordered from foundational to advanced, tailored specifically
    to the person's current skills, gaps, level, and target track.

    IMPORTANT - Match difficulty to level:
    - For "beginner" level: recommend introductory courses/tutorials and simple, 
      guided projects with clear step-by-step scope.
    - For "intermediate" level: recommend practical, project-based courses and 
      projects that combine 2-3 skills with real-world complexity.
    - For "advanced" level: recommend deep-dive/specialized courses (official docs, 
      advanced papers, production-grade tutorials) and projects that mirror 
      real production systems, with performance, scale, or architecture challenges.

    For "resources", suggest 2-3 REAL, WELL-KNOWN learning resources for that specific 
    skill, matched to the person's level as described above. Use actual URLs you know 
    to be real and stable (official docs sites, https://www.freecodecamp.org, 
    https://docs.python.org, https://www.youtube.com/@freecodecamp, etc). 
    Do NOT invent fake URLs. If unsure of an exact URL, use the resource's official 
    homepage instead of a specific possibly-broken link.
    type must be one of: course, video, book, practice, reading."""

    user_prompt = f"""
    Track: {genai_analysis.get('recommended_track')}
    Level: {genai_analysis.get('level')}
    Current skills: {genai_analysis.get('skills')}
    Identified gaps: {genai_analysis.get('gaps')}
    Strengths: {genai_analysis.get('strengths')}
    """

    for attempt in range(2):
        try:
            result = ask_llm(system_prompt, user_prompt, json_mode=True)
            return json.loads(result)["roadmap"]
        except (json.JSONDecodeError, KeyError) as e:
            if attempt == 0:
                continue  # retry once
            raise  # give up after 2 tries, let app.py handle the fallback
