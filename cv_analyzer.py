import re
import os
import PyPDF2
import docx
from skills_db import ALL_SKILLS, TRACKS_WITH_PHASES


def read_pdf(file_path):
    if not os.path.exists(file_path):
        raise FileNotFoundError(file_path)
    text = ""
    with open(file_path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            text += page.extract_text() or ""
    return text.lower()


def read_docx(file_path):
    doc = docx.Document(file_path)
    return " ".join(p.text for p in doc.paragraphs).lower()


def read_cv(file_path):
    if file_path.endswith(".pdf"):
        return read_pdf(file_path)
    return read_docx(file_path)


def extract_skills(text):
    found = set()
    for skill in ALL_SKILLS:
        if re.search(r"\b" + re.escape(skill.lower()) + r"\b", text):
            found.add(skill)
    return list(found)


def detect_level_with_reason(text):
    """Returns level and detailed reason"""
    reasons = []
    
    # Check seniority keywords
    if re.search(r"\b(senior|lead|principal|architect|manager|director)\b", text):
        level = "advanced"
        reasons.append("🔹 Found senior-level keywords (senior/lead/principal) in your CV")
    elif re.search(r"\b(junior|intern|trainee|entry-level|fresh graduate)\b", text):
        level = "intermediate"
        reasons.append("🔹 Found junior/intern keywords indicating entry to mid level")
    else:
        # Check years of experience
        years_match = re.search(r"(\d+)\s*(?:\+?\s*years?)", text)
        if years_match:
            years = int(years_match.group(1))
            if years >= 5:
                level = "advanced"
                reasons.append(f"🔹 {years}+ years of experience indicates advanced level")
            elif years >= 2:
                level = "intermediate"
                reasons.append(f"🔹 {years} years of experience indicates intermediate level")
            else:
                level = "beginner"
                reasons.append(f"🔹 {years} years of experience indicates beginner level")
        else:
            level = "beginner"
            reasons.append("🔹 No seniority indicators found - starting at beginner level")
    
    return level, reasons


def detect_track_with_reason(skills):
    """Returns recommended track with reasons"""
    track_scores = {
        "Data Science": 0,
        "Web Development": 0,
        "Cybersecurity": 0,
        "Mobile Development": 0,
        "Artificial Intelligence": 0
    }
    
    track_keywords = {
        "Data Science": ["python", "sql", "pandas", "numpy", "statistics", "machine learning", "data analysis", "data visualization"],
        "Artificial Intelligence": ["ai", "machine learning", "deep learning", "tensorflow", "pytorch", "nlp", "computer vision"],
        "Web Development": ["html", "css", "javascript", "react", "angular", "vue", "node.js", "typescript"],
        "Cybersecurity": ["network", "security", "firewall", "encryption", "ethical hacking", "penetration", "linux"],
        "Mobile Development": ["flutter", "dart", "ios", "android", "swift", "kotlin", "react native"]
    }
    
    for skill in skills:
        skill_lower = skill.lower()
        for track, keywords in track_keywords.items():
            for keyword in keywords:
                if keyword in skill_lower:
                    track_scores[track] += 2
    
    best_track = max(track_scores, key=track_scores.get)
    
    reasons = []
    for track, score in track_scores.items():
        if score > 0:
            reasons.append(f"🔹 {track}: {score} matching skills")
    reasons.append(f"📌 **Recommended: {best_track}** (highest match)")
    
    return best_track, reasons


def get_skill_gap_analysis(skills, track):
    """Detailed skill gap analysis with recommendations"""
    track_requirements = {
        "Data Science": ["Python", "SQL", "Pandas", "NumPy", "Statistics", "Machine Learning", "Data Visualization"],
        "Web Development": ["HTML", "CSS", "JavaScript", "React", "Node.js", "Git", "REST APIs"],
        "Cybersecurity": ["Networking Basics", "Linux Basics", "Cryptography", "Ethical Hacking", "Security"],
        "Mobile Development": ["Dart", "Flutter", "Firebase", "REST APIs", "State Management"],
        "Artificial Intelligence": ["Python", "Machine Learning", "Deep Learning", "Statistics", "NLP"]
    }
    
    required = track_requirements.get(track, track_requirements["Web Development"])
    have = [s for s in required if s in skills]
    missing = [s for s in required if s not in skills]
    percentage = (len(have) / len(required)) * 100 if required else 0
    
    if percentage >= 70:
        status = "✅ Ready for advanced level"
        suggestion = "You have strong fundamentals. Focus on practical projects."
    elif percentage >= 40:
        status = "⚠️ Moderate - needs improvement"
        suggestion = f"Focus on learning: {', '.join(missing[:3])} first"
    else:
        status = "🔴 Weak - needs foundation"
        suggestion = f"Start with basics: {', '.join(missing[:3])}"
    
    return {
        "have_skills": have,
        "missing_skills": missing,
        "percentage": round(percentage, 1),
        "status": status,
        "suggestion": suggestion,
        "estimated_hours": len(missing) * 15
    }


def analyze_cv(file_path):
    """Complete CV analysis with detailed report"""
    text = read_cv(file_path)
    skills = extract_skills(text)
    level, level_reasons = detect_level_with_reason(text)
    
    if skills:
        track, track_reasons = detect_track_with_reason(skills)
    else:
        track = "Web Development"
        track_reasons = ["🔹 No technical skills detected - starting with Web Development"]
    
    gap_analysis = get_skill_gap_analysis(skills, track)
    
    # Build detailed analysis summary
    analysis_summary = f"""
📄 **CV Analysis Results**

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🎯 **Recommended Track:** {track}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

**Detection Reasons:**
{chr(10).join(track_reasons)}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📈 **Detected Level:** {level.upper()}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

**Level Reasons:**
{chr(10).join(level_reasons)}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ **Skills Found ({len(skills)}):** 
{', '.join(skills[:15])}{'...' if len(skills) > 15 else ''}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔴 **Missing Skills ({len(gap_analysis['missing_skills'])}):**
{', '.join(gap_analysis['missing_skills'][:10])}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📊 **Skill Gap Summary:**
• Completion: {gap_analysis['percentage']}%
• Status: {gap_analysis['status']}
• Estimated learning time: {gap_analysis['estimated_hours']} hours

💡 **Recommendation:** {gap_analysis['suggestion']}
    """
    
    return {
        "skills": skills,
        "level": level,
        "level_reasons": level_reasons,
        "recommended_track": track,
        "track_reasons": track_reasons,
        "skill_gap": gap_analysis,
        "analysis_summary": analysis_summary
    }


from ai_engine import ask_llm
import json

def analyze_cv_with_genai(text):
    system_prompt = """You are an expert career advisor analyzing CVs.
    Return ONLY valid JSON with this exact structure, no extra text:
    {
        "skills": ["skill1", "skill2"],
        "level": "beginner",
        "level_reasoning": "explanation based on actual context, not just keywords",
        "recommended_track": "Data Science",
        "track_reasoning": "why this track fits this specific person",
        "strengths": ["strength1", "strength2"],
        "gaps": ["gap1", "gap2"]
    }
    Valid values for level: beginner, intermediate, advanced.
    Valid values for recommended_track: Data Science, Web Development, Cybersecurity, Mobile Development, Artificial Intelligence."""

    result = ask_llm(system_prompt, f"Analyze this CV:\n\n{text[:6000]}", json_mode=True)
    return json.loads(result)