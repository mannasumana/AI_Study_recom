from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from sqlalchemy import func
from .database import Base, engine, get_db, SessionLocal
from .models import User, Subject, Performance, Assignment
from .auth import create_token, verify_password, hash_password, current_user, require_roles
from .seed import seed
from .services.recommendations import build_recommendations

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal(); seed(db); db.close()
    yield

app = FastAPI(title="StudySmart AI API", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

class Credentials(BaseModel): email: EmailStr; password: str
class Register(Credentials): name: str; role: str = "student"

@app.get("/health")
def health(): return {"status": "healthy"}

@app.post("/auth/login")
def login(payload: Credentials, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.password_hash): raise HTTPException(status_code=401, detail="Incorrect email or password")
    return {"access_token": create_token(user), "token_type": "bearer", "user": user}

@app.post("/auth/register")
def register(payload: Register, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == payload.email).first(): raise HTTPException(status_code=409, detail="Email already registered")
    user = User(name=payload.name, email=payload.email, password_hash=hash_password(payload.password), role=payload.role)
    db.add(user); db.commit(); db.refresh(user)
    return {"access_token": create_token(user), "token_type": "bearer", "user": user}

@app.get("/students/me")
def profile(user: User = Depends(current_user)): return user

@app.get("/students/dashboard")
def student_dashboard(user: User = Depends(require_roles("student")), db: Session = Depends(get_db)):
    records = db.query(Performance, Subject).join(Subject).filter(Performance.student_id == user.id).all()
    assignments = db.query(Assignment).order_by(Assignment.deadline).all()
    attendance = sum(p.attendance for p, _ in records) / len(records) if records else 0
    return {"student": user, "metrics": {"attendance": round(attendance, 1), "cgpa": user.cgpa, "pending_assignments": len([a for a in assignments if a.status == "pending"]), "study_hours": 11.5}, "subjects": [{"name": s.name, "attendance": p.attendance, "marks": round(p.internal*.35+p.midterm*.45+p.quiz*.2)} for p,s in records], "assignments": assignments, "recommendations": build_recommendations([type("R", (), {**p.__dict__, "subject":s})() for p,s in records])}

@app.get("/ai/recommendations")
def recommendations(user: User = Depends(require_roles("student")), db: Session = Depends(get_db)):
    records = db.query(Performance, Subject).join(Subject).filter(Performance.student_id == user.id).all()
    return build_recommendations([type("R", (), {**p.__dict__, "subject":s})() for p,s in records])

@app.post("/ai/chat")
def chat(message: dict, user: User = Depends(require_roles("student")), db: Session = Depends(get_db)):
    recs = recommendations(user, db)
    weakest = recs[0]["subject"] if recs else "your current course"
    return {"answer": f"For {weakest}, start with a 45-minute concept review, then solve 5 practice questions. Your next priority is attendance and consistent revision. Ask me for a topic-wise plan whenever you need one."}

@app.get("/faculty/dashboard")
def faculty_dashboard(user: User = Depends(require_roles("faculty", "admin")), db: Session = Depends(get_db)):
    return {"metrics": {"total_students": db.query(User).filter(User.role == "student").count(), "attendance_today": 84, "submissions": 27, "weak_students": 6}, "distribution": [{"range":"90-100","count":12},{"range":"75-89","count":28},{"range":"60-74","count":19},{"range":"<60","count":6}]}

@app.get("/admin/dashboard")
def admin_dashboard(user: User = Depends(require_roles("admin")), db: Session = Depends(get_db)):
    return {"metrics": {"students": db.query(User).filter(User.role == "student").count(), "faculty": db.query(User).filter(User.role == "faculty").count(), "average_cgpa": 7.42, "pass_rate": 91.4}, "departments": [{"name":"Computer Science","students":186},{"name":"Electronics","students":142},{"name":"Mechanical","students":118}]}
