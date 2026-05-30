from fastapi import APIRouter, Depends, Form, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.core.security import create_access_token
from app.db.session import get_db
from app.models.study_group import StudyGroup
from app.models.user import UserRole
from app.services.auth_service import authenticate_user, create_user, get_user_by_email
from app.services.audit_service import log_action

router = APIRouter(tags=["auth"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse("auth/login.html", {"request": request})


@router.post("/login")
def login(request: Request, email: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = authenticate_user(db, email, password)
    if not user:
        return templates.TemplateResponse(
            "auth/login.html",
            {"request": request, "error": "Неверная почта или пароль"},
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    token = create_access_token(user.id)
    response = RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)
    response.set_cookie("access_token", f"Bearer {token}", httponly=True, samesite="lax")
    log_action(db, user, "login", "user", user.id, "Вход в систему")
    return response


@router.get("/register", response_class=HTMLResponse)
def register_page(request: Request, db: Session = Depends(get_db)):
    groups = db.query(StudyGroup).order_by(StudyGroup.name).all()
    return templates.TemplateResponse("auth/register.html", {"request": request, "groups": groups, "roles": UserRole})


@router.post("/register")
def register(
    request: Request,
    full_name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    role: UserRole = Form(UserRole.STUDENT),
    group_id: int | None = Form(None),
    db: Session = Depends(get_db),
):
    groups = db.query(StudyGroup).order_by(StudyGroup.name).all()
    if get_user_by_email(db, email):
        return templates.TemplateResponse(
            "auth/register.html",
            {"request": request, "groups": groups, "roles": UserRole, "error": "Пользователь с такой почтой уже существует"},
            status_code=400,
        )
    if len(password) < 8:
        return templates.TemplateResponse(
            "auth/register.html",
            {"request": request, "groups": groups, "roles": UserRole, "error": "Пароль должен содержать минимум 8 символов"},
            status_code=400,
        )

    if role == UserRole.ADMIN:
        role = UserRole.STUDENT
    user = create_user(db, email=email, full_name=full_name, password=password, role=role, group_id=group_id)
    log_action(db, user, "register", "user", user.id, "Регистрация пользователя")
    return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/logout")
def logout():
    response = RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)
    response.delete_cookie("access_token")
    return response
