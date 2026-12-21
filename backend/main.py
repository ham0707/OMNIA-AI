
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime

app = FastAPI(
    title="OMNIA CORE",
    description="Multi-Agent AI Intelligence Engine",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

class TaskRequest(BaseModel):
    task: str

@app.get("/")
def home():
    return {
        "system": "OMNIA CORE",
        "status": "online",
        "version": "0.1.0"
    }

@app.get("/health")
def health():
    return {
        "status": "healthy",
        "engine": "OMNIA CORE",
        "timestamp": datetime.utcnow().isoformat()
    }

@app.post("/task")
def receive_task(request: TaskRequest):
    task = request.task.strip()

    if not task:
        return {
            "success": False,
            "message": "Perintah tidak boleh kosong."
        }

    return {
        "success": True,
        "project": "OMNIA AI",
        "task": task,
        "status": "received",
        "message": "Perintah berhasil diterima. AI Engine belum dihubungkan."
    }
