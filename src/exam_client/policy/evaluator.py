from .models import ExamPolicy

def is_policy_active(server_time: int, policy: ExamPolicy) -> bool:
    return policy.startTime <= server_time <= policy.endTime
