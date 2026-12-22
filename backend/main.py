
import os
import json
import urllib.request
import urllib.error

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime

app = FastAPI(
    title="OMNIA CORE",
    description="Multi-Agent AI Intelligence Engine",
    version="0.2.0"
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
        "version": "0.2.0"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "engine": "OMNIA CORE",
        "ai_engine": (
            "Qwen configured"
            if os.getenv("QWEN_API_KEY")
            else "Not configured"
        ),
        "timestamp": datetime.utcnow().isoformat()
    }


def ask_qwen(task: str):

    api_key = os.getenv("QWEN_API_KEY")
    base_url = os.getenv("QWEN_BASE_URL", "").rstrip("/")
    model = os.getenv("QWEN_MODEL", "")

    if not api_key or not base_url or not model:
        raise HTTPException(
            status_code=503,
            detail="Konfigurasi Qwen belum lengkap."
        )

    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": (
                    "Kamu adalah OMNIA AI, asisten "
                    "kecerdasan buatan yang membantu "
                    "pengguna menyelesaikan tugas "
                    "dengan jelas dan terstruktur. "
                    "Jawab menggunakan bahasa pengguna."
                )
            },
            {
                "role": "user",
                "content": task
            }
        ],
        "temperature": 0.7
    }

    request = urllib.request.Request(
        base_url + "/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": "Bearer " + api_key,
            "Content-Type": "application/json"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(
            request, timeout=45
        ) as response:
            data = json.loads(
                response.read().decode("utf-8")
            )

        answer = data["choices"][0]["message"]["content"]

        return answer

    except urllib.error.HTTPError as error:
        raise HTTPException(
            status_code=502,
            detail="Qwen API error: HTTP "
            + str(error.code)
        )

    except urllib.error.URLError:
        raise HTTPException(
            status_code=502,
            detail="Tidak dapat menghubungi Qwen."
        )

    except (KeyError, IndexError, ValueError):
        raise HTTPException(
            status_code=502,
            detail="Format respons Qwen tidak valid."
        )


@app.post("/task")
def receive_task(request: TaskRequest):

    task = request.task.strip()

    if not task:
        raise HTTPException(
            status_code=400,
            detail="Perintah tidak boleh kosong."
        )

    # Pertahankan perilaku backend lama
    if not os.getenv("QWEN_API_KEY"):
        return {
            "success": True,
            "project": "OMNIA AI",
            "task": task,
            "status": "received",
            "message": (
                "Perintah diterima. "
                "AI Engine belum dihubungkan."
            )
        }

    answer = ask_qwen(task)

    return {
        "success": True,
        "project": "OMNIA AI",
        "engine": "Qwen",
        "task": task,
        "status": "completed",
        "response": answer
    }
