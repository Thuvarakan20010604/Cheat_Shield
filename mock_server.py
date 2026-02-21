from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
import time

app = FastAPI()

# groupId -> policy dict
POLICIES: Dict[str, Dict[str, Any]] = {}

# (optional) registrations store
REGISTERED: Dict[str, Dict[str, Any]] = {}


def now_unix() -> int:
    return int(time.time())


class RegisterReq(BaseModel):
    deviceId: str
    groupId: str


class PollReq(BaseModel):
    deviceId: str
    groupId: str
    lastPolicyVersion: int = 0


class SetPolicyReq(BaseModel):
    groupId: str = "TEST"
    policyId: str
    startTime: int
    endTime: int
    allowedIPs: List[str] = []
    serverIP: Optional[str] = None
    dnsIPs: List[str] = []
    blockAllElse: bool = True
    # NOTE: version is NOT provided by admin; server auto-increments


@app.get("/api/health")
def health():
    return {"ok": True, "serverTime": now_unix()}


@app.post("/api/client/register")
def client_register(req: RegisterReq):
    # Simple mock registration
    REGISTERED[req.deviceId] = {"groupId": req.groupId, "registeredAt": now_unix()}
    return {"ok": True, "deviceKey": "mock-device-key"}


@app.post("/api/admin/mock/set_policy")
def admin_set_policy(req: SetPolicyReq):
    group = req.groupId

    prev = POLICIES.get(group)
    prev_version = int(prev.get("version", 0)) if prev else 0

    # ✅ Make version monotonic even after server restart
    new_version = max(prev_version + 1, now_unix())

    policy = {
        "policyId": req.policyId,
        "version": new_version,
        "startTime": req.startTime,
        "endTime": req.endTime,
        "allowedIPs": req.allowedIPs,
        "serverIP": req.serverIP,
        "dnsIPs": req.dnsIPs,
        "blockAllElse": req.blockAllElse,
    }

    POLICIES[group] = policy
    return {"ok": True, "groupId": group, "version": new_version, "policy": policy}


@app.post("/api/client/poll")
def client_poll(req: PollReq):
    server_time = now_unix()

    policy = POLICIES.get(req.groupId)

    # No policy for this group
    if not policy:
        return {
            "serverTime": server_time,
            "active": False,
            "upToDate": True,
            "policy": None,
        }

    # Evaluate active state by time window
    active = int(policy["startTime"]) <= server_time <= int(policy["endTime"])

    policy_version = int(policy["version"])
    client_version = int(req.lastPolicyVersion or 0)

    # Up-to-date: do NOT send an empty object, send None
    if policy_version <= client_version:
        return {
            "serverTime": server_time,
            "active": active,
            "upToDate": True,
            "policy": None,
        }

    # New policy available
    return {
        "serverTime": server_time,
        "active": active,
        "upToDate": False,
        "policy": policy,
    }
