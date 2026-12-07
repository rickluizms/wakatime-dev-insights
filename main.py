"""
Ponto de entrada do Orquestrador WakaTime.
"""
import sys
import os

# Adiciona o diretório atual ao path para garantir que imports locais funcionem
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.config import WAKATIME_OAUTH_TOKEN, RUN_SCHEDULED, setup_logger
from src.orchestrator.orchestrator import WakaTimeOrchestrator

logger = setup_logger(__name__)

def main():
    if not WAKATIME_OAUTH_TOKEN:
        logger.error("WAKATIME_OAUTH_TOKEN não definido")
        raise SystemExit(1)
    if WAKATIME_OAUTH_TOKEN.startswith("waka_sec_"):
        logger.error("WAKATIME_OAUTH_TOKEN contém um App Secret; configure o token de acesso de https://wakatime.com/oauth")
        raise SystemExit(1)
    
    orchestrator = WakaTimeOrchestrator(access_token=WAKATIME_OAUTH_TOKEN)
    
    if RUN_SCHEDULED:
        orchestrator.run_scheduled()
    else:
        orchestrator.run_once()

if __name__ == "__main__":
    main()
