from sqlalchemy.orm import Session
from app.core.config import get_settings
from app.core.security import get_password_hash
from app.models.course import Course
from app.models.study_group import StudyGroup
from app.models.user import User, UserRole

settings = get_settings()


def bootstrap_data(db: Session) -> None:
    admin = db.query(User).filter(User.email == settings.FIRST_SUPERUSER_EMAIL).first()
    if not admin:
        admin = User(
            email=settings.FIRST_SUPERUSER_EMAIL,
            full_name="Администратор системы",
            hashed_password=get_password_hash(settings.FIRST_SUPERUSER_PASSWORD),
            role=UserRole.ADMIN,
        )
        db.add(admin)
        db.commit()

    group = db.query(StudyGroup).filter(StudyGroup.name == "ИКБО-12-23").first()
    if not group:
        group = StudyGroup(name="ИКБО-12-23", institute="Институт информационных технологий", course_year=3)
        db.add(group)
        db.commit()
        db.refresh(group)

    teacher = db.query(User).filter(User.email == "teacher@example.com").first()
    if not teacher:
        teacher = User(
            email="teacher@example.com",
            full_name="Рачков Андрей Владимирович",
            hashed_password=get_password_hash("teacher12345"),
            role=UserRole.TEACHER,
        )
        db.add(teacher)
        db.commit()
        db.refresh(teacher)

    student = db.query(User).filter(User.email == "student@example.com").first()
    if not student:
        student = User(
            email="student@example.com",
            full_name="Панов Дмитрий Юрьевич",
            hashed_password=get_password_hash("student12345"),
            role=UserRole.STUDENT,
            group_id=group.id,
        )
        db.add(student)
        db.commit()

    leader = db.query(User).filter(User.email == "leader@example.com").first()
    if not leader:
        leader = User(
            email="leader@example.com",
            full_name="Староста группы ИКБО-12-23",
            hashed_password=get_password_hash("leader12345"),
            role=UserRole.GROUP_LEADER,
            group_id=group.id,
        )
        db.add(leader)
        db.commit()

    course = db.query(Course).filter(Course.title == "Бэкенд-разработка", Course.group_id == group.id).first()
    if not course:
        course = Course(title="Бэкенд-разработка", semester="6 семестр", group_id=group.id, teacher_id=teacher.id)
        db.add(course)
        db.commit()
