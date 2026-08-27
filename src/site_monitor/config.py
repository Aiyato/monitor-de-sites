"""Leitura e validação da configuração do monitor."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse


@dataclass(frozen=True)
class SiteConfig:
    name: str
    url: str
    expected_status: int = 200


@dataclass(frozen=True)
class MonitorConfig:
    sites: tuple[SiteConfig, ...]
    interval_seconds: float = 60
    timeout_seconds: float = 10


def load_config(path: str | Path) -> MonitorConfig:
    """Carrega um JSON e retorna uma configuração validada."""
    config_path = Path(path)
    try:
        raw = json.loads(config_path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValueError(f"Arquivo de configuração não encontrado: {config_path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"JSON inválido em {config_path}: {exc.msg}") from exc

    sites_raw = raw.get("sites")
    if not isinstance(sites_raw, list) or not sites_raw:
        raise ValueError("A configuração deve conter ao menos um site.")

    sites: list[SiteConfig] = []
    for index, item in enumerate(sites_raw, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"Site #{index} deve ser um objeto.")
        name = item.get("name")
        url = item.get("url")
        status = item.get("expected_status", 200)
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"Site #{index} precisa de um nome.")
        parsed_url = urlparse(url) if isinstance(url, str) else None
        if not parsed_url or parsed_url.scheme not in {"http", "https"} or not parsed_url.netloc:
            raise ValueError(f"URL inválida para o site '{name}'.")
        if not isinstance(status, int) or not 100 <= status <= 599:
            raise ValueError(f"Status esperado inválido para o site '{name}'.")
        sites.append(SiteConfig(name=name.strip(), url=url, expected_status=status))

    interval = raw.get("interval_seconds", 60)
    timeout = raw.get("timeout_seconds", 10)
    if not isinstance(interval, (int, float)) or interval <= 0:
        raise ValueError("interval_seconds deve ser maior que zero.")
    if not isinstance(timeout, (int, float)) or timeout <= 0:
        raise ValueError("timeout_seconds deve ser maior que zero.")

    return MonitorConfig(tuple(sites), float(interval), float(timeout))

