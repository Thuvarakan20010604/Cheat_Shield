import time
def sleep_seconds(seconds: int) -> None:
    time.sleep(max(1, int(seconds)))
