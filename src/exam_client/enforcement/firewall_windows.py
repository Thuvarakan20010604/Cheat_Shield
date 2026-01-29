import subprocess
from typing import List, Optional

from exam_client.enforcement.snapshot import (
    capture_outbound_defaults,
    save_snapshot,
    load_snapshot,
    clear_snapshot,
)

NAME_PREFIX = "ExamLockdown-"  # netsh has no rule groups


def _run_cmd(command: str, ignore_errors: bool = False) -> None:
    p = subprocess.run(["cmd", "/c", command], capture_output=True, text=True)
    if p.returncode != 0 and not ignore_errors:
        err = (p.stderr or "").strip()
        out = (p.stdout or "").strip()
        raise RuntimeError(f"CMD failed (code={p.returncode}). cmd={command!r} stderr={err!r} stdout={out!r}")


def _ps(script: str) -> None:
    p = subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass",
         "-Command", f"$ErrorActionPreference='Stop'; {script}"],
        capture_output=True,
        text=True,
    )
    if p.returncode != 0:
        err = (p.stderr or "").strip()
        out = (p.stdout or "").strip()
        raise RuntimeError(f"PS failed (code={p.returncode}). script={script!r} stderr={err!r} stdout={out!r}")


def _sanitize_name(s: str) -> str:
    # keep names safe for netsh (avoid spaces/slashes)
    return "".join(ch if ch.isalnum() or ch in ("-", "_", ".") else "_" for ch in s)


def _delete_all_our_rules() -> None:
    # Delete by prefix. netsh supports wildcard name.
    # This may return "No rules match" with non-zero; ignore.
    _run_cmd(f'netsh advfirewall firewall delete rule name="{NAME_PREFIX}*"', ignore_errors=True)


def apply_lock(
    allowed_ips: List[str],
    server_ip: Optional[str],
    dns_ips: List[str],
    dry_run: bool = True,
) -> None:
    if dry_run:
        return

    # Snapshot defaults once
    snap = load_snapshot()
    if snap is None:
        defaults = capture_outbound_defaults()
        save_snapshot(defaults)

    # Remove our old rules first
    _delete_all_our_rules()

    # 1) Allow exam IPs (protocol any)
    for ip in allowed_ips or []:
        rule_name = f'{NAME_PREFIX}Allow-IP-{_sanitize_name(ip)}'
        _run_cmd(
            f'netsh advfirewall firewall add rule '
            f'name="{rule_name}" '
            f'dir=out action=allow '
            f'remoteip={ip} '
            f'protocol=any'
        )

    # 2) Allow server polling (DEV 3000 + PROD 443)
    if server_ip:
        for port in (3000, 443):
            rule_name = f'{NAME_PREFIX}Allow-Server-{port}'
            _run_cmd(
                f'netsh advfirewall firewall add rule '
                f'name="{rule_name}" '
                f'dir=out action=allow '
                f'remoteip={server_ip} '
                f'protocol=TCP remoteport={port}'
            )

    # 3) Allow DNS 53 to resolver IPs
    for dns in dns_ips or []:
        rule_udp = f'{NAME_PREFIX}Allow-DNS-UDP-{_sanitize_name(dns)}'
        rule_tcp = f'{NAME_PREFIX}Allow-DNS-TCP-{_sanitize_name(dns)}'
        _run_cmd(
            f'netsh advfirewall firewall add rule '
            f'name="{rule_udp}" '
            f'dir=out action=allow '
            f'remoteip={dns} '
            f'protocol=UDP remoteport=53'
        )
        _run_cmd(
            f'netsh advfirewall firewall add rule '
            f'name="{rule_tcp}" '
            f'dir=out action=allow '
            f'remoteip={dns} '
            f'protocol=TCP remoteport=53'
        )

    # Finally: block outbound defaults
    _ps("Set-NetFirewallProfile -Profile Domain,Private,Public -DefaultOutboundAction Block")


def apply_unlock(dry_run: bool = True) -> None:
    if dry_run:
        return

    _delete_all_our_rules()

    snap = load_snapshot()
    if snap:
        for profile, action in snap.items():
            _ps(f"Set-NetFirewallProfile -Profile {profile} -DefaultOutboundAction {action}")
        clear_snapshot()
    else:
        _ps("Set-NetFirewallProfile -Profile Domain,Private,Public -DefaultOutboundAction Allow")
