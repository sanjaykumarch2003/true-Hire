import os
from fastapi import FastAPI, Request, Depends, Form
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
from sqlmodel import Session, select

from models import User, ScanRecord, init_db, get_session
from auth import hash_password, verify_password
from ml.predict import predict_job

app = FastAPI(title="TrueHire")

# Session cookie secret -- in production, set this via an environment variable.
app.add_middleware(SessionMiddleware, secret_key=os.getenv("SESSION_SECRET", "truehire-dev-secret-change-me"))

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

init_db()


# ---------- helpers ----------

def current_user(request: Request, session: Session) -> User | None:
    user_id = request.session.get("user_id")
    if not user_id:
        return None
    return session.get(User, user_id)


def build_stats(session: Session, user_id: int):
    all_records = session.exec(select(ScanRecord).where(ScanRecord.user_id == user_id)).all()
    total = len(all_records)
    fake_count = sum(1 for r in all_records if r.verdict == "Fake")
    real_count = total - fake_count
    flag_rate = round((fake_count / total) * 100, 1) if total else 0
    return {"total": total, "fake_count": fake_count, "real_count": real_count, "flag_rate": flag_rate}


# ---------- routes ----------

@app.get("/", response_class=HTMLResponse)
def landing(request: Request, session: Session = Depends(get_session)):
    if current_user(request, session):
        return RedirectResponse("/dashboard", status_code=302)
    return templates.TemplateResponse(request, "landing.html", {})


@app.get("/signup", response_class=HTMLResponse)
def signup_form(request: Request):
    return templates.TemplateResponse(request, "signup.html", {"error": None})


@app.post("/signup", response_class=HTMLResponse)
def signup_submit(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    session: Session = Depends(get_session),
):
    existing = session.exec(select(User).where(User.username == username)).first()
    if existing:
        return templates.TemplateResponse(
            request, "signup.html", {"error": "Username already exists."}
        )
    user = User(username=username, password_hash=hash_password(password))
    session.add(user)
    session.commit()
    return RedirectResponse("/login?created=1", status_code=302)


@app.get("/login", response_class=HTMLResponse)
def login_form(request: Request, created: int = 0):
    message = "Account created! Please log in." if created else None
    return templates.TemplateResponse(request, "login.html", {"error": None, "message": message})


@app.post("/login", response_class=HTMLResponse)
def login_submit(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    session: Session = Depends(get_session),
):
    user = session.exec(select(User).where(User.username == username)).first()
    if not user or not verify_password(password, user.password_hash):
        return templates.TemplateResponse(
            request, "login.html", {"error": "Invalid username or password.", "message": None}
        )
    request.session["user_id"] = user.id
    return RedirectResponse("/dashboard", status_code=302)


@app.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/", status_code=302)


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request, session: Session = Depends(get_session)):
    user = current_user(request, session)
    if not user:
        return RedirectResponse("/login", status_code=302)

    records = session.exec(
        select(ScanRecord).where(ScanRecord.user_id == user.id).order_by(ScanRecord.timestamp.desc()).limit(10)
    ).all()

    return templates.TemplateResponse(request, "dashboard.html", {
        "user": user,
        "history": records,
        "stats": build_stats(session, user.id),
        "result": None,
    })


@app.post("/dashboard", response_class=HTMLResponse)
def dashboard_scan(
    request: Request,
    job_text: str = Form(...),
    session: Session = Depends(get_session),
):
    user = current_user(request, session)
    if not user:
        return RedirectResponse("/login", status_code=302)

    label, confidence = predict_job(job_text)

    record = ScanRecord(user_id=user.id, job_text=job_text, verdict=label, confidence=confidence)
    session.add(record)
    session.commit()

    records = session.exec(
        select(ScanRecord).where(ScanRecord.user_id == user.id).order_by(ScanRecord.timestamp.desc()).limit(10)
    ).all()

    return templates.TemplateResponse(request, "dashboard.html", {
        "user": user,
        "history": records,
        "stats": build_stats(session, user.id),
        "result": {"label": label, "confidence": confidence},
    })


@app.get("/dashboard/delete/{record_id}")
def delete_record(record_id: int, request: Request, session: Session = Depends(get_session)):
    user = current_user(request, session)
    if not user:
        return RedirectResponse("/login", status_code=302)
    record = session.get(ScanRecord, record_id)
    if record and record.user_id == user.id:
        session.delete(record)
        session.commit()
    return RedirectResponse("/dashboard", status_code=302)
