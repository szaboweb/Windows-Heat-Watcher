from dataclasses import dataclass
from typing import List, Optional

@dataclass
class ProcessMetric:
    name: str
    pid: int
    cpu_usage: float
    memory_usage_mb: float

@dataclass
class CpuStatus:
    max_frequency_percentage: float
    is_throttling: bool
    is_admin_mode: bool

@dataclass
class StorageStatus:
    model_name: str
    media_type: str
    wear_level_percentage: Optional[int]
    temperature_celsius: Optional[float]

@dataclass
class MemoryStatus:
    total_gb: float
    used_gb: float
    free_gb: float
    usage_percentage: float

@dataclass
class DriverAlert:
    device_name: str
    error_code: int

@dataclass
class WindowsService:
    name: str
    display_name: str
    status: str

@dataclass
class SystemSnapshot:
    cpu: CpuStatus
    memory: MemoryStatus
    storage_devices: List[StorageStatus]
    top_processes: List[ProcessMetric]
    driver_alerts: List[DriverAlert]
    background_services: List[WindowsService]
