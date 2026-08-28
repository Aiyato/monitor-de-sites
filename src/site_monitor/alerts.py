"""Envio de alertas para serviços externos."""

from typing import Callable

import requests

from .monitor import CheckResult


HttpPost = Callable[..., requests.Response]


def send_discord_alert(
    webhook_url: str,
    result: CheckResult,
    http_post: HttpPost = requests.post,
) -> bool:
    """Envia um alerta ao Discord e informa se o envio funcionou."""
    message = (
        f"🔴 Site indisponível: {result.name}\n"
        f"URL: {result.url}\n"
        f"Status HTTP: {result.status_code}\n"
        f"Erro: {result.error or 'não informado'}"
    )

    try:
        response = http_post(
            webhook_url,
            json={
                "content": message,
                "allowed_mentions": {"parse": []},
            },
            timeout=10,
        )
        response.raise_for_status()
    except requests.RequestException:
        return False

    return True