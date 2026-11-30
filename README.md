# PitchForge AI

Ever had a startup idea that sounded great in your head, only to realize later that nobody would pay for it? I built **PitchForge AI** to catch those blind spots early. You type in your idea, target audience, and current budget, and it breaks your pitch down like a tough VC investor—showing you honest scores, real competitors, failure risks, and a rough 6-slide pitch deck in seconds.

## Why I Built It This Way
Earlier, I used Streamlit for quick AI prototypes, which was fine for testing but felt limiting when I wanted full control over how the app looked and behaved. With PitchForge AI, I split the project into a clean **FastAPI** backend and a custom **HTML/Tailwind/JavaScript** frontend.

The trickiest part of building with LLMs is getting consistent data back for charts and cards. Instead of hoping Gemini formats its text properly, I used **Pydantic** schemas to lock the output into strict JSON—so the radar chart and risk cards never break.

## What You Can Do With It
* **See How Your Idea Scores:** Grades your pitch out of 100 on Viability, Market Demand, Monetization, and Technical Feasibility, then plots everything on a Chart.js radar chart.
* **Check the Competition:** Pulls up three likely competitors, what they are good at, and how you can beat them.
* **Spot Failure Risks Early:** Flags the top three things that could sink the startup (High, Medium, or Low risk) along with practical fixes.
* **Get a Starter Pitch Deck:** Puts together a 6-slide deck outline tailored to your startup's current stage.
* **Revisit Past Ideas:** Saves every report locally in SQLite so you can click through old pitches anytime without re-running them.

## Built With
* **Backend:** Python, FastAPI, Uvicorn, Pydantic
* **AI:** Google Gemini API (gemini-3-flash-preview with a gemini-3.1-pro-preview backup)
* **Database:** SQLite (pitchforge.db)
* **Frontend:** HTML, Tailwind CSS, Vanilla JS, Chart.js

## Running It On Your Machine

1. **Clone the repo**
   ```bash
 git clone https://github.com/harshhcreates-1624/PitchForge.git
cd PitchForge
