from abc import ABC, abstractmethod
from typing import List
# KÉT PONT TÖRLÉSE (..backend helyett backend)
from backend.models import CpuStatus, ProcessMetric, StorageStatus, MemoryStatus, DriverAlert, WindowsService

class BaseOSInterface(ABC):
    @abstractmethod
    def check_privilege_level(self) -> bool: pass
    @abstractmethod
    def get_cpu_status(self) -> CpuStatus: pass
    @abstractmethod
    def get_memory_status(self) -> MemoryStatus: pass
    @abstractmethod
    def get_storage_status(self) -> List[StorageStatus]: pass
    @abstractmethod
    def get_driver_alerts(self) -> List[DriverAlert]: pass
    @abstractmethod
    def get_top_resource_consumers(self) -> List[ProcessMetric]: pass
    @abstractmethod
    def get_background_services(self) -> List[WindowsService]: pass