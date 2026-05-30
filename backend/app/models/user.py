import enum
from sqlalchemy import Boolean, Enum, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.session import Base


class UserRole(str, enum.Enum):
    STUDENT = "student"
    GROUP_LEADER = "group_leader"
    TEACHER = "teacher"
    ADMIN = "admin"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), nullable=False, default=UserRole.STUDENT)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    group_id: Mapped[int | None] = mapped_column(ForeignKey("study_groups.id"), nullable=True)

    group = relationship("StudyGroup", back_populates="users")
    documents = relationship("Document", back_populates="owner", foreign_keys="Document.owner_id")
    reviewed_documents = relationship("Document", back_populates="reviewer", foreign_keys="Document.reviewer_id")
    comments = relationship("DocumentComment", back_populates="author")
