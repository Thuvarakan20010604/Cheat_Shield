import logging
from typing import Dict, Any

from exam_client.api.http_client import make_session
from exam_client.api.endpoints import register_device
from exam_client.registration.device_fingerprint import compute_device_id

def ensure_registered(config, state: Dict[str, Any]) -> Dict[str, Any]:
    if state.get("registered") and state.get("deviceKey"):
        return state

    device_id = compute_device_id()
    payload = {"deviceId": device_id, "hostname": "", "os": "Windows", "clientVersion": "1.0.0", "groupId": config.group_id}

    logging.info("Registering device with server... deviceId=%s", device_id[:12])

    session = make_session()
    resp = register_device(session, config.server_base_url, payload)
    device_key = resp.get("deviceKey")

    if not device_key:
        raise RuntimeError("Registration failed: server did not return deviceKey")

    state["registered"] = True
    state["deviceId"] = device_id
    state["deviceKey"] = device_key

    logging.info("Registration success. deviceKey received.")
    return state
