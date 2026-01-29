import hashlib
import platform
import uuid
import subprocess

def _safe(cmd: list[str]) -> str:
    try:
        out = subprocess.check_output(cmd, stderr=subprocess.DEVNULL, text=True, shell=False)
        return out.strip()
    except Exception:
        return ""

def get_windows_machine_guid() -> str:
    out = _safe(["reg", "query", r"HKLM\SOFTWARE\Microsoft\Cryptography", "/v", "MachineGuid"])
    if "MachineGuid" in out:
        return out.split()[-1].strip()
    return ""

def compute_device_id() -> str:
    machine_guid = get_windows_machine_guid()
    mac = uuid.getnode()
    sys = platform.platform()
    node = platform.node()
    raw = f"{machine_guid}|{mac}|{sys}|{node}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()
