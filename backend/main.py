import os
import uuid
import asyncio
import traceback
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from fastapi import FastAPI, BackgroundTasks, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

from services.voiceover import generate_voiceovers_for_sections
from services.script_generator import generate_script
from services.stickman_generator import generate_images_for_sections
from services.video_assembler import assemble_video

app = FastAPI(title="YTAuto API")


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    traceback.print_exc()
    return JSONResponse(status_code=500, content={"detail": str(exc)})


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

OUTPUTS_DIR = Path(__file__).parent / "outputs"
OUTPUTS_DIR.mkdir(exist_ok=True)

jobs: dict[str, dict] = {}
executor = ThreadPoolExecutor(max_workers=2)


class Section(BaseModel):
    rank: int
    label: str
    narration: str


class ManualScriptRequest(BaseModel):
    title: str
    sections: list[Section]
    voice: str = "male_us"


class ScriptRequest(BaseModel):
    topic: str
    template: str = "pov_ranking"
    num_sections: int = 5
    voice: str = "male_us"


class GenerateRequest(BaseModel):
    job_id: str
    sections: list[dict]
    voice: str = "male_us"


@app.post("/api/create-job")
async def create_job(req: ManualScriptRequest):
    job_id = str(uuid.uuid4())
    jobs[job_id] = {
        "status": "script_ready",
        "title": req.title,
        "sections": [s.model_dump() for s in req.sections],
        "voice": req.voice,
    }
    return {"job_id": job_id}


@app.post("/api/generate-script")
async def api_generate_script(req: ScriptRequest):
    script = generate_script(req.topic, req.template, req.num_sections)
    job_id = str(uuid.uuid4())
    jobs[job_id] = {
        "status": "script_ready",
        "title": script["title"],
        "sections": script["sections"],
        "voice": req.voice,
    }
    return {"job_id": job_id, "script": script}


@app.post("/api/generate-video")
async def api_generate_video(req: GenerateRequest, background_tasks: BackgroundTasks):
    if req.job_id not in jobs:
        return JSONResponse(status_code=404, content={"detail": "Job not found"})

    jobs[req.job_id]["status"] = "generating"
    jobs[req.job_id]["progress"] = 0
    jobs[req.job_id]["step"] = "Starting..."

    background_tasks.add_task(run_pipeline, req.job_id, req.sections, req.voice)
    return {"job_id": req.job_id, "status": "generating"}


async def run_pipeline(job_id: str, sections: list, voice: str):
    job_dir = OUTPUTS_DIR / job_id
    job_dir.mkdir(exist_ok=True)

    try:
        jobs[job_id]["step"] = "Generating voiceovers..."
        jobs[job_id]["progress"] = 10
        audio_paths = await generate_voiceovers_for_sections(sections, str(job_dir), voice)

        jobs[job_id]["step"] = "Animating stickman..."
        jobs[job_id]["progress"] = 40
        image_paths = await generate_images_for_sections(sections, "stickman", str(job_dir), audio_paths)

        jobs[job_id]["step"] = "Assembling video..."
        jobs[job_id]["progress"] = 70

        output_path = str(job_dir / "final.mp4")

        def on_progress(done, total):
            jobs[job_id]["progress"] = 70 + int((done / total) * 25)

        loop = asyncio.get_running_loop()
        await loop.run_in_executor(
            executor,
            assemble_video,
            image_paths,
            audio_paths,
            output_path,
            on_progress,
        )

        jobs[job_id]["status"] = "done"
        jobs[job_id]["progress"] = 100
        jobs[job_id]["step"] = "Complete!"
        jobs[job_id]["output_path"] = output_path

    except Exception as e:
        traceback.print_exc()
        jobs[job_id]["status"] = "error"
        jobs[job_id]["error"] = str(e)


@app.get("/api/job/{job_id}")
def get_job_status(job_id: str):
    if job_id not in jobs:
        return JSONResponse(status_code=404, content={"detail": "Job not found"})
    job = jobs[job_id]
    return {
        "job_id": job_id,
        "status": job.get("status"),
        "progress": job.get("progress", 0),
        "step": job.get("step", ""),
        "error": job.get("error"),
    }


@app.get("/api/download/{job_id}")
def download_video(job_id: str):
    if job_id not in jobs:
        return JSONResponse(status_code=404, content={"detail": "Job not found"})
    job = jobs[job_id]
    if job.get("status") != "done":
        return JSONResponse(status_code=400, content={"detail": "Video not ready"})
    output_path = job.get("output_path")
    if not output_path or not os.path.exists(output_path):
        return JSONResponse(status_code=404, content={"detail": "File not found"})
    return FileResponse(output_path, media_type="video/mp4", filename="video.mp4")
