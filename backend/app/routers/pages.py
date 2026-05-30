from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.core.deps import get_current_user, get_current_user_optional
from app.db.session import get_db
from app.models.document import Document, DocumentStatus
from app.models.user import User
from app.services.document_service import visible_documents_query

router = APIRouter(tags=["pages"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/", response_class=HTMLResponse)
def index(request: Request, user: User | None = Depends(get_current_user_optional)):
    if user:
        return RedirectResponse(url="/dashboard")
    return templates.TemplateResponse("index.html", {"request": request})


@router.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    docs_q = visible_documents_query(db, user)
    total = docs_q.count()
    by_status = {
        status.value: docs_q.filter(Document.status == status).count()
        for status in DocumentStatus
    }
    recent = docs_q.order_by(Document.updated_at.desc()).limit(5).all()
    return templates.TemplateResponse(
        "dashboard.html",
        {"request": request, "user": user, "total": total, "by_status": by_status, "recent": recent, "DocumentStatus": DocumentStatus},
    )
