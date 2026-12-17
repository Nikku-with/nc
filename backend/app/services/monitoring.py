from __future__ import annotations

from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import psutil


def collect_host_metrics(data_path: Path) -> dict[str, Any]:
    """Collect truthful control-plane host metrics, never per-server estimates."""
    now = datetime.now(timezone.utc).isoformat()
    try:
        cpu_percent: float | None = round(psutil.cpu_percent(interval=0.05), 1)
    except (OSError, RuntimeError):
        cpu_percent = None

    try:
        memory = psutil.virtual_memory()
        memory_data: dict[str, Any] = {
            "percent": round(float(memory.percent), 1),
            "used_bytes": int(memory.used),
            "total_bytes": int(memory.total),
        }
    except (OSError, RuntimeError):
        memory_data = {"percent": None, "used_bytes": None, "total_bytes": None}

    try:
        disk = psutil.disk_usage(str(data_path.resolve()))
        disk_data: dict[str, Any] = {
            "percent": round(float(disk.percent), 1),
            "used_bytes": int(disk.used),
            "total_bytes": int(disk.total),
        }
    except (OSError, RuntimeError, FileNotFoundError):
        disk_data = {"percent": None, "used_bytes": None, "total_bytes": None}

    try:
        network = psutil.net_io_counters()
        network_data: dict[str, Any] = {
            "bytes_received": int(network.bytes_recv),
            "bytes_sent": int(network.bytes_sent),
        }
    except (OSError, RuntimeError):
        network_data = {"bytes_received": None, "bytes_sent": None}

    try:
        process_memory = int(psutil.Process().memory_info().rss)
    except (psutil.Error, OSError):
        process_memory = None

    try:
        uptime_seconds = max(0, int(datetime.now(timezone.utc).timestamp() - psutil.boot_time()))
    except (psutil.Error, OSError):
        uptime_seconds = None

    return {
        "sampled_at": now,
        "scope": "panel-host",
        "cpu_percent": cpu_percent,
        "memory": memory_data,
        "disk": disk_data,
        "network": network_data,
        "process_memory_bytes": process_memory,
        "uptime_seconds": uptime_seconds,
    }


def append_sample(history: deque[dict[str, Any]], sample: dict[str, Any]) -> None:
    if history:
        try:
            last = datetime.fromisoformat(history[-1]["sampled_at"])
            current = datetime.fromisoformat(sample["sampled_at"])
            if (current - last).total_seconds() < 2:
                return
        except (KeyError, TypeError, ValueError):
            pass
    history.append(sample)
