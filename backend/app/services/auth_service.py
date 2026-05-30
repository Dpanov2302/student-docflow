from sqlalchemy.orm import Session
from app.core.security import get_password_hash, verify_password
from app.models.user import User, UserRole


def get_user_by_email(db: Session, email: str) -> User | None:
    return db.query(User).filter(User.email == email.lower().strip()).first()


def authenticate_user(db: Session, email: str, password: str) -> User | None:
    user = get_user_by_email(db, email)
    if not user or not verify_password(password, user.hashed_password):
        return None
    return user


def create_user(
    db: Session,
    email: str,
    full_name: str,
    password: str,
    role: UserRole = UserRole.STUDENT,
    group_id: int | None = None,
) -> User:
    user = User(
        email=email.lower().strip(),
        full_name=full_name.strip(),
        hashed_password=get_password_hash(password),
        role=role,
        group_id=group_id,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
