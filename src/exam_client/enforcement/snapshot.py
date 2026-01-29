import json
import subprocess
from pathlib import Path
from typing import Dict, Optional

from exam_client.constants import APP_DATA_DIR

SNAPSHOT_PATH = APP_DATA_DIR / "firewall_snapshot.json"

def _ps(cmd: str) -> str:
    p = subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", cmd],
        capture_output=True,
        text=True,
    )
    if p.returncode != 0:
        raise RuntimeError(p.stderr.strip() or p.stdout.strip())
    return p.stdout.strip()

def capture_outbound_defaults() -> Dict[str, str]:
    out = _ps("Get-NetFirewallProfile | Select-Object Name,DefaultOutboundAction | ConvertTo-Json")
    data = json.loads(out)
    defaults: Dict[str, str] = {}
    for row in data:
        defaults[row["Name"]] = row["DefaultOutboundAction"]
    return defaults

def save_snapshot(defaults: Dict[str, str]) -> None:
    APP_DATA_DIR.mkdir(parents=True, exist_ok=True)
    SNAPSHOT_PATH.write_text(json.dumps(defaults, indent=2), encoding="utf-8")

def load_snapshot() -> Optional[Dict[str, str]]:
    if not SNAPSHOT_PATH.exists():
        return None
    return json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8"))

def clear_snapshot() -> None:
    try:
        SNAPSHOT_PATH.unlink()
    except FileNotFoundError:
        pass
