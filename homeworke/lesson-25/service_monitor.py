#!/usr/bin/env python3
"""Fetch services from the local API; POST an event if any are not up."""

import argparse
import json
import logging
import logging.handlers
import os
import sys
import time
from pathlib import Path

import requests
import yaml

LOG_PATH = Path("logi/monitor.log")
LOG_MAX_BYTES = 500 * 1024
LOG_BACKUP_COUNT = 5


class FormatJson(logging.Formatter):
    """One JSON object per log line."""

    def format(self, record: logging.LogRecord) -> str:
        entry = {
            "czas": self.formatTime(record, "%Y-%m-%dT%H:%M:%S"),
            "poziom": record.levelname,
            "logger": record.name,
            "komunikat": record.getMessage(),
        }
        if record.exc_info:
            entry["wyjatek"] = self.formatException(record.exc_info)
        entry.update(getattr(record, "dodatkowe", {}))
        return json.dumps(entry, ensure_ascii=False)


def setup_logging(level_name: str) -> logging.Logger:
    level = getattr(logging, level_name.upper(), None)
    if not isinstance(level, int):
        raise ValueError(
            f"Unknown log level {level_name}. Use DEBUG, INFO, WARNING, ERROR or CRITICAL."
        )

    log = logging.getLogger("service_monitor")
    log.setLevel(logging.DEBUG)
    log.handlers.clear()

    console = logging.StreamHandler(sys.stderr)
    console.setLevel(level)
    console.setFormatter(logging.Formatter("%(levelname)s: %(message)s"))

    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    file_handler = logging.handlers.RotatingFileHandler(
        LOG_PATH,
        maxBytes=LOG_MAX_BYTES,
        backupCount=LOG_BACKUP_COUNT,
        encoding="utf-8",
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(FormatJson())

    log.addHandler(console)
    log.addHandler(file_handler)
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    return log


def load_api_address() -> str:
    with open("config.yaml", encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    return str(data["adres_api"]).rstrip("/")


def fetch_services(address: str, token: str) -> list[dict]:
    services = []
    page = 1
    while page is not None:
        response = requests.get(
            f"{address}/uslugi",
            params={"strona": page},
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        response.raise_for_status()
        body = response.json()
        services.extend(body["wyniki"])
        page = body["nastepna_strona"]
    return services


def main() -> int:
    parser = argparse.ArgumentParser(description="Monitor services and report failures.")
    parser.add_argument(
        "--poziom-logow",
        default="INFO",
        help="stderr log level (default: INFO)",
    )
    args = parser.parse_args()

    try:
        log = setup_logging(args.poziom_logow)
    except ValueError as err:
        print(err, file=sys.stderr)
        return 2

    token = os.getenv("RAPORT_TOKEN")
    if not token:
        print(
            "RAPORT_TOKEN is not set. Set it with: export RAPORT_TOKEN=token-testowy-123",
            file=sys.stderr,
        )
        return 2

    started = time.perf_counter()
    address = load_api_address()
    log.info("start, API=%s", address)
    services = fetch_services(address, token)
    down = [item["nazwa"] for item in services if item["stan"] != "up"]
    if not down:
        log.info("all services are up")
        return 0

    response = requests.post(
        f"{address}/zdarzenia",
        json={"names": down},
        headers={"Authorization": f"Bearer {token}"},
        timeout=5,
    )
    response.raise_for_status()
    duration_ms = int((time.perf_counter() - started) * 1000)
    log.info(
        "wysłano zdarzenie",
        extra={
            "dodatkowe": {
                "liczba_uslug": len(services),
                "liczba_niesprawnych": len(down),
                "czas_trwania_ms": duration_ms,
            }
        },
    )
    print(json.dumps(response.json()))
    return 1


if __name__ == "__main__":
    sys.exit(main())