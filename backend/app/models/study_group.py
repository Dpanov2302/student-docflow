from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.session import Base


class StudyGroup(Base):
    __tablename__ = "study_groups"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    institute: Mapped[str] = mapped_column(String(255), default="Институт информационных технологий")
    course_year: Mapped[int] = mapped_column(Integer, default=3)

    users = relationship("User", back_populates="group")
    courses = relationship("Course", back_populates="group")
    documents = relationship("Document", back_populates="group")
