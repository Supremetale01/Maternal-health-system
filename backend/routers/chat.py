from fastapi import APIRouter, Depends, Request, Form, HTTPException
from fastapi.responses import RedirectResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from backend.models.database import get_db, ChatSession, ChatMessage
from backend.services.auth import get_current_user
from backend.services.ai_service import chat_with_claude, chat_with_gemini, build_user_context
from datetime import datetime

router = APIRouter()
templates = Jinja2Templates(directory="frontend/templates")


@router.get("/chat")
async def chat_page(request: Request, user=Depends(get_current_user), db: Session = Depends(get_db)):
    sessions = db.query(ChatSession).filter(ChatSession.user_id == user.id).order_by(ChatSession.updated_at.desc()).all()
    return templates.TemplateResponse("chat.html", {"request": request, "user": user, "sessions": sessions, "active_session": None, "messages": []})


@router.get("/chat/{session_id}")
async def chat_session(request: Request, session_id: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    session = db.query(ChatSession).filter(ChatSession.id == session_id, ChatSession.user_id == user.id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    sessions = db.query(ChatSession).filter(ChatSession.user_id == user.id).order_by(ChatSession.updated_at.desc()).all()
    return templates.TemplateResponse("chat.html", {
        "request": request, "user": user,
        "sessions": sessions, "active_session": session,
        "messages": session.messages
    })


@router.post("/chat/new")
async def new_chat(user=Depends(get_current_user), db: Session = Depends(get_db), provider: str = Form(default="claude")):
    session = ChatSession(user_id=user.id, ai_provider=provider, title="New Conversation")
    db.add(session)
    db.commit()
    db.refresh(session)
    return RedirectResponse(f"/chat/{session.id}", status_code=302)


@router.post("/chat/{session_id}/send")
async def send_message(
    session_id: int,
    message: str = Form(...),
    user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    session = db.query(ChatSession).filter(ChatSession.id == session_id, ChatSession.user_id == user.id).first()
    if not session:
        raise HTTPException(status_code=404)

    # Save user message
    user_msg = ChatMessage(session_id=session_id, role="user", content=message)
    db.add(user_msg)
    db.commit()

    # Update session title from first message
    msg_count = db.query(ChatMessage).filter(ChatMessage.session_id == session_id).count()
    if msg_count <= 1:
        session.title = message[:50] + ("..." if len(message) > 50 else "")

    # Build history for AI
    all_messages = db.query(ChatMessage).filter(ChatMessage.session_id == session_id).order_by(ChatMessage.created_at).all()
    history = [{"role": m.role, "content": m.content} for m in all_messages]
    user_context = build_user_context(user)

    # Call AI
    if session.ai_provider == "gemini":
        ai_reply = await chat_with_gemini(history, user_context)
    else:
        ai_reply = await chat_with_claude(history, user_context)

    # Save AI reply
    ai_msg = ChatMessage(session_id=session_id, role="assistant", content=ai_reply)
    db.add(ai_msg)
    session.updated_at = datetime.utcnow()
    db.commit()

    return JSONResponse({"reply": ai_reply})


@router.post("/chat/{session_id}/delete")
async def delete_session(session_id: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    session = db.query(ChatSession).filter(ChatSession.id == session_id, ChatSession.user_id == user.id).first()
    if session:
        db.delete(session)
        db.commit()
    return RedirectResponse("/chat", status_code=302)
