from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Dict, Any
import secrets
import time
import json
from pathlib import Path

app = FastAPI(title="Exam Mock Server", version="1.0")

DB_PATH = Path("mock_db.json")
devices: Dict[str, Dict[str, Any]] = {}

ACTIVE_POLICY: Dict[str, Any] = {"active": False, "policy": None}


def load_db():
    global devices
    if DB_PATH.exists():
        try:
            devices = json.loads(DB_PATH.read_text(encoding="utf-8"))
        except Exception:
            devices = {}


def save_db():
    try:
        DB_PATH.write_text(json.dumps(devices, indent=2), encoding="utf-8")
    except Exception:
        pass


class RegisterRequest(BaseModel):
    deviceId: str = Field(..., min_length=8)
    hostname: str | None = ""
    os: str | None = ""
    clientVersion: str | None = ""
    groupId: str | None = ""


class PollRequest(BaseModel):
    deviceId: str
    groupId: str | None = ""
    lastPolicyVersion: int | None = 0


@app.on_event("startup")
def _startup():
    load_db()


@app.get("/api/health")
def health():
    return {"ok": True, "serverTime": int(time.time()), "deviceCount": len(devices)}


@app.post("/api/client/register")
def register(req: RegisterRequest):
    if req.deviceId in devices:
        return {
            "deviceKey": devices[req.deviceId]["deviceKey"],
            "registeredAt": devices[req.deviceId]["registeredAt"],
            "alreadyRegistered": True,
        }

    device_key = secrets.token_urlsafe(32)
    registered_at = int(time.time())

    devices[req.deviceId] = {
        "deviceKey": device_key,
        "registeredAt": registered_at,
        "hostname": req.hostname,
        "os": req.os,
        "clientVersion": req.clientVersion,
        "groupId": req.groupId,
    }
    save_db()

    return {"deviceKey": device_key, "registeredAt": registered_at, "alreadyRegistered": False}


@app.post("/api/client/poll")
def poll(req: PollRequest):
    server_now = int(time.time())

    if not ACTIVE_POLICY["active"] or not ACTIVE_POLICY["policy"]:
        return {"active": False, "serverTime": server_now}

    policy = ACTIVE_POLICY["policy"]
    policy_version = int(policy.get("version", 0))
    last_v = int(req.lastPolicyVersion or 0)

    if last_v >= policy_version:
        return {"active": False, "serverTime": server_now, "upToDate": True}

    return {"active": True, "serverTime": server_now, "policy": policy}


@app.post("/api/admin/mock/set_policy")
def set_policy(payload: Dict[str, Any]):
    if "version" not in payload:
        raise HTTPException(status_code=400, detail="policy must contain version")
    ACTIVE_POLICY["active"] = True
    ACTIVE_POLICY["policy"] = payload
    return {"ok": True, "active": True, "policyVersion": payload["version"]}


@app.post("/api/admin/mock/clear_policy")
def clear_policy():
    ACTIVE_POLICY["active"] = False
    ACTIVE_POLICY["policy"] = None
    return {"ok": True, "active": False}
