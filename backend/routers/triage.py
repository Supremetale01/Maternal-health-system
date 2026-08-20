from fastapi import APIRouter, Depends, Request, Form
from fastapi.responses import JSONResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from backend.models.database import get_db, TriageRecord
from backend.services.auth import get_current_user
from backend.services.ai_service import triage_with_ai, build_user_context
import json

router = APIRouter()
templates = Jinja2Templates(directory="frontend/templates")

# Symptom checklist grouped by category
SYMPTOM_GROUPS = {
    "Bleeding & Fluid": [
        "Vaginal bleeding (any amount)",
        "Heavy vaginal bleeding (soaking a pad)",
        "Unusual vaginal discharge",
        "Leaking fluid / water breaking",
    ],
    "Pain & Pressure": [
        "Severe abdominal or pelvic pain",
        "Mild cramping",
        "Back pain (lower)",
        "Pressure in the pelvis or rectum",
        "Painful or burning urination",
    ],
    "Head, Vision & Blood Pressure": [
        "Severe headache",
        "Blurred or double vision",
        "Seeing spots or flashing lights",
        "Swelling of face or hands",
        "Ringing in the ears",
    ],
    "Breathing & Chest": [
        "Shortness of breath",
        "Chest pain or tightness",
        "Rapid heartbeat",
        "Dizziness or fainting",
    ],
    "Fetal Movement": [
        "Baby moving less than usual",
        "No movement felt in 12+ hours",
        "Sudden increase in fetal movement",
    ],
    "General / Systemic": [
        "Fever (body temperature feels high)",
        "Chills or shivering",
        "Nausea and vomiting",
        "Excessive fatigue",
        "Swelling in legs or feet",
        "Skin itching (especially palms/soles)",
    ],
    "Postpartum Specific": [
        "Wound pain at C-section site",
        "Wound at C-section site looks infected",
        "Perineal pain (after natural birth)",
        "Difficulty breastfeeding",
        "Feeling very sad or detached from baby",
        "Thoughts of harming self or baby",
    ],
}


@router.get("/triage")
async def triage_page(request: Request, user=Depends(get_current_user), db: Session = Depends(get_db)):
    records = db.query(TriageRecord).filter(TriageRecord.user_id == user.id).order_by(TriageRecord.created_at.desc()).limit(10).all()
    return templates.TemplateResponse("triage.html", {
        "request": request, "user": user,
        "symptom_groups": SYMPTOM_GROUPS,
        "records": records
    })


@router.post("/triage/assess")
async def assess_symptoms(
    request: Request,
    user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    form = await request.form()
    provider = form.get("provider", "claude")
    symptoms = form.getlist("symptoms")

    if not symptoms:
        return JSONResponse({"error": "Please select at least one symptom."}, status_code=400)

    user_context = build_user_context(user)
    result = await triage_with_ai(symptoms, user_context, provider)

    # Save record
    record = TriageRecord(
        user_id=user.id,
        symptoms=json.dumps(symptoms),
        ai_assessment=result["assessment"],
        severity=result["severity"],
        ai_provider=provider
    )
    db.add(record)
    db.commit()

    return JSONResponse({
        "severity": result["severity"],
        "assessment": result["assessment"],
        "symptoms": symptoms
    })
