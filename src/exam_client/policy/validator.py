import ipaddress
from .models import ExamPolicy

def validate_policy(policy: ExamPolicy) -> None:
    if policy.endTime <= policy.startTime:
        raise ValueError("Invalid policy: endTime must be > startTime")
    for ip in policy.allowedIPs:
        ipaddress.ip_address(ip)
    if policy.serverIP:
        ipaddress.ip_address(policy.serverIP)
    for ip in policy.dnsIPs:
        ipaddress.ip_address(ip)
