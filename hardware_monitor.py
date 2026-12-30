import os
import platform
import subprocess
import time
from typing import Dict, List, Optional

try:
    import psutil
except ImportError:
    psutil = None


class HardwareMonitor:
    """Monitor de hardware feito do zero para Windows e Linux."""

    def __init__(self):
        self.system = platform.system().lower()
        self._last_net_io = psutil.net_io_counters() if psutil else None
        self._last_net_time = time.monotonic()

    def get_cpu_usage(self, per_core: bool = False) -> Dict[str, object]:
        if not psutil:
            return {"total": 0.0, "per_core": []}
        if per_core:
            cores = psutil.cpu_percent(interval=None, percpu=True)
            total = round(sum(cores) / len(cores), 1) if cores else 0.0
            return {"total": total, "per_core": cores}
        return {"total": round(float(psutil.cpu_percent(interval=None)), 1), "per_core": []}

    def get_cpu_temperatures(self) -> Dict[str, Optional[float]]:
        temps: Dict[str, Optional[float]] = {}

        if self.system == "linux":
            if psutil and hasattr(psutil, "sensors_temperatures"):
                sensor_map = psutil.sensors_temperatures() or {}
                idx = 0
                for _, entries in sensor_map.items():
                    for entry in entries:
                        if entry.current is not None:
                            label = entry.label or f"Core {idx}"
                            temps[label] = round(float(entry.current), 1)
                            idx += 1
            if not temps and os.path.isdir("/sys/class/thermal"):
                for name in sorted(os.listdir("/sys/class/thermal")):
                    if name.startswith("thermal_zone"):
                        temp_file = os.path.join("/sys/class/thermal", name, "temp")
                        try:
                            with open(temp_file, "r", encoding="utf-8") as f:
                                millideg = int(f.read().strip())
                            c = millideg / 1000.0
                            if -20.0 <= c <= 130.0:
                                temps[name] = round(c, 1)
                        except (OSError, ValueError):
                            continue
            return temps

        if self.system == "windows":
            if psutil and hasattr(psutil, "sensors_temperatures"):
                sensor_map = psutil.sensors_temperatures() or {}
                for _, entries in sensor_map.items():
                    for i, entry in enumerate(entries):
                        if entry.current is not None:
                            temps[entry.label or f"Sensor {i}"] = round(float(entry.current), 1)
            if not temps:
                try:
                    cmd = [
                        "powershell",
                        "-NoProfile",
                        "-WindowStyle",
                        "Hidden",
                        "-Command",
                        "Get-CimInstance MSAcpi_ThermalZoneTemperature -ErrorAction SilentlyContinue | "
                        "Select-Object -ExpandProperty CurrentTemperature",
                    ]
                    out = subprocess.check_output(
                        cmd,
                        text=True,
                        stderr=subprocess.DEVNULL,
                        timeout=2,
                        creationflags=subprocess.CREATE_NO_WINDOW,
                    )
                    lines = [line.strip() for line in out.splitlines() if line.strip().isdigit()]
                    for idx, val in enumerate(lines):
                        celsius = (int(val) / 10.0) - 273.15
                        if -20.0 <= celsius <= 130.0:
                            temps[f"Zone {idx}"] = round(celsius, 1)
                except Exception:
                    pass
        return temps

    def get_ram_usage(self) -> Dict[str, object]:
        if not psutil:
            return {"percent": 0.0, "used_gb": 0.0, "total_gb": 0.0}
        vm = psutil.virtual_memory()
        return {
            "percent": round(float(vm.percent), 1),
            "used_gb": round(vm.used / (1024 ** 3), 2),
            "total_gb": round(vm.total / (1024 ** 3), 2),
        }

    def get_network_speed(self) -> Dict[str, float]:
        now = time.monotonic()
        elapsed = max(now - self._last_net_time, 0.05)
        if not psutil:
            return {"down_kbs": 0.0, "up_kbs": 0.0}

        current = psutil.net_io_counters()
        if self._last_net_io is None:
            self._last_net_io = current
            self._last_net_time = now
            return {"down_kbs": 0.0, "up_kbs": 0.0}

        down_bytes = max(current.bytes_recv - self._last_net_io.bytes_recv, 0)
        up_bytes = max(current.bytes_sent - self._last_net_io.bytes_sent, 0)
        self._last_net_io = current
        self._last_net_time = now

        return {
            "down_kbs": round((down_bytes / 1024.0) / elapsed, 1),
            "up_kbs": round((up_bytes / 1024.0) / elapsed, 1),
        }

    def get_disks_usage(self) -> List[Dict[str, object]]:
        disks: List[Dict[str, object]] = []
        if not psutil:
            return disks
        for part in psutil.disk_partitions(all=False):
            try:
                usage = psutil.disk_usage(part.mountpoint)
                disks.append({
                    "mount": part.mountpoint,
                    "percent": round(float(usage.percent), 1),
                    "free_gb": round(usage.free / (1024 ** 3), 1),
                    "total_gb": round(usage.total / (1024 ** 3), 1),
                })
            except PermissionError:
                continue
        return disks

    def snapshot(self, per_core: bool = False) -> Dict[str, object]:
        return {
            "cpu": self.get_cpu_usage(per_core=per_core),
            "temps": self.get_cpu_temperatures(),
            "ram": self.get_ram_usage(),
            "net": self.get_network_speed(),
            "disks": self.get_disks_usage(),
        }
