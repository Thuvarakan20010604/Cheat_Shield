import json
from dataclasses import dataclass
from pathlib import Path

from .constants import APP_DATA_DIR, CONFIG_FILE, DEFAULT_POLL_SECONDS, MIN_POLL_SECONDS, MAX_POLL_SECONDS


@dataclass(frozen=True)
class ClientConfig:
    server_base_url: str
    group_id: str
    poll_interval_seconds: int


def _clamp_poll(v: int) -> int:
    v = int(v)
    if v < MIN_POLL_SECONDS:
        return MIN_POLL_SECONDS
    if v > MAX_POLL_SECONDS:
        return MAX_POLL_SECONDS
    return v


def config_path() -> Path:
    return APP_DATA_DIR / CONFIG_FILE


def ensure_default_config_exists() -> None:
    APP_DATA_DIR.mkdir(parents=True, exist_ok=True)
    p = config_path()
    if p.exists():
        return
    sample = {"serverBaseUrl": "http://127.0.0.1:3000/api", "groupId": "TEST", "pollIntervalSeconds": DEFAULT_POLL_SECONDS}
    p.write_text(json.dumps(sample, indent=2), encoding="utf-8")


def load_config() -> ClientConfig:
    p = config_path()
    if not p.exists():
        raise RuntimeError(f"Config not found: {p}")
    raw = json.loads(p.read_text(encoding="utf-8"))

    server = str(raw.get("serverBaseUrl", "")).strip()
    group = str(raw.get("groupId", "")).strip()
    poll = raw.get("pollIntervalSeconds", DEFAULT_POLL_SECONDS)

    if not server:
        raise RuntimeError("Invalid config: serverBaseUrl missing")
    if not group:
        raise RuntimeError("Invalid config: groupId missing")

    return ClientConfig(server_base_url=server, group_id=group, poll_interval_seconds=_clamp_poll(poll))
