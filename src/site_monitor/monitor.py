"""Verificação HTTP e representação dos resultados."""

from __future__ import annotations

import time
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Callable

import requests

from .config import SiteConfig


@dataclass(frozen=True)
class CheckResult:
    timestamp: str
    name: str
    url: str
    available: bool
    status_code: int | None
    response_time_ms: float
    error: str | None = None

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


HttpGet = Callable[..., requests.Response]


def check_site(site: SiteConfig, timeout: float, http_get: HttpGet = requests.get) -> CheckResult:
    """Verifica um site e mede o tempo total da requisição."""
    started = time.perf_counter()
    status_code: int | None = None
    error: str | None = None

    try:
        response = http_get(
            site.url,
            timeout=timeout,
            headers={"User-Agent": "site-monitor/1.0"},
        )
        status_code = response.status_code
        available = status_code == site.expected_status
        if not available:
            error = f"Status esperado {site.expected_status}, recebido {status_code}"
    except requests.Timeout as exc:
        available = False
        error = f"Timeout: {exc}"
    except requests.RequestException as exc:
        available = False
        error = f"Falha de conexão: {exc}"

    elapsed_ms = round((time.perf_counter() - started) * 1000, 2)
    return CheckResult(
        timestamp=datetime.now(timezone.utc).isoformat(),
        name=site.name,
        url=site.url,
        available=available,
        status_code=status_code,
        response_time_ms=elapsed_ms,
        error=error,
    )
