from datetime import date

from fastapi.testclient import TestClient

from src.api.main import app

client = TestClient(app)


def test_cron_requires_secret(monkeypatch, mocker):
    monkeypatch.setenv("CRON_SECRET", "test-cron-secret")
    orchestrator = mocker.patch("src.api.cron.WakaTimeOrchestrator")

    assert client.get("/internal/cron/daily").status_code == 401
    assert client.get(
        "/internal/cron/daily", headers={"Authorization": "Bearer wrong"}
    ).status_code == 401
    orchestrator.assert_not_called()


def test_cron_fails_closed_without_configuration(monkeypatch):
    monkeypatch.delenv("CRON_SECRET", raising=False)
    assert client.get("/internal/cron/daily").status_code == 401


def test_cron_runs_yesterday_in_sao_paulo(monkeypatch, mocker):
    monkeypatch.setenv("CRON_SECRET", "test-cron-secret")
    clock = mocker.patch("src.api.cron.datetime")
    clock.now.return_value.date.return_value = date(2026, 12, 6)
    orchestrator = mocker.patch("src.api.cron.WakaTimeOrchestrator")
    orchestrator.return_value.extract_and_save.return_value = True

    response = client.get(
        "/internal/cron/daily",
        headers={"Authorization": "Bearer test-cron-secret"},
    )

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "date": "2026-12-05"}
    clock.now.assert_called_once()
    orchestrator.return_value.extract_and_save.assert_called_once_with(date(2026, 12, 5))


def test_cron_reports_extraction_failure(monkeypatch, mocker):
    monkeypatch.setenv("CRON_SECRET", "test-cron-secret")
    orchestrator = mocker.patch("src.api.cron.WakaTimeOrchestrator")
    orchestrator.return_value.extract_and_save.return_value = False

    response = client.get(
        "/internal/cron/daily",
        headers={"Authorization": "Bearer test-cron-secret"},
    )

    assert response.status_code == 500
