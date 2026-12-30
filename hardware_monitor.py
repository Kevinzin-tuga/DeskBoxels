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

    # Limiares de alerta
    CPU_WARN = 80.0
    RAM_WARN = 85.0
    DISK_WARN = 90.0
    TEMP_WARN = 85.0

    def __init__(self):
        self.system = platform.system().lower()
        self._last_net_io = psutil.net_io_counters() if psutil else None
        self._last_net_time = time.monotonic()
        self._last_disk_io = psutil.disk_io_counters() if psutil else None
        self._last_disk_time = time.monotonic()
        self._boot_time = psutil.boot_time() if psutil else 0

    # ------------------------------------------------------------------
    # CPU
    # ------------------------------------------------------------------
    def get_cpu_usage(self, per_core: bool = False) -> Dict[str, object]:
        if not psutil:
            return {"total": 0.0, "per_core": [], "count": 0}
        count = psutil.cpu_count() or 0
        if per_core:
            cores = psutil.cpu_percent(interval=None, percpu=True)
            total = round(sum(cores) / len(cores), 1) if cores else 0.0
            return {"total": total, "per_core": cores, "count": count}
        return {
            "total": round(float(psutil.cpu_percent(interval=None)), 1),
            "per_core": [],
            "count": count,
        }

    def get_cpu_load_avg(self) -> Dict[str, float]:
        """Carga média do sistema (1, 5, 15 min)."""
        try:
            if hasattr(os, "getloadavg"):
                l1, l5, l15 = os.getloadavg()
                return {"1min": round(l1, 2), "5min": round(l5, 2), "15min": round(l15, 2)}
        except Exception:
            pass
        return {"1min": 0.0, "5min": 0.0, "15min": 0.0}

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

    # ------------------------------------------------------------------
    # RAM
    # ------------------------------------------------------------------
    def get_ram_usage(self) -> Dict[str, object]:
        if not psutil:
            return {"percent": 0.0, "used_gb": 0.0, "total_gb": 0.0, "available_gb": 0.0}
        vm = psutil.virtual_memory()
        return {
            "percent": round(float(vm.percent), 1),
            "used_gb": round(vm.used / (1024 ** 3), 2),
            "total_gb": round(vm.total / (1024 ** 3), 2),
            "available_gb": round(vm.available / (1024 ** 3), 2),
        }

    def get_swap_usage(self) -> Dict[str, object]:
        if not psutil:
            return {"percent": 0.0, "used_gb": 0.0, "total_gb": 0.0}
        try:
            sw = psutil.swap_memory()
            return {
                "percent": round(float(sw.percent), 1),
                "used_gb": round(sw.used / (1024 ** 3), 2),
                "total_gb": round(sw.total / (1024 ** 3), 2),
            }
        except Exception:
            return {"percent": 0.0, "used_gb": 0.0, "total_gb": 0.0}

    # ------------------------------------------------------------------
    # Network
    # ------------------------------------------------------------------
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

    def get_network_connections(self) -> int:
        if not psutil:
            return 0
        try:
            return len(psutil.net_connections())
        except Exception:
            return 0

    # ------------------------------------------------------------------
    # Disk
    # ------------------------------------------------------------------
    def get_disks_usage(self) -> List[Dict[str, object]]:
        disks: List[Dict[str, object]] = []
        if not psutil:
            return disks
        for part in psutil.disk_partitions(all=False):
            try:
                usage = psutil.disk_usage(part.mountpoint)
                disks.append({
                    "mount": part.mountpoint,
                    "device": part.device,
                    "fstype": part.fstype,
                    "percent": round(float(usage.percent), 1),
                    "free_gb": round(usage.free / (1024 ** 3), 1),
                    "used_gb": round(usage.used / (1024 ** 3), 1),
                    "total_gb": round(usage.total / (1024 ** 3), 1),
                })
            except PermissionError:
                continue
        return disks

    def get_disk_io(self) -> Dict[str, float]:
        now = time.monotonic()
        elapsed = max(now - self._last_disk_time, 0.05)
        if not psutil:
            return {"read_kbs": 0.0, "write_kbs": 0.0}

        current = psutil.disk_io_counters()
        if self._last_disk_io is None:
            self._last_disk_io = current
            self._last_disk_time = now
            return {"read_kbs": 0.0, "write_kbs": 0.0}

        read_bytes = max(current.read_bytes - self._last_disk_io.read_bytes, 0)
        write_bytes = max(current.write_bytes - self._last_disk_io.write_bytes, 0)
        self._last_disk_io = current
        self._last_disk_time = now

        return {
            "read_kbs": round((read_bytes / 1024.0) / elapsed, 1),
            "write_kbs": round((write_bytes / 1024.0) / elapsed, 1),
        }

    # ------------------------------------------------------------------
    # Battery
    # ------------------------------------------------------------------
    def get_battery(self) -> Optional[Dict[str, object]]:
        if not psutil:
            return None
        try:
            bat = psutil.sensors_battery()
            if bat is None:
                return None
            return {
                "percent": round(float(bat.percent), 1),
                "plugged": bool(bat.power_plugged),
                "secs_left": bat.secsleft if bat.secsleft is not None else -1,
            }
        except Exception:
            return None

    # ------------------------------------------------------------------
    # Processes
    # ------------------------------------------------------------------
    def get_process_count(self) -> int:
        if not psutil:
            return 0
        try:
            return len(psutil.pids())
        except Exception:
            return 0

    def get_top_processes(self, limit: int = 5) -> List[Dict[str, object]]:
        if not psutil:
            return []
        procs = []
        for p in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent"]):
            try:
                info = p.info
                procs.append({
                    "pid": info["pid"],
                    "name": info["name"] or "unknown",
                    "cpu": round(float(info["cpu_percent"] or 0), 1),
                    "mem": round(float(info["memory_percent"] or 0), 1),
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        procs.sort(key=lambda x: x["cpu"], reverse=True)
        return procs[:limit]

    # ------------------------------------------------------------------
    # System info
    # ------------------------------------------------------------------
    def get_uptime(self) -> Dict[str, int]:
        if not psutil:
            return {"seconds": 0, "formatted": "0s"}
        try:
            secs = int(time.time() - self._boot_time)
            days, remainder = divmod(secs, 86400)
            hours, remainder = divmod(remainder, 3600)
            minutes, seconds = divmod(remainder, 60)
            formatted = f"{days}d {hours}h {minutes}m {seconds}s"
            return {"seconds": secs, "formatted": formatted}
        except Exception:
            return {"seconds": 0, "formatted": "0s"}

    # ------------------------------------------------------------------
    # Alerts
    # ------------------------------------------------------------------
    def get_alerts(self) -> List[Dict[str, str]]:
        """Retorna alertas atuais baseados em limiares."""
        alerts: List[Dict[str, str]] = []

        cpu = self.get_cpu_usage()
        if cpu["total"] >= self.CPU_WARN:
            alerts.append({
                "type": "warning",
                "component": "CPU",
                "message": f"High CPU usage: {cpu['total']}%",
            })

        ram = self.get_ram_usage()
        if ram["percent"] >= self.RAM_WARN:
            alerts.append({
                "type": "warning",
                "component": "RAM",
                "message": f"High RAM usage: {ram['percent']}%",
            })

        for disk in self.get_disks_usage():
            if disk["percent"] >= self.DISK_WARN:
                alerts.append({
                    "type": "warning",
                    "component": "Disk",
                    "message": f"Low disk space on {disk['mount']}: {disk['percent']}% used",
                })

        temps = self.get_cpu_temperatures()
        for label, val in temps.items():
            if val is not None and val >= self.TEMP_WARN:
                alerts.append({
                    "type": "warning",
                    "component": "Temperature",
                    "message": f"High temperature on {label}: {val}°C",
                })

        bat = self.get_battery()
        if bat and not bat["plugged"] and bat["percent"] is not None and bat["percent"] < 20:
            alerts.append({
                "type": "warning",
                "component": "Battery",
                "message": f"Low battery: {bat['percent']}%",
            })

        return alerts

    # ------------------------------------------------------------------
    # Snapshot
    # ------------------------------------------------------------------
    def snapshot(self, per_core: bool = False) -> Dict[str, object]:
        return {
            "cpu": self.get_cpu_usage(per_core=per_core),
            "cpu_load": self.get_cpu_load_avg(),
            "temps": self.get_cpu_temperatures(),
            "ram": self.get_ram_usage(),
            "swap": self.get_swap_usage(),
            "net": self.get_network_speed(),
            "net_connections": self.get_network_connections(),
            "disks": self.get_disks_usage(),
            "disk_io": self.get_disk_io(),
            "battery": self.get_battery(),
            "process_count": self.get_process_count(),
            "uptime": self.get_uptime(),
            "alerts": self.get_alerts(),
        }