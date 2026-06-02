from infra.base_os import BaseOSInterface
from backend.models import SystemSnapshot

class ThermalAnalyzer:
    def __init__(self, os_interface: BaseOSInterface) -> None:
        self.os = os_interface

    def capture_snapshot(self) -> SystemSnapshot:
        return SystemSnapshot(
            cpu=self.os.get_cpu_status(),
            memory=self.os.get_memory_status(),
            storage_devices=self.os.get_storage_status(),
            top_processes=self.os.get_top_resource_consumers(),
            driver_alerts=self.os.get_driver_alerts(),
            background_services=self.os.get_background_services()
        )
