import json
from pathlib import Path
from typing import Any, Dict

from ..constants import APP_DATA_DIR, STATE_FILE

STATE_PATH: Path = APP_DATA_DIR / STATE_FILE

DEFAULT_STATE: Dict[str, Any] = {
    "registered": False,
    "deviceId": None,
    "deviceKey": None,
    "locked": False,
    "lastPolicyVersion": 0,
    "lastPolicy": None,
    "lastSeenAt": None,
    "lastError": None,
    "firewallDryRun": True  # ✅ SAFE DEFAULT
}

def load_state() -> Dict[str, Any]:
    if not STATE_PATH.exists():
        return DEFAULT_STATE.copy()
    
    try:
        return json.loads(STATE_PATH.read_text(encoding="utf-8"))
    except Exception:
        return DEFAULT_STATE.copy()

def save_state(state: Dict[str, Any]) -> None:
    APP_DATA_DIR.mkdir(parents=True, exist_ok=True)
    STATE_PATH.write_text(json.dumps(state, indent=2), encoding="utf-8")
