from sqlalchemy.orm import Session
from app.models.audit import AuditLog
from app.models.user import User


def log_action(db: Session, user: User | None, action: str, entity: str, entity_id: int | None = None, details: str | None = None) -> None:
    entry = AuditLog(
        user_id=user.id if user else None,
        action=action,
        entity=entity,
        entity_id=entity_id,
        details=details,
    )
    db.add(entry)
    db.commit()
