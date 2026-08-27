from unittest.mock import Mock

from site_monitor.cli import run_checks
from site_monitor.config import MonitorConfig, SiteConfig
from site_monitor.monitor import CheckResult

def test_run_checks_shows_summary(monkeypatch, capsys):
    config = MonitorConfig(
        sites=(
    SiteConfig("Indisponível", "https://indisponivel.test"),
    SiteConfig("Disponível", "https://disponivel.test"),
    ),
        timeout_seconds=1,
    )

    results = iter([
        CheckResult(
            timestamp="2026-08-27T10:00:00+00:00",
            name="Disponível",
            url="https://disponivel.test",
            available=True,
            status_code=200,
            response_time_ms=100,
        ),
        CheckResult(
            timestamp="2026-08-27T10:00:01+00:00",
            name="Indisponível",
            url="https://indisponivel.test",
            available=False,
            status_code=None,
            response_time_ms=200,
            error="Falha de conexão",
        ),
    ])

    monkeypatch.setattr(
        "site_monitor.cli.check_site",
        lambda *_args, **_kwargs: next(results),
    )

    logger = Mock()
    all_available = run_checks(config, logger)
    output = capsys.readouterr().out

    assert all_available is False
    assert "total=2" in output
    assert "disponíveis=1" in output
    assert "indisponíveis=1" in output
    assert logger.log.call_count == 2