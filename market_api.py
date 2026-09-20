"""
market_api.py - Live job and news data from real APIs
"""

import requests
import xml.etree.ElementTree as ET
from datetime import datetime
import streamlit as st


class LiveDataEngine:
    """Fetches real-time jobs and news from free APIs"""

    def get_track_news(self, track: str) -> list:
        """
        Get real news from Google News RSS with real links
        """
        cache_key = f"news_{track}"
        cached = st.session_state.news_cache.get(cache_key) if hasattr(st, 'session_state') else None

        if cached and (datetime.now() - cached["ts"]).seconds < 3600:
            return cached["data"]

        track_queries = {
            "Data Science": "data+science+2026",
            "Web Development": "web+development+2026",
            "Cybersecurity": "cybersecurity+2026",
            "Mobile Development": "mobile+development+2026",
            "Artificial Intelligence": "artificial+intelligence+2026",
        }
        query = track_queries.get(track, "technology+2026")

        try:
            # Google News RSS - real links
            url = f"https://news.google.com/rss/search?q={query}&hl=en-US&gl=US&ceid=US:en"
            response = requests.get(url, timeout=8)

            if response.status_code == 200:
                root = ET.fromstring(response.content)
                items = []
                for item in root.findall(".//item")[:8]:
                    title = item.findtext("title", "")
                    link = item.findtext("link", "")
                    pub_date = item.findtext("pubDate", "")
                    description = item.findtext("description", "")

                    # Extract real source from title
                    source = "Google News"
                    if " - " in title:
                        parts = title.split(" - ")
                        title = parts[0]
                        source = parts[-1]

                    items.append({
                        "title": title[:120],
                        "url": link,  # Real Google News link
                        "date": pub_date[:16] if pub_date else datetime.now().strftime("%Y-%m-%d"),
                        "source": source,
                        "summary": description[:200] if description else ""
                    })

                if items:
                    if hasattr(st, 'session_state'):
                        st.session_state.news_cache[cache_key] = {"data": items, "ts": datetime.now()}
                    return items
        except Exception as e:
            print(f"News fetch error: {e}")

        # No fallback - just return connection error message
        return [{
            "title": "⚠️ Unable to fetch news. Please check your internet connection.",
            "url": "#",
            "date": "",
            "source": "Offline",
            "summary": ""
        }]

    def get_live_jobs(self, track: str) -> list:
        """
        Get real job listings from Remotive API with direct apply links
        """
        cache_key = f"jobs_{track}"
        cached = st.session_state.jobs_cache.get(cache_key) if hasattr(st, 'session_state') else None

        if cached and (datetime.now() - cached["ts"]).seconds < 3600:
            return cached["data"]

        track_keywords = {
            "Data Science": ["data scientist", "data analyst", "machine learning", "ml", "data engineer"],
            "Web Development": ["web", "frontend", "backend", "full stack", "javascript", "react", "node", "developer"],
            "Cybersecurity": ["security", "cyber", "secops", "soc analyst", "information security"],
            "Mobile Development": ["mobile", "ios", "android", "flutter", "react native", "swift"],
            "Artificial Intelligence": ["ai", "machine learning", "deep learning", "llm", "nlp"],
        }
        keywords = track_keywords.get(track, track_keywords["Web Development"])

        try:
            response = requests.get("https://remotive.com/api/remote-jobs", timeout=10)
            if response.status_code == 200:
                data = response.json()
                all_jobs = data.get("jobs", [])
                filtered_jobs = []

                for job in all_jobs[:50]:
                    title = job.get("title", "").lower()
                    category = job.get("category", "").lower()
                    text = f"{title} {category}"

                    if any(kw in text for kw in keywords):
                        filtered_jobs.append({
                            "title": job.get("title", "Unknown Position"),
                            "company": job.get("company_name", "Unknown Company"),
                            "location": job.get("candidate_required_location", "Remote"),
                            "salary": job.get("salary", "Not disclosed"),
                            "apply_url": job.get("url", "#"),  # Direct job link
                            "match": 85,
                            "skills": [kw.capitalize() for kw in keywords[:3]],
                            "level": job.get("job_type", "Full-time")
                        })

                if filtered_jobs:
                    filtered_jobs = filtered_jobs[:6]
                    if hasattr(st, 'session_state'):
                        st.session_state.jobs_cache[cache_key] = {"data": filtered_jobs, "ts": datetime.now()}
                    return filtered_jobs
        except Exception as e:
            print(f"Jobs API error: {e}")

        return [{
            "title": "⚠️ Unable to fetch jobs. Check internet connection.",
            "company": "",
            "location": "",
            "salary": "",
            "apply_url": "#",
            "match": 0,
            "skills": [],
            "level": ""
        }]

    def get_market_skills(self, track):
        """Get in-demand skills (static - changes slowly)"""
        market_data = {
            "Data Science": [
                {"skill": "Python", "importance": 98, "trend": "up", "demand": "Very High"},
                {"skill": "SQL", "importance": 95, "trend": "stable", "demand": "Very High"},
                {"skill": "Machine Learning", "importance": 92, "trend": "up", "demand": "Very High"},
            ],
            "Artificial Intelligence": [
                {"skill": "Python", "importance": 100, "trend": "up", "demand": "Very High"},
                {"skill": "Deep Learning", "importance": 95, "trend": "up", "demand": "Very High"},
                {"skill": "PyTorch/TensorFlow", "importance": 92, "trend": "up", "demand": "Very High"},
            ],
            "Web Development": [
                {"skill": "JavaScript", "importance": 95, "trend": "up", "demand": "Very High"},
                {"skill": "React", "importance": 92, "trend": "up", "demand": "Very High"},
                {"skill": "TypeScript", "importance": 88, "trend": "up", "demand": "High"},
            ],
            "Cybersecurity": [
                {"skill": "Network Security", "importance": 95, "trend": "up", "demand": "Very High"},
                {"skill": "Cloud Security", "importance": 92, "trend": "up", "demand": "Very High"},
            ],
            "Mobile Development": [
                {"skill": "Flutter", "importance": 92, "trend": "up", "demand": "Very High"},
                {"skill": "React Native", "importance": 90, "trend": "stable", "demand": "High"},
            ]
        }
        return market_data.get(track, market_data["Web Development"])