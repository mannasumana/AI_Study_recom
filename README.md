# StudySmart AI

Role-aware academic management and AI study recommendation platform.

## Run locally

Backend:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Frontend:

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. The API docs are at `http://localhost:8000/docs`.

Demo accounts: `student@demo.edu`, `faculty@demo.edu`, and `admin@demo.edu`; use password `demo123`.

