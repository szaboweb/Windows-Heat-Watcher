import subprocess
import time
from typing import List
import psutil

from infra.base_os import BaseOSInterface
from backend.models import CpuStatus, ProcessMetric, StorageStatus, MemoryStatus, DriverAlert, WindowsService
from config import (
    POWERSHELL_PATH, CMD_CHECK_ADMIN, CMD_THROTTLING_STANDARD, 
    CMD_TOP_PROCESSES, THROTTLING_FREQUENCY_THRESHOLD, TOP_PROCESS_COUNT,
    CMD_STORAGE_HEALTH, CMD_MEMORY_STATUS, CMD_DEVICE_ERRORS, CMD_BACKGROUND_SERVICES,
    DEBUG_MODE
)

class WindowsOS(BaseOSInterface):
    def __init__(self) -> None:
        self.is_admin = self.check_privilege_level()
        self._proc_cache = {}
        
        # Caching slow queries
        self._cache_storage = None
        self._cache_storage_time = 0.0
        
        self._cache_drivers = None
        self._cache_drivers_time = 0.0
        
        self._cache_services = None
        self._cache_services_time = 0.0

    def _execute_ps(self, command: str) -> str:
        utf8_command = f"[Console]::OutputEncoding = [System.Text.Encoding]::UTF8; {command}"
        try:
            result = subprocess.run(
                [POWERSHELL_PATH, "-NoProfile", "-Command", utf8_command],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding='utf-8',
                errors='replace'
            )
            if result.returncode != 0:
                if DEBUG_MODE:
                    print(f"\n[DEBUG-OS] PowerShell Error (Code {result.returncode}) Command: {command[:80]}...")
                    if result.stderr:
                        print(f"[DEBUG-OS] Stderr: {result.stderr.strip()}")
                return ""
            return result.stdout.strip()
        except Exception as e:
            if DEBUG_MODE:
                print(f"\n[DEBUG-OS] Subprocess Exception: {e}")
            return ""

    def check_privilege_level(self) -> bool:
        try:
            result = subprocess.run([POWERSHELL_PATH, "-NoProfile", "-Command", CMD_CHECK_ADMIN], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            return result.returncode == 0
        except Exception as e:
            if DEBUG_MODE:
                print(f"\n[DEBUG-OS] Admin check failed: {e}")
            return False

    def get_cpu_status(self) -> CpuStatus:
        try:
            cpu_freq = psutil.cpu_freq()
            if cpu_freq and cpu_freq.max > 0:
                freq_pct = (cpu_freq.current / cpu_freq.max) * 100.0
            else:
                freq_pct = 100.0
        except Exception:
            output = self._execute_ps(CMD_THROTTLING_STANDARD)
            try: freq_pct = float(output.replace(',', '.'))
            except ValueError: freq_pct = 100.0
            
        freq_pct = min(freq_pct, 100.0)
        return CpuStatus(
            max_frequency_percentage=freq_pct, 
            is_throttling=freq_pct < THROTTLING_FREQUENCY_THRESHOLD, 
            is_admin_mode=self.is_admin
        )

    def get_memory_status(self) -> MemoryStatus:
        try:
            mem = psutil.virtual_memory()
            total_gb = round(mem.total / (1024 ** 3), 2)
            used_gb = round(mem.used / (1024 ** 3), 2)
            free_gb = round(mem.available / (1024 ** 3), 2)
            usage_pct = round(mem.percent, 2)
            return MemoryStatus(total_gb, used_gb, free_gb, usage_pct)
        except Exception:
            output = self._execute_ps(CMD_MEMORY_STATUS)
            if not output or '|' not in output: return MemoryStatus(0.0, 0.0, 0.0, 0.0)
            try:
                total_kb, free_kb = map(float, output.split('|'))
                total_gb = round(total_kb / (1024 * 1024), 2)
                free_gb = round(free_kb / (1024 * 1024), 2)
                used_gb = round(total_gb - free_gb, 2)
                return MemoryStatus(total_gb, used_gb, free_gb, round((used_gb / total_gb) * 100, 2) if total_gb > 0 else 0.0)
            except ValueError: return MemoryStatus(0.0, 0.0, 0.0, 0.0)

    def get_storage_status(self) -> List[StorageStatus]:
        now = time.time()
        if self._cache_storage is not None and now - self._cache_storage_time < 30.0:
            return self._cache_storage
            
        output = self._execute_ps(CMD_STORAGE_HEALTH)
        devices: List[StorageStatus] = []
        if not output: return devices
        for line in output.splitlines():
            if '|' in line:
                parts = line.split('|')
                if len(parts) == 4:
                    name, m_type, wear_str, temp_str = parts
                    try:
                        wear = int(wear_str) if wear_str.strip() and wear_str.strip() != "0" else None
                        temp = float(temp_str) if temp_str.strip() and temp_str.strip() != "0" else None
                    except ValueError: wear, temp = None, None
                    devices.append(StorageStatus(model_name=name.strip(), media_type=m_type.strip(), wear_level_percentage=wear, temperature_celsius=temp))
        
        self._cache_storage = devices
        self._cache_storage_time = now
        return devices

    def get_driver_alerts(self) -> List[DriverAlert]:
        now = time.time()
        if self._cache_drivers is not None and now - self._cache_drivers_time < 30.0:
            return self._cache_drivers
            
        output = self._execute_ps(CMD_DEVICE_ERRORS)
        alerts: List[DriverAlert] = []
        if not output: return alerts
        for line in output.splitlines():
            if '|' in line:
                parts = line.split('|')
                if len(parts) == 2:
                    name, code_str = parts
                    try: alerts.append(DriverAlert(device_name=name.strip(), error_code=int(code_str.strip())))
                    except ValueError: continue
                    
        self._cache_drivers = alerts
        self._cache_drivers_time = now
        return alerts

    def get_background_services(self) -> List[WindowsService]:
        now = time.time()
        if self._cache_services is not None and now - self._cache_services_time < 10.0:
            return self._cache_services
            
        services: List[WindowsService] = []
        try:
            for srv in psutil.win_service_iter():
                try:
                    info = srv.as_dict()
                    status = info.get('status')
                    if status == 'running':
                        services.append(WindowsService(
                            name=info.get('name', ''),
                            display_name=info.get('display_name', ''),
                            status='Running'
                        ))
                except Exception:
                    continue
        except Exception:
            output = self._execute_ps(CMD_BACKGROUND_SERVICES)
            if output:
                for line in output.splitlines():
                    if '|' in line:
                        parts = line.split('|')
                        if len(parts) == 3:
                            name, disp, status = parts
                            services.append(WindowsService(name=name.strip(), display_name=disp.strip(), status=status.strip()))
                            
        self._cache_services = services
        self._cache_services_time = now
        return services

    def get_top_resource_consumers(self) -> List[ProcessMetric]:
        metrics: List[ProcessMetric] = []
        current_pids = set()
        
        try:
            for proc in psutil.process_iter():
                pid = proc.pid
                current_pids.add(pid)
                if pid not in self._proc_cache:
                    self._proc_cache[pid] = proc
                    try:
                        proc.cpu_percent()
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        pass

            for dead_pid in list(self._proc_cache.keys()):
                if dead_pid not in current_pids:
                    del self._proc_cache[dead_pid]

            for pid, proc in list(self._proc_cache.items()):
                try:
                    cpu = proc.cpu_percent()
                    cpu_normalized = cpu / (psutil.cpu_count() or 1)
                    mem_info = proc.memory_info()
                    mem_mb = mem_info.rss / (1024 * 1024)
                    
                    metrics.append(ProcessMetric(
                        name=proc.name(),
                        pid=pid,
                        cpu_usage=round(cpu_normalized, 2),
                        memory_usage_mb=round(mem_mb, 2)
                    ))
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    self._proc_cache.pop(pid, None)
        except Exception as e:
            if DEBUG_MODE:
                print(f"[DEBUG-OS] Failed to get processes via psutil: {e}")
            # Fallback
            cmd = CMD_TOP_PROCESSES.format(count=TOP_PROCESS_COUNT)
            output = self._execute_ps(cmd)
            if output:
                for line in output.splitlines():
                    if '|' in line:
                        parts = line.split('|')
                        if len(parts) == 4:
                            try:
                                name, pid_str, cpu_str, mem_str = parts
                                cpu_val = float(cpu_str.replace(',', '.')) if cpu_str.strip() else 0.0
                                mem_val = float(mem_str) / (1024 * 1024) if mem_str.strip() else 0.0
                                metrics.append(ProcessMetric(name=name.strip(), pid=int(pid_str.strip()), cpu_usage=round(cpu_val, 2), memory_usage_mb=round(mem_val, 2)))
                            except ValueError: continue
                            
        metrics.sort(key=lambda x: (x.cpu_usage, x.memory_usage_mb), reverse=True)
        return metrics

