import logging

from ..config import ClientConfig
from .state_store import load_state, save_state
from .scheduler import sleep_seconds
from .time_sync import unix_now

from exam_client.registration.register_flow import ensure_registered
from exam_client.api.http_client import make_session
from exam_client.api.endpoints import poll_policy

from exam_client.policy.models import ExamPolicy
from exam_client.policy.validator import validate_policy
from exam_client.policy.evaluator import is_policy_active

from exam_client.enforcement.firewall_windows import apply_lock, apply_unlock


class ExamAgent:
    def __init__(self, config: ClientConfig):
        self.config = config
        self.state = load_state()

    def run_cycle(self) -> None:
        # 1) Ensure registered (best effort)
        try:
            self.state = ensure_registered(self.config, self.state)
        except Exception as e:
            logging.warning("Registration failed (retrying): %s", e)

        # 2) Poll server (best effort)
        server_time = None
        try:
            session = make_session()
            payload = {
                "deviceId": self.state.get("deviceId"),
                "groupId": self.config.group_id,
                "lastPolicyVersion": self.state.get("lastPolicyVersion", 0),
            }

            resp = poll_policy(session, self.config.server_base_url, payload)
            server_time = resp.get("serverTime")

            if server_time is not None:
                self.state["lastServerTime"] = int(server_time)

            # ✅ IMPORTANT FIX:
            # Only parse policy if it is actually present & non-empty
            raw_policy = resp.get("policy")

            if raw_policy:
                policy = ExamPolicy(**raw_policy)
                validate_policy(policy)

                self.state["lastPolicyVersion"] = int(policy.version)
                self.state["lastPolicy"] = raw_policy

                logging.info(
                    "POLICY RECEIVED ✅ id=%s version=%s serverTime=%s",
                    policy.policyId,
                    policy.version,
                    server_time,
                )
            else:
                # No policy returned (either upToDate or no policy active)
                if resp.get("upToDate"):
                    logging.info("No new policy (up-to-date). serverTime=%s", server_time)
                else:
                    logging.info("No active policy. serverTime=%s", server_time)

        except Exception as e:
            logging.warning("Polling failed (retrying): %s", e)

        # 3) Enforce using cached policy (works even if server is down)
        now = None
        if server_time is not None:
            now = int(server_time)
        elif self.state.get("lastServerTime") is not None:
            now = int(self.state["lastServerTime"])
        else:
            now = unix_now()

        raw_last_policy = self.state.get("lastPolicy")
        dry_run = bool(self.state.get("firewallDryRun", True))

        try:
            if raw_last_policy:
                policy = ExamPolicy(**raw_last_policy)
                validate_policy(policy)

                should_lock = is_policy_active(int(now), policy)

                if should_lock:
                    if not self.state.get("locked"):
                        logging.info("LOCK 🔒 policyId=%s dryRun=%s", policy.policyId, dry_run)
                    self.state["locked"] = True

                    # self-healing: apply every cycle while active
                    apply_lock(
                        allowed_ips=policy.allowedIPs,
                        server_ip=policy.serverIP,
                        dns_ips=policy.dnsIPs,
                        dry_run=dry_run,
                    )
                else:
                    if self.state.get("locked"):
                        logging.info("UNLOCK 🔓 policyId=%s dryRun=%s", policy.policyId, dry_run)
                        self.state["locked"] = False
                        apply_unlock(dry_run=dry_run)
            else:
                # No cached policy => ensure unlocked
                if self.state.get("locked"):
                    logging.info("UNLOCK (no policy) 🔓 dryRun=%s", dry_run)
                    self.state["locked"] = False
                    apply_unlock(dry_run=dry_run)

        except Exception as e:
            logging.error("Policy evaluation/enforcement error: %s", e)

        # 4) Persist heartbeat
        self.state["lastSeenAt"] = unix_now()
        self.state["lastError"] = None
        save_state(self.state)

    def run_forever(self) -> None:
        poll = int(self.config.poll_interval_seconds)
        logging.info("Agent running forever (poll=%ss)", poll)

        while True:
            try:
                self.run_cycle()
            except Exception as e:
                logging.exception("Unhandled agent error")
                self.state["lastError"] = str(e)
                save_state(self.state)

            sleep_seconds(poll)
