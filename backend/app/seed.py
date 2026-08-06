from datetime import date, timedelta
from sqlalchemy.orm import Session
from .models import User, Subject, Performance, Assignment
from .auth import hash_password

def seed(db: Session):
    if db.query(User).first(): return
    student = User(name="Aarav Sharma", email="student@demo.edu", password_hash=hash_password("demo123"), role="student", cgpa=7.42)
    faculty = User(name="Dr. Priya Menon", email="faculty@demo.edu", password_hash=hash_password("demo123"), role="faculty")
    admin = User(name="System Administrator", email="admin@demo.edu", password_hash=hash_password("demo123"), role="admin")
    db.add_all([student, faculty, admin]); db.flush()
    subjects = [Subject(code="CS301", name="Database Management Systems", credits=4, faculty="Dr. Priya Menon"), Subject(code="CS302", name="Operating Systems", credits=4, faculty="Prof. Rahul Das"), Subject(code="CS303", name="Computer Networks", credits=3, faculty="Dr. Neha Rao"), Subject(code="CS304", name="Data Structures", credits=4, faculty="Prof. Amit Shah")]
    db.add_all(subjects); db.flush()
    values = [(68, 62, 58, 60), (82, 78, 74, 80), (71, 65, 61, 63), (91, 88, 85, 90)]
    db.add_all([Performance(student_id=student.id, subject_id=s.id, attendance=v[0], internal=v[1], midterm=v[2], quiz=v[3]) for s, v in zip(subjects, values)])
    db.add_all([Assignment(title="SQL Normalization Case Study", subject="Database Management Systems", deadline=date.today()+timedelta(days=2)), Assignment(title="CPU Scheduling Lab", subject="Operating Systems", deadline=date.today()+timedelta(days=5)), Assignment(title="Network Protocol Quiz", subject="Computer Networks", deadline=date.today()+timedelta(days=8), status="submitted")])
    db.commit()

