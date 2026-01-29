import requests

def make_session() -> requests.Session:
    s = requests.Session()
    s.headers.update({"User-Agent": "ExamClient/1.0.0", "Accept": "application/json"})
    return s
