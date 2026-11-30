import os
import psutil
import time

_previous_net = None
_previous_time = None

def collect_metrics():
    global _previous_net, _previous_time

    cpu = psutil.cpu_percent(interval=None)
    memory = psutil.virtual_memory()
    drive = os.environ.get("SystemDrive", "C:") + "\\"
    try:
        disk = psutil.disk_usage(drive).percent
    except (OSError, ValueError):
        disk = psutil.disk_usage("/").percent

    counters = psutil.net_io_counters()
    now = time.time()
    sent_rate = 0.0
    recv_rate = 0.0

    if _previous_net is not None and _previous_time is not None:
        elapsed = max(now - _previous_time, 0.001)
        sent_rate = max(0, counters.bytes_sent - _previous_net.bytes_sent) / elapsed / 1024
        recv_rate = max(0, counters.bytes_recv - _previous_net.bytes_recv) / elapsed / 1024

    _previous_net = counters
    _previous_time = now

    return {
        "cpu": round(cpu, 1),
        "ram": round(memory.percent, 1),
        "disk": round(disk, 1),
        "network_sent": round(sent_rate, 1),
        "network_received": round(recv_rate, 1),
        "network_sent_total": round(counters.bytes_sent / (1024 ** 2), 2),
        "network_received_total": round(counters.bytes_recv / (1024 ** 2), 2),
    }
