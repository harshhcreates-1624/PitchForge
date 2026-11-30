import os
import json
import sqlite3
from datetime import datetime
from typing import List
from fastapi import FastAPI, Form, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from google import genai
from dotenv import load_dotenv

# 1. Load Environment & Initialize FastAPI + Gemini
load_dotenv()
app = FastAPI(title="PitchForge AI — Startup Stress-Tester")
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# 2. Strict Pydantic Schemas (Guarantees Structured JSON from Gemini)
class Competitor(BaseModel):
    name: str
    strength: str
    our_edge: str

class RiskFactor(BaseModel):
    risk_title: str
    severity: str  # "High", "Medium", "Low"
    mitigation: str

class PitchSlide(BaseModel):
    slide_number: int
    title: str
    key_points: List[str]

class PitchEvaluation(BaseModel):
    startup_name: str
    tagline: str
    viability_score: int
    market_demand_score: int
    monetization_score: int
    technical_feasibility_score: int
    vc_verdict: str
    target_audience: str
    revenue_model: str
    competitors: List[Competitor]
    failure_risks: List[RiskFactor]
    pitch_deck: List[PitchSlide]

# 3. SQLite Database Initialization
DB_PATH = "pitchforge.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS evaluations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT,
            startup_name TEXT,
            viability_score INTEGER,
            idea_summary TEXT,
            result_json TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

# 4. Routes & REST API Endpoints
@app.get("/")
def serve_frontend():
    return FileResponse("static/index.html")

@app.post("/api/evaluate")
async def evaluate_startup(
    idea: str = Form(...),
    target_market: str = Form(...),
    budget_stage: str = Form(...)
):
    if len(idea.strip()) < 15:
        raise HTTPException(status_code=400, detail="Please describe your startup idea in at least a couple of sentences.")

    prompt = f"""
    You are a sharp, realistic Tier-1 Venture Capital analyst stress-testing an early-stage startup pitch.
    Evaluate the following startup idea honestly—do not inflate scores. Provide realistic competitors,
    concrete unit-economics/revenue models, critical failure risks, and a crisp 6-slide pitch deck outline.

    STARTUP IDEA: {idea}
    TARGET MARKET / GEOGRAPHY: {target_market}
    CURRENT STAGE / BUDGET: {budget_stage}

    All scores (viability_score, market_demand_score, monetization_score, technical_feasibility_score) must be integers from 0 to 100.
    Provide exactly 3 competitors, 3 failure_risks, and 6 pitch_deck slides.
    """

    config = {
        "response_mime_type": "application/json",
        "response_schema": PitchEvaluation,
    }

    try:
        try:
            response = client.models.generate_content(
                model="gemini-3-flash-preview", contents=prompt, config=config
            )
        except Exception:
            response = client.models.generate_content(
                model="gemini-3.1-pro-preview", contents=prompt, config=config
            )

        data = json.loads(response.text)

        # Persist evaluation in SQLite
        conn = sqlite3.connect(DB_PATH)
        conn.execute(
            """
            INSERT INTO evaluations (created_at, startup_name, viability_score, idea_summary, result_json)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                datetime.now().strftime("%d %b %Y, %I:%M %p"),
                data["startup_name"],
                data["viability_score"],
                idea[:120],
                json.dumps(data),
            ),
        )
        conn.commit()
        conn.close()

        return data

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/history")
def get_history():
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute(
        "SELECT id, created_at, startup_name, viability_score, result_json FROM evaluations ORDER BY id DESC LIMIT 10"
    ).fetchall()
    conn.close()

    return [
        {
            "id": r[0],
            "created_at": r[1],
            "startup_name": r[2],
            "viability_score": r[3],
            "result": json.loads(r[4]),
        }
        for r in rows
    ]

app.mount("/static", StaticFiles(directory="static"), name="static")