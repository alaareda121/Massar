"""
ai_engine.py - Central GenAI engine for Massar (Free via Groq)
"""
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

# Groq uses the same OpenAI SDK, just a different endpoint
client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

def ask_llm(system_prompt, user_prompt, json_mode=False):
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        response_format={"type": "json_object"} if json_mode else None,
        temperature=0.1
    )
    return response.choices[0].message.content