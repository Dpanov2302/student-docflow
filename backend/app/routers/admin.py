from fastapi import APIRouter, Depends, Form, Request, status
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.core.deps import require_roles
from app.db.session import get_db
from app.models.course import Course
from app.models.study_group import StudyGroup
from app.models.user import User, UserRole
from app.services.audit_service import log_action

router = APIRouter(prefix="/admin", tags=["admin"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/users")
def users_page(request: Request, db: Session = Depends(get_db), user: User = Depends(require_roles(UserRole.ADMIN))):
    users = db.query(User).order_by(User.id.asc()).all()
    return templates.TemplateResponse("admin/users.html", {"request": request, "user": user, "users": users})


@router.get("/groups")
def groups_page(request: Request, db: Session = Depends(get_db), user: User = Depends(require_roles(UserRole.ADMIN))):
    groups = db.query(StudyGroup).order_by(StudyGroup.name).all()
    return templates.TemplateResponse("admin/groups.html", {"request": request, "user": user, "groups": groups})


@router.post("/groups")
def create_group(
    name: str = Form(...),
    institute: str = Form("Институт информационных технологий"),
    course_year: int = Form(3),
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(UserRole.ADMIN)),
):
    group = StudyGroup(name=name.strip(), institute=institute.strip(), course_year=course_year)
    db.add(group)
    db.commit()
    log_action(db, user, "group_created", "group", group.id, group.name)
    return RedirectResponse(url="/admin/groups", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/courses")
def courses_page(request: Request, db: Session = Depends(get_db), user: User = Depends(require_roles(UserRole.ADMIN))):
    courses = db.query(Course).order_by(Course.title).all()
    groups = db.query(StudyGroup).order_by(StudyGroup.name).all()
    teachers = db.query(User).filter(User.role == UserRole.TEACHER).order_by(User.full_name).all()
    return templates.TemplateResponse(
        "admin/courses.html",
        {"request": request, "user": user, "courses": courses, "groups": groups, "teachers": teachers},
    )


@router.post("/courses")
def create_course(
    title: str = Form(...),
    semester: str = Form("6 семестр"),
    group_id: int = Form(...),
    teacher_id: int | None = Form(None),
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(UserRole.ADMIN)),
):
    course = Course(title=title.strip(), semester=semester.strip(), group_id=group_id, teacher_id=teacher_id)
    db.add(course)
    db.commit()
    log_action(db, user, "course_created", "course", course.id, course.title)
    return RedirectResponse(url="/admin/courses", status_code=status.HTTP_303_SEE_OTHER)
