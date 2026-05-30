from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.core.config import get_settings
from app.db.session import Base, SessionLocal, engine
from app.models import *  # noqa: F401,F403 - registers SQLAlchemy models
from app.routers import admin, api, auth, documents, pages
from app.services.bootstrap import bootstrap_data

settings = get_settings()

app = FastAPI(title=settings.APP_NAME, version="1.0.0")
templates = Jinja2Templates(directory="app/templates")
app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)
    db: Session = SessionLocal()
    try:
        bootstrap_data(db)
    finally:
        db.close()


@app.exception_handler(401)
def unauthorized_handler(request: Request, exc):
    return RedirectResponse(url="/login")


@app.exception_handler(403)
def forbidden_handler(request: Request, exc):
    return templates.TemplateResponse("error.html", {"request": request, "status_code": 403, "message": "Недостаточно прав"}, status_code=403)


@app.exception_handler(404)
def not_found_handler(request: Request, exc):
    return templates.TemplateResponse("error.html", {"request": request, "status_code": 404, "message": "Страница или объект не найден"}, status_code=404)


app.include_router(pages.router)
app.include_router(auth.router)
app.include_router(documents.router)
app.include_router(admin.router)
app.include_router(api.router)
