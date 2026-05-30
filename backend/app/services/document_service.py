from datetime import datetime
from pathlib import Path
from uuid import uuid4
from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session
from app.core.config import get_settings
from app.models.comment import DocumentComment
from app.models.course import Course
from app.models.document import Document, DocumentStatus
from app.models.user import User, UserRole
from app.services.audit_service import log_action

settings = get_settings()


def can_view_document(user: User, document: Document) -> bool:
    if user.role == UserRole.ADMIN:
        return True
    if document.owner_id == user.id:
        return True
    if user.role == UserRole.GROUP_LEADER and user.group_id and document.group_id == user.group_id:
        return True
    if user.role == UserRole.TEACHER and document.course and document.course.teacher_id == user.id:
        return True
    return False


def can_review_document(user: User, document: Document) -> bool:
    if user.role == UserRole.ADMIN:
        return True
    return user.role == UserRole.TEACHER and document.course is not None and document.course.teacher_id == user.id


def can_edit_document(user: User, document: Document) -> bool:
    return document.owner_id == user.id and document.status in {DocumentStatus.DRAFT, DocumentStatus.NEEDS_CHANGES}


def save_upload_file(upload_file: UploadFile) -> tuple[str, str]:
    original = upload_file.filename or "document.bin"
    suffix = Path(original).suffix
    safe_name = f"{uuid4().hex}{suffix}"
    path = settings.upload_path / safe_name
    with path.open("wb") as buffer:
        while chunk := upload_file.file.read(1024 * 1024):
            buffer.write(chunk)
    return str(path), original


def create_document(
    db: Session,
    owner: User,
    title: str,
    description: str | None,
    document_type: str,
    course_id: int | None,
    file: UploadFile,
) -> Document:
    course = db.get(Course, course_id) if course_id else None
    if course_id and not course:
        raise HTTPException(status_code=404, detail="Курс не найден")

    if owner.role not in {UserRole.STUDENT, UserRole.GROUP_LEADER, UserRole.ADMIN}:
        raise HTTPException(status_code=403, detail="Только студент, староста или администратор может загружать документы")

    if course and owner.group_id and course.group_id != owner.group_id and owner.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Нельзя загрузить документ на курс другой группы")

    file_path, original_filename = save_upload_file(file)
    document = Document(
        title=title.strip(),
        description=description.strip() if description else None,
        document_type=document_type.strip() if document_type else "Отчёт",
        file_path=file_path,
        original_filename=original_filename,
        owner_id=owner.id,
        group_id=owner.group_id if owner.group_id else (course.group_id if course else None),
        course_id=course.id if course else None,
    )
    db.add(document)
    db.commit()
    db.refresh(document)
    log_action(db, owner, "document_created", "document", document.id, document.title)
    return document


def submit_document(db: Session, user: User, document: Document) -> Document:
    if not can_edit_document(user, document):
        raise HTTPException(status_code=403, detail="Документ нельзя отправить на проверку")
    document.status = DocumentStatus.SUBMITTED
    document.submitted_at = datetime.utcnow()
    document.review_comment = None
    db.commit()
    db.refresh(document)
    log_action(db, user, "document_submitted", "document", document.id, document.title)
    return document


def review_document(db: Session, reviewer: User, document: Document, decision: DocumentStatus, comment: str | None) -> Document:
    if not can_review_document(reviewer, document):
        raise HTTPException(status_code=403, detail="Нет прав на проверку документа")
    if decision not in {DocumentStatus.APPROVED, DocumentStatus.REJECTED, DocumentStatus.NEEDS_CHANGES}:
        raise HTTPException(status_code=400, detail="Некорректное решение")
    if document.status != DocumentStatus.SUBMITTED:
        raise HTTPException(status_code=400, detail="Проверять можно только отправленные документы")

    document.status = decision
    document.reviewer_id = reviewer.id
    document.reviewed_at = datetime.utcnow()
    document.review_comment = comment.strip() if comment else None
    db.commit()
    db.refresh(document)
    log_action(db, reviewer, "document_reviewed", "document", document.id, f"{decision.value}: {comment or ''}")
    return document


def add_comment(db: Session, user: User, document: Document, text: str) -> DocumentComment:
    if not can_view_document(user, document):
        raise HTTPException(status_code=403, detail="Нет доступа к документу")
    if not text.strip():
        raise HTTPException(status_code=400, detail="Комментарий не может быть пустым")
    comment = DocumentComment(document_id=document.id, author_id=user.id, text=text.strip())
    db.add(comment)
    db.commit()
    db.refresh(comment)
    log_action(db, user, "comment_added", "document", document.id, text[:100])
    return comment


def visible_documents_query(db: Session, user: User):
    query = db.query(Document)
    if user.role == UserRole.ADMIN:
        return query
    if user.role == UserRole.STUDENT:
        return query.filter(Document.owner_id == user.id)
    if user.role == UserRole.GROUP_LEADER:
        return query.filter((Document.owner_id == user.id) | (Document.group_id == user.group_id))
    if user.role == UserRole.TEACHER:
        return query.join(Course, Document.course_id == Course.id).filter(Course.teacher_id == user.id)
    return query.filter(Document.owner_id == user.id)
