import platform, time

def now_ts():
    return time.strftime("%Y%m%d_%H%M%S")

def get_sysinfo():
    return {
        "os": platform.platform(),
        "python": platform.python_version(),
        "machine": platform.machine(),
        "processor": platform.processor(),
    }
