import subprocess
from typing import List

# JAVÍTÁS: base_os helyett infra.base_os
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

    def _execute_ps(self, command: str) -> str:
        utf8_command = f"[Console]::OutputEncoding = [System.Text.Encoding]::UTF8; {command}"
        try:
            result = subprocess.run(
                [POWERSHELL_PATH, "-NoProfile", "-Command", utf8_command],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                # JAVÍTÁS: utf-8 kódolást használunk cp1252 helyett, 
                # és ha ismeretlen karakter jön, nem omlik össze (errors='replace')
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
        output = self._execute_ps(CMD_THROTTLING_STANDARD)
        try: freq_pct = float(output.replace(',', '.'))
        except ValueError: freq_pct = 100.0
        return CpuStatus(max_frequency_percentage=freq_pct, is_throttling=freq_pct < THROTTLING_FREQUENCY_THRESHOLD, is_admin_mode=self.is_admin)

    def get_memory_status(self) -> MemoryStatus:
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
        return devices

    def get_driver_alerts(self) -> List[DriverAlert]:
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
        return alerts

    def get_background_services(self) -> List[WindowsService]:
        output = self._execute_ps(CMD_BACKGROUND_SERVICES)
        services: List[WindowsService] = []
        if not output: return services
        for line in output.splitlines():
            if '|' in line:
                parts = line.split('|')
                if len(parts) == 3:
                    name, disp, status = parts
                    services.append(WindowsService(name=name.strip(), display_name=disp.strip(), status=status.strip()))
        return services

    def get_top_resource_consumers(self) -> List[ProcessMetric]:
        cmd = CMD_TOP_PROCESSES.format(count=TOP_PROCESS_COUNT)
        output = self._execute_ps(cmd)
        metrics: List[ProcessMetric] = []
        if not output: return metrics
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
        return metrics
