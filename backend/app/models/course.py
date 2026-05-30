from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.session import Base


class Course(Base):
    __tablename__ = "courses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    semester: Mapped[str] = mapped_column(String(50), default="6 семестр")
    group_id: Mapped[int] = mapped_column(ForeignKey("study_groups.id"), nullable=False)
    teacher_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)

    group = relationship("StudyGroup", back_populates="courses")
    teacher = relationship("User")
    documents = relationship("Document", back_populates="course")
