from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.document import Document
from app.models.user import User
from app.services.document_service import visible_documents_query

router = APIRouter(prefix="/api", tags=["api"])


@router.get("/health")
def health_check():
    return {"status": "ok", "service": "Student DocFlow"}


@router.get("/documents")
def api_documents(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    documents = visible_documents_query(db, user).order_by(Document.updated_at.desc()).all()
    return [
        {
            "id": doc.id,
            "title": doc.title,
            "document_type": doc.document_type,
            "status": doc.status.value,
            "owner": doc.owner.full_name if doc.owner else None,
            "course": doc.course.title if doc.course else None,
            "created_at": doc.created_at.isoformat(),
            "updated_at": doc.updated_at.isoformat(),
        }
        for doc in documents
    ]
