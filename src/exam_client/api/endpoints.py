import requests
from typing import Dict, Any

def register_device(session: requests.Session, server_base_url: str, payload: Dict[str, Any], timeout_seconds: int = 10) -> Dict[str, Any]:
    url = server_base_url.rstrip("/") + "/client/register"
    r = session.post(url, json=payload, timeout=timeout_seconds)
    r.raise_for_status()
    return r.json()

def poll_policy(session: requests.Session, server_base_url: str, payload: Dict[str, Any], timeout_seconds: int = 10) -> Dict[str, Any]:
    url = server_base_url.rstrip("/") + "/client/poll"
    r = session.post(url, json=payload, timeout=timeout_seconds)
    r.raise_for_status()
    return r.json()
