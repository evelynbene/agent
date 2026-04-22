"""FastAPI 서버."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from pathlib import Path
_env = Path(__file__).parent.parent / ".env"
if _env.exists():
    try:
        from dotenv import load_dotenv
        load_dotenv(_env)
    except ImportError:
        pass

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from models.input import ProblemInput
from server.database import save_evaluation, get_evaluations, get_evaluation_by_id

app = FastAPI(title="AI 문제 평가 시스템", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

# 정적 파일 (웹 UI) 서빙
_public = Path(__file__).parent.parent / "public"
app.mount("/static", StaticFiles(directory=str(_public)), name="static")

@app.get("/")
def index():
    return FileResponse(str(_public / "index.html"))


class EvaluateRequest(BaseModel):
    problem: str = Field(..., min_length=10, max_length=4000)
    domain: str = "auto"
    context: str | None = None


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/evaluate")
async def evaluate(req: EvaluateRequest):
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="ANTHROPIC_API_KEY가 설정되지 않았습니다. .env 파일을 확인하세요."
        )

    try:
        from agents.orchestrator import Orchestrator
        problem = ProblemInput(
            problem=req.problem,
            domain=req.domain,
            context=req.context,
        )
        orchestrator = Orchestrator()
        report = await orchestrator.run(problem)
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))

    saved = save_evaluation(report)

    return {
        "id": saved["id"] if saved else None,
        "report": report.model_dump(),
    }


@app.get("/api/evaluations")
def list_evaluations(limit: int = 20):
    return get_evaluations(limit=min(limit, 50))


@app.get("/api/evaluations/{eval_id}")
def get_evaluation(eval_id: str):
    row = get_evaluation_by_id(eval_id)
    if row is None:
        raise HTTPException(status_code=404, detail="평가 결과를 찾을 수 없습니다.")
    return row
