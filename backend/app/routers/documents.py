from pathlib import Path
from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile, status
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.comment import DocumentComment
from app.models.course import Course
from app.models.document import Document, DocumentStatus
from app.models.user import User, UserRole
from app.services.document_service import (
    add_comment,
    can_view_document,
    create_document,
    review_document,
    submit_document,
    visible_documents_query,
)

router = APIRouter(prefix="/documents", tags=["documents"])
templates = Jinja2Templates(directory="app/templates")


@router.get("")
def documents_list(
    request: Request,
    status_filter: str | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    query = visible_documents_query(db, user)
    if status_filter:
        try:
            query = query.filter(Document.status == DocumentStatus(status_filter))
        except ValueError:
            status_filter = None
    documents = query.order_by(Document.updated_at.desc()).all()
    return templates.TemplateResponse(
        "documents/list.html",
        {"request": request, "user": user, "documents": documents, "DocumentStatus": DocumentStatus, "status_filter": status_filter},
    )


@router.get("/new")
def new_document_page(request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    courses_query = db.query(Course)
    if user.role in {UserRole.STUDENT, UserRole.GROUP_LEADER} and user.group_id:
        courses_query = courses_query.filter(Course.group_id == user.group_id)
    courses = courses_query.order_by(Course.title).all()
    return templates.TemplateResponse("documents/new.html", {"request": request, "user": user, "courses": courses})


@router.post("/new")
def create_document_action(
    title: str = Form(...),
    description: str | None = Form(None),
    document_type: str = Form("Отчёт"),
    course_id: int | None = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    document = create_document(db, owner=user, title=title, description=description, document_type=document_type, course_id=course_id, file=file)
    return RedirectResponse(url=f"/documents/{document.id}", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/{document_id}")
def document_detail(document_id: int, request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    document = db.get(Document, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Документ не найден")
    if not can_view_document(user, document):
        raise HTTPException(status_code=403, detail="Нет доступа к документу")
    comments = db.query(DocumentComment).filter(DocumentComment.document_id == document.id).order_by(DocumentComment.created_at.asc()).all()
    return templates.TemplateResponse(
        "documents/detail.html",
        {"request": request, "user": user, "document": document, "comments": comments, "DocumentStatus": DocumentStatus},
    )


@router.post("/{document_id}/submit")
def submit_document_action(document_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    document = db.get(Document, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Документ не найден")
    submit_document(db, user, document)
    return RedirectResponse(url=f"/documents/{document.id}", status_code=status.HTTP_303_SEE_OTHER)


@router.post("/{document_id}/review")
def review_document_action(
    document_id: int,
    decision: DocumentStatus = Form(...),
    comment: str | None = Form(None),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    document = db.get(Document, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Документ не найден")
    review_document(db, user, document, decision, comment)
    return RedirectResponse(url=f"/documents/{document.id}", status_code=status.HTTP_303_SEE_OTHER)


@router.post("/{document_id}/comments")
def comment_action(
    document_id: int,
    text: str = Form(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    document = db.get(Document, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Документ не найден")
    add_comment(db, user, document, text)
    return RedirectResponse(url=f"/documents/{document.id}", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/{document_id}/download")
def download_document(document_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    document = db.get(Document, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Документ не найден")
    if not can_view_document(user, document):
        raise HTTPException(status_code=403, detail="Нет доступа к документу")
    path = Path(document.file_path)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Файл отсутствует на сервере")
    return FileResponse(path, filename=document.original_filename)
