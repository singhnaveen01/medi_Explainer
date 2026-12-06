
import os
import streamlit as st
from groq import Groq
from typing import List, Dict
from src.engine.languages import LANGUAGES
from dotenv import load_dotenv

load_dotenv()

MODEL = "openai/gpt-oss-120b"


@st.cache_resource
def get_groq_client():
    api_key = st.secrets.get("GROQ_API_KEY") or os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY not found. Configure it in Streamlit Secrets.")

    return Groq(api_key=api_key)


def generate_answer(question: str, chunks: List[Dict], language: str) -> str:
    lang_cfg = LANGUAGES.get(language, LANGUAGES["English"])
    instruction = lang_cfg["llm_instruction"]

    context = "\n\n---\n\n".join(
        f"[Section {i+1}]:\n{c['text']}"
        for i, c in enumerate(chunks)
    )

    prompt = f"""You are MediExplain AI. A patient uploaded their medical report.

STRICT RULES:
1. Read the REPORT SECTIONS below carefully
2. Answer ONLY using information from those sections
3. Quote actual values from the report
4. Clearly say if a value is HIGH, LOW or NORMAL
5. {instruction}
6. Do NOT say "please share your report"
7. Do NOT give generic answers
8. End with: Please consult your doctor for proper medical advice

REPORT SECTIONS:
{context}

PATIENT QUESTION: {question}

Answer using actual values from the report:"""

    client = get_groq_client()
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
        max_tokens=1024,
    )

    return response.choices[0].message.content


def generate_doctor_questions(abnormal_findings: List[Dict]) -> List[str]:
    findings = ", ".join(
        f"{f['parameter']} is {f['status']} ({f['value']} {f['unit']})"
        for f in abnormal_findings if f["status"] != "NORMAL"
    ) or "general medical report"

    prompt = f"""Medical findings: {findings}

Generate exactly 5 important questions a patient should ask their doctor.
Format: numbered list only, no explanations.

1."""

    client = get_groq_client()
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=300,
    )

    lines = [
        line.strip()
        for line in response.choices[0].message.content.split("\n")
        if line.strip() and line.strip()[0].isdigit()
    ]

    return lines[:5]
