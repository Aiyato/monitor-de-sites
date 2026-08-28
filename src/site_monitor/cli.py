"""Interface de linha de comando do monitor."""

from __future__ import annotations

import argparse
import logging
import sys
import time
import os
from pathlib import Path

from .config import MonitorConfig, load_config
from .logging_config import configure_logging
from .monitor import check_site
from .alerts import send_discord_alert

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Monitora disponibilidade e latência de sites.")
    parser.add_argument("--config", default="config.json", help="Caminho do arquivo JSON de configuração.")
    parser.add_argument("--log-file", default="logs/monitor.jsonl", help="Arquivo que receberá os logs JSON.")
    parser.add_argument("--once", action="store_true", help="Executa apenas uma rodada de verificações.")
    return parser


def run_checks(
    config: MonitorConfig,
    logger: logging.Logger,
    discord_webhook_url: str | None = None,
) -> bool:
    """Executa uma rodada e retorna True se todos estiverem disponíveis."""
    all_available = True
    available_count = 0

    for site in config.sites:
        result = check_site(site, config.timeout_seconds)
        if result.available:
            available_count += 1
        level = logging.INFO if result.available else logging.ERROR
        state = "UP" if result.available else "DOWN"
        message = f"{site.name} | {state} | status={result.status_code} | {result.response_time_ms:.2f} ms"
        if result.error:
            message += f" | {result.error}"
        logger.log(level, message, extra={"check_result": result})
        if not result.available and discord_webhook_url:
            alert_sent: bool = send_discord_alert(discord_webhook_url, result)
            if not alert_sent:
                logger.warning(f"Não foi possível enviar alerta para {site.name}.")
        all_available = all_available and result.available

    total = len(config.sites)
    unavailable_count = total - available_count

    print(
        f"Resumo: total={total} | "
        f"disponíveis={available_count} | "
        f"indisponíveis={unavailable_count}"
    )
    return all_available


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        config = load_config(args.config)
        logger = configure_logging(args.log_file)
    except (ValueError, OSError) as exc:
        print(f"Erro de configuração: {exc}", file=sys.stderr)
        return 2
    discord_webhook_url = os.getenv("DISCORD_WEBHOOK_URL")
    if args.once:
        return 0 if run_checks(config, logger, discord_webhook_url) else 1

    logger.info(f"Monitor iniciado; intervalo de {config.interval_seconds:g} segundos.")
    try:
        while True:
            run_checks(config, logger, discord_webhook_url)
            time.sleep(config.interval_seconds)
    except KeyboardInterrupt:
        logger.info("Monitor encerrado pelo usuário.")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())

