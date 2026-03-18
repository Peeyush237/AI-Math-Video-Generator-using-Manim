import asyncio
import os
import uuid
from datetime import datetime, timezone
from typing import Any

from dotenv import load_dotenv
from fastapi import BackgroundTasks, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from graph import build_graph

load_dotenv()

groq_key = os.getenv("GROQ_API_KEY", "").strip()
if not groq_key:
    raise RuntimeError("GROQ_API_KEY is missing. Get a free key from https://console.groq.com and add it to your .env file.")


frontend_origin = os.getenv("FRONTEND_ORIGIN", "http://localhost:3000")

app = FastAPI(title="TheoremExplain API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[frontend_origin, "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

job_status: dict[str, dict] = {}
job_logs: dict[str, list[dict[str, Any]]] = {}


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _append_log(job_id: str, event: str, message: str, data: dict[str, Any] | None = None):
    logs = job_logs.setdefault(job_id, [])
    logs.append(
        {
            "ts": _now_iso(),
            "event": event,
            "message": message,
            "data": data or {},
        }
    )
    if len(logs) > 500:
        del logs[:-500]


def _initial_state(job_id: str, pdf_path: str) -> dict:
    return {
        "pdf_path": pdf_path,
        "job_id": job_id,
        "extracted_theorems": [],
        "script": {},
        "manim_code": "",
        "manim_error": None,
        "render_attempts": 0,
        "rendered_video_path": None,
        "audio_path": None,
        "final_video_path": None,
        "error": None,
        "status": "extracting",
    }


@app.post("/generate-video/")
async def generate_video(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    if file.content_type not in {"application/pdf", "application/octet-stream"}:
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    job_id = str(uuid.uuid4())[:8]
    os.makedirs("./uploads", exist_ok=True)
    pdf_path = f"./uploads/{job_id}.pdf"

    with open(pdf_path, "wb") as f:
        f.write(await file.read())

    job_logs[job_id] = []
    job_status[job_id] = {"status": "extracting", "video_url": None, "error": None}
    _append_log(
        job_id,
        "upload_received",
        "PDF received and queued for processing",
        {"filename": file.filename or f"{job_id}.pdf", "pdf_path": pdf_path},
    )

    background_tasks.add_task(run_pipeline, job_id, pdf_path)

    return {"job_id": job_id, "status": "extracting"}


@app.get("/status/{job_id}")
async def get_status(job_id: str):
    return job_status.get(job_id, {"status": "failed", "error": "Job not found", "video_url": None})


@app.get("/health")
async def health_check():
    return {
        "status": "ok",
        "service": "theoremexplain-backend",
        "time_utc": _now_iso(),
        "renderer_mode": os.getenv("RENDER_MODE", "local").strip().lower(),
        "gemini_configured": bool(gemini_key),
    }


@app.get("/logs/{job_id}")
async def get_job_logs(job_id: str, limit: int = 200):
    if job_id not in job_logs:
        raise HTTPException(status_code=404, detail="Job not found")

    safe_limit = min(max(limit, 1), 500)
    logs = job_logs[job_id][-safe_limit:]
    return {
        "job_id": job_id,
        "count": len(logs),
        "logs": logs,
    }


@app.get("/video/{job_id}")
async def get_video(job_id: str):
    path = f"./outputs/{job_id}/final_output.mp4"
    if os.path.exists(path):
        return FileResponse(path, media_type="video/mp4", filename="theorem_video.mp4")
    raise HTTPException(status_code=404, detail="Video not ready yet")


async def run_pipeline(job_id: str, pdf_path: str):
    graph = build_graph()
    initial_state = _initial_state(job_id, pdf_path)
    _append_log(job_id, "pipeline_started", "Pipeline execution started", {"pdf_path": pdf_path})

    try:
        final = None
        prev_status = None
        async for current in graph.astream(initial_state, stream_mode="values"):
            final = current
            current_status = current.get("status", "extracting")
            current_error = current.get("error")

            if current_status != prev_status:
                _append_log(
                    job_id,
                    "status_changed",
                    f"Job status changed to {current_status}",
                    {
                        "status": current_status,
                        "render_attempts": current.get("render_attempts", 0),
                        "has_manim_error": bool(current.get("manim_error")),
                    },
                )
                prev_status = current_status

            if current.get("manim_error"):
                _append_log(
                    job_id,
                    "manim_error",
                    "Manim render attempt failed",
                    {
                        "render_attempts": current.get("render_attempts", 0),
                        "error_tail": str(current.get("manim_error", ""))[-800:],
                    },
                )

            if current_error:
                _append_log(
                    job_id,
                    "agent_error",
                    "Agent reported an error",
                    {"error": str(current_error)},
                )

            job_status[job_id] = {
                "status": current_status,
                "video_url": f"/video/{job_id}" if current_status == "done" else None,
                "error": current_error,
            }

        if final is None:
            final = await graph.ainvoke(initial_state)

        job_status[job_id] = {
            "status": final.get("status", "failed"),
            "video_url": f"/video/{job_id}" if final.get("status") == "done" else None,
            "error": final.get("error"),
        }
        _append_log(
            job_id,
            "pipeline_finished",
            "Pipeline execution completed",
            {
                "status": final.get("status", "failed"),
                "video_ready": final.get("status") == "done",
                "error": final.get("error"),
            },
        )
    except Exception as e:
        _append_log(job_id, "pipeline_exception", "Unhandled pipeline exception", {"error": str(e)})
        job_status[job_id] = {"status": "failed", "error": str(e), "video_url": None}
