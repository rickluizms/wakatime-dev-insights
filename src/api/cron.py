"""Endpoint invocado diariamente pelo Vercel Cron."""

import os
import secrets
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Header, HTTPException

from core.config import WAKATIME_OAUTH_TOKEN
from src.orchestrator.orchestrator import WakaTimeOrchestrator

router = APIRouter()


@router.get("/internal/cron/daily", include_in_schema=False)
def run_daily_extraction(authorization: str | None = Header(default=None)) -> dict:
    cron_secret = os.getenv("CRON_SECRET")
    if not cron_secret or not authorization or not secrets.compare_digest(
        authorization, f"Bearer {cron_secret}"
    ):
        raise HTTPException(status_code=401, detail="Unauthorized")

    if not WAKATIME_OAUTH_TOKEN or WAKATIME_OAUTH_TOKEN.startswith("waka_sec_"):
        raise HTTPException(status_code=503, detail="WakaTime OAuth token não configurado")

    target_date = datetime.now(ZoneInfo("America/Sao_Paulo")).date() - timedelta(days=1)
    orchestrator = WakaTimeOrchestrator(access_token=WAKATIME_OAUTH_TOKEN)
    if not orchestrator.extract_and_save(target_date):
        raise HTTPException(status_code=500, detail="Falha na extração diária")

    return {"status": "ok", "date": target_date.isoformat()}
