#   MamaGuide — Mobile Maternal Protection Health System

A full-stack web application for maternal health support, featuring AI-powered chat guidance, symptom triage, and personalised nutrition & wellness content.

---

## Features

- **AI Guidance Chat** — 24/7 health chat powered by Claude (Anthropic) or Gemini (Google). User can switch between providers.
- **Symptom Triage** — Checklist-based symptom assessment. AI classifies severity as Normal, Monitor, or Emergency.
- **Nutrition & Wellness** — Curated articles on Nigerian maternal nutrition, wellness, postpartum care, and mental health. Plus AI-generated personalised tips based on the user's profile.
- **User Accounts** — Registration, login, and persistent history for chat sessions and triage records.
- **Profile** — Stores name, age, pregnancy week or postpartum status, birth method (natural or C-section), and pre-existing conditions.

---

## Requirements

- **Python 3.10 or higher**
- pip (comes with Python)
- Internet connection (for AI API calls)
- An Anthropic API key (for Claude) — get one at https://console.anthropic.com
- A Google Gemini API key (for Gemini) — get one at https://aistudio.google.com

---

## Setup & Running

### Step 1 — Extract the zip
Unzip the project folder anywhere on your computer.

### Step 2 — Set up your API keys
1. Open the `.env.example` file
2. Make a copy named `.env` (in the same folder)
3. Fill in your keys:

```
ANTHROPIC_API_KEY=your_claude_api_key_here
GEMINI_API_KEY=your_gemini_api_key_here
SECRET_KEY=any-long-random-string-you-make-up
```

### Step 3 — Install dependencies
Open a terminal in the project folder and run:

```bash
pip install -r requirements.txt
```

### Step 4 — Start the app

**Mac / Linux:**
```bash
bash start.sh
```

**Windows:**
Double-click `start.bat`  
OR run in terminal:
```
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### Step 5 — Open in browser
Go to: **http://localhost:8000**

---

## Project Structure

```
maternal-health/
├── main.py                        # App entry point
├── requirements.txt               # Python dependencies
├── .env.example                   # API key template (copy to .env)
├── start.sh                       # Mac/Linux start script
├── start.bat                      # Windows start script
├── backend/
│   ├── models/
│   │   └── database.py            # SQLite database models
│   ├── services/
│   │   ├── auth.py                # Login, JWT tokens, password hashing
│   │   └── ai_service.py          # Claude & Gemini API integration
│   └── routers/
│       ├── auth.py                # Login / Register / Logout routes
│       ├── chat.py                # AI chat routes
│       ├── triage.py              # Symptom triage routes
│       ├── wellness.py            # Wellness & nutrition routes
│       └── dashboard.py          # Dashboard & profile routes
└── frontend/
    ├── static/
    │   └── css/style.css          # All styles
    └── templates/
        ├── base.html              # HTML base
        ├── layout.html            # App shell with sidebar
        ├── login.html
        ├── register.html
        ├── dashboard.html
        ├── chat.html
        ├── triage.html
        ├── wellness.html
        └── profile.html
```

---

## Notes

- The database file (`maternal_health.db`) is created automatically on first run.
- All data is stored locally on your machine.
- This app is a Final Year Project prototype and is **not a substitute for professional medical advice**.
