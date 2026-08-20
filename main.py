from dotenv import load_dotenv
load_dotenv()

import json
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from backend.models.database import create_tables
from backend.routers import auth, chat, triage, wellness, dashboard

app = FastAPI(title="Maternal Health Protection System")
app.mount("/static", StaticFiles(directory="frontend/static"), name="static")

# Shared templates instance with custom filters
templates = Jinja2Templates(directory="frontend/templates")
templates.env.filters["fromjson"] = json.loads

# Inject shared templates into all routers
auth.templates = templates
chat.templates = templates
triage.templates = templates
wellness.templates = templates
dashboard.templates = templates

app.include_router(auth.router)
app.include_router(chat.router)
app.include_router(triage.router)
app.include_router(wellness.router)
app.include_router(dashboard.router)


@app.on_event("startup")
async def startup():
    create_tables()


@app.get("/")
async def root():
    return RedirectResponse("/login")
