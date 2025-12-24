# app/routers/job_portal.py
from fastapi import APIRouter, WebSocket, HTTPException
from fastapi.responses import JSONResponse
import requests, os, json
from dotenv import load_dotenv

load_dotenv()
router = APIRouter()

# In-memory jobs storage
jobs_db = []
connections = []

# LinkedIn API setup (demo / hypothetical)
LINKEDIN_API_KEY = os.getenv("LINKEDIN_API_KEY")  # put in .env
LINKEDIN_API_URL = "https://api.linkedin.com/v2/jobSearch"  # example URL

# Fetch jobs from LinkedIn API (demo / free)
def fetch_linkedin_jobs(query=""):
    headers = {"Authorization": f"Bearer {LINKEDIN_API_KEY}"}
    params = {"keywords": query, "count": 10}
    try:
        res = requests.get(LINKEDIN_API_URL, headers=headers, params=params)
        if res.status_code == 200:
            jobs = res.json().get("elements", [])
            return [
                {"id": str(j["id"]), "title": j.get("title", ""), "company": j.get("companyName", "")}
                for j in jobs
            ]
        print("LinkedIn API returned:", res.status_code, res.text)
        return []
    except Exception as e:
        print("LinkedIn API Error:", e)
        return []

# API to get all jobs
@router.get("/jobs")
async def get_jobs():
    # Merge LinkedIn jobs with local jobs
    linkedin_jobs = fetch_linkedin_jobs()
    all_jobs = linkedin_jobs + jobs_db
    return all_jobs

# API to add a job manually
@router.post("/jobs/add")
async def add_job(job: dict):
    if not job.get("id") or not job.get("title") or not job.get("company"):
        raise HTTPException(status_code=400, detail="Missing job fields")
    jobs_db.append(job)
    # Broadcast to WebSocket clients
    for ws in connections:
        try:
            await ws.send_text(json.dumps(job))
        except:
            pass
    return JSONResponse({"status": "success", "job": job})

# Endpoint to apply for a job
@router.post("/jobs/{job_id}/apply")
async def apply_job(job_id: str, applicant: dict):
    if not applicant.get("applicant_name") or not applicant.get("email"):
        raise HTTPException(status_code=400, detail="Missing applicant fields")
    # Here you can save applications to DB
    print(f"New application for job {job_id}: {applicant}")
    return {"status": "success", "job_id": job_id, "applicant": applicant}

# WebSocket for real-time job updates
@router.websocket("/ws/jobs")
async def websocket_jobs(ws: WebSocket):
    await ws.accept()
    connections.append(ws)
    try:
        while True:
            await ws.receive_text()  
    except:
        connections.remove(ws)
