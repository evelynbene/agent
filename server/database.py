"""Supabase REST API 클라이언트 (httpx 기반, 의존성 최소화).

Supabase 대시보드 → SQL Editor에서 아래 DDL을 먼저 실행하세요:

  CREATE TABLE evaluations (
    id                    UUID        DEFAULT gen_random_uuid() PRIMARY KEY,
    problem_text          TEXT        NOT NULL,
    domain                TEXT        DEFAULT 'auto',
    judge_a_score         INTEGER,
    judge_a_solution      TEXT,
    judge_a_difficulty    JSONB,
    judge_a_suggestions   JSONB,
    judge_b_score         INTEGER,
    judge_b_solution      TEXT,
    judge_b_difficulty    JSONB,
    judge_b_suggestions   JSONB,
    score_gap             INTEGER,
    recommended_target    TEXT,
    gap_interpretation    TEXT,
    common_suggestions    JSONB,
    problem_quality_notes TEXT,
    elapsed_seconds       FLOAT,
    created_at            TIMESTAMPTZ DEFAULT NOW()
  );
"""
import os
from typing import Optional
import httpx


def _headers() -> dict:
    key = os.environ.get("SUPABASE_ANON_KEY", "")
    return {
        "apikey": key,
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        "Prefer": "return=representation",
    }


def _base() -> Optional[str]:
    url = os.environ.get("SUPABASE_URL", "").rstrip("/")
    return f"{url}/rest/v1" if url else None


def save_evaluation(report) -> Optional[dict]:
    base = _base()
    if not base:
        return None

    row = {
        "problem_text":          report.problem_summary,
        "judge_a_score":         report.judge_a.difficulty.score,
        "judge_a_solution":      report.judge_a.solution,
        "judge_a_difficulty":    report.judge_a.difficulty.model_dump(),
        "judge_a_suggestions":   [s.model_dump() for s in report.judge_a.suggestions],
        "judge_b_score":         report.judge_b.difficulty.score,
        "judge_b_solution":      report.judge_b.solution,
        "judge_b_difficulty":    report.judge_b.difficulty.model_dump(),
        "judge_b_suggestions":   [s.model_dump() for s in report.judge_b.suggestions],
        "score_gap":             report.consolidated.score_gap,
        "recommended_target":    report.consolidated.recommended_target,
        "gap_interpretation":    report.consolidated.gap_interpretation,
        "common_suggestions":    report.consolidated.common_suggestions,
        "problem_quality_notes": report.consolidated.problem_quality_notes,
        "elapsed_seconds":       report.elapsed_seconds,
    }

    try:
        resp = httpx.post(
            f"{base}/evaluations",
            json=row,
            headers=_headers(),
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
        return data[0] if isinstance(data, list) and data else None
    except Exception:
        return None


def get_evaluations(limit: int = 20) -> list[dict]:
    base = _base()
    if not base:
        return []

    try:
        resp = httpx.get(
            f"{base}/evaluations",
            params={
                "select": "id,problem_text,judge_a_score,judge_b_score,score_gap,recommended_target,elapsed_seconds,created_at",
                "order": "created_at.desc",
                "limit": limit,
            },
            headers=_headers(),
            timeout=10,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception:
        return []


def get_evaluation_by_id(eval_id: str) -> Optional[dict]:
    base = _base()
    if not base:
        return None

    try:
        resp = httpx.get(
            f"{base}/evaluations",
            params={"id": f"eq.{eval_id}", "select": "*"},
            headers=_headers(),
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
        return data[0] if data else None
    except Exception:
        return None
