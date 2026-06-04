import os
from backend.models import SystemSnapshot

class ConsoleUI:
    @staticmethod
    def render(snapshot: SystemSnapshot, is_pro_unlocked: bool) -> None:
        os.system('clear' if os.name == 'posix' else 'cls')
        print("=" * 70)
        print("                WINDOWS-HEAT-WATCH DIAGNOSTICS (PoC)")
        print("=" * 70)
        
        mode_str = "ADVANCED (ADMIN)" if snapshot.cpu.is_admin_mode else "STANDARD (LIMITED/CORPORATE)"
        ver_str = "💎 PRO VERSION ACTIVE" if is_pro_unlocked else "🆓 FREE VERSION (Basic Safety Monitoring)"
        print(f"Privilege Mode : {mode_str}")
        print(f"App Version    : {ver_str}")
        print("-" * 70)
        
        # FREE metrics
        throttle_status = "⚠️  CRITICAL THERMAL THROTTLING DETECTED!" if snapshot.cpu.is_throttling else "✅ NORMAL (Full Speed)"
        print(f"CPU Frequency  : {snapshot.cpu.max_frequency_percentage:.2f}% of factory baseline")
        print(f"Thermal State  : {throttle_status}")
        print("-" * 70)
        print(f"Memory (RAM)   : {snapshot.memory.used_gb} GB used / {snapshot.memory.total_gb} GB total ({snapshot.memory.usage_percentage}% Reservation Rate)")
        print("-" * 70)
        
        if not is_pro_unlocked:
            print("[🔒 PRO FEATURE] SSD S.M.A.R.T. Age & Detailed Wear Telemetry")
            print("[🔒 PRO FEATURE] Windows Driver Latency & Device Manager Alerts")
            print("[🔒 PRO FEATURE] Active Windows Background Services (ON/OFF Controller)")
            print("-" * 70)
            print(f"Top 5 Heavyweight Resource Consumers (Tracking by PID):")
        else:
            print("Storage Devices (All SSD/HDD Types Health & Wear):")
            for disk in snapshot.storage_devices:
                wear = f"{disk.wear_level_percentage}% life used" if disk.wear_level_percentage is not None else "N/A"
                temp = f"{disk.temperature_celsius}°C" if disk.temperature_celsius is not None else "N/A"
                print(f"  • [{disk.media_type}] {disk.model_name:<25} | Wear: {wear:<12} | Temp: {temp}")
            print("-" * 70)
            
            print("⚠️  Driver & Device Manager Integrity Alerts:")
            if not snapshot.driver_alerts: print("  • No driver issues detected.")
            for alert in snapshot.driver_alerts: print(f"  • Hardware Error: '{alert.device_name}' (Code {alert.error_code})")
            print("-" * 70)
            
            print("Active Windows Background Services (Pro Power Management):")
            for srv in snapshot.background_services[:5]: print(f"  • [{srv.status}] {srv.name} ({srv.display_name[:30]})")
            print("-" * 70)
            print(f"Top 10 Heavyweight Resource Consumers (Tracking by PID):")

        print(f"{'Process Name':<25} | {'PID':<6} | {'CPU (%)':<7} | {'RAM (MB)':<10}")
        print("-" * 70)
        limit = 10 if is_pro_unlocked else 5
        for proc in snapshot.top_processes[:limit]:
            print(f"{proc.name:<25} | {proc.pid:<6} | {proc.cpu_usage:<7} | {proc.memory_usage_mb:<10} MB")
        
        if not is_pro_unlocked:
            print("-" * 70)
            print("[💡 Upgrade to PRO for 1.99€ to unlock Top 10 processes & deeper tools]")
        print("=" * 70)
        print("Press Ctrl+C to stop real-time monitoring.")
