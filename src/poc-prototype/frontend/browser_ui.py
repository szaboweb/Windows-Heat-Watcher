import os
import webbrowser
from backend.models import SystemSnapshot

class BrowserUI:
    _browser_opened = False

    @classmethod
    def render(cls, snapshot: SystemSnapshot, is_pro_unlocked: bool) -> None:
        # HTML felület felépítése
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta http-equiv="refresh" content="2">
    <title>Windows-Heat-Watch Diagnostics</title>
    <style>
        body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #121212; color: #e0e0e0; padding: 20px; margin: 0; }}
        .container {{ max-width: 900px; margin: auto; background: #1e1e1e; padding: 20px; border-radius: 8px; box-shadow: 0 4px 8px rgba(0,0,0,0.5); }}
        h1, h2, h3 {{ color: #64b5f6; margin-top: 0; }}
        .critical {{ color: #ef5350; font-weight: bold; }}
        .normal {{ color: #66bb6a; font-weight: bold; }}
        .pro {{ color: #ffd54f; font-weight: bold; }}
        .section {{ margin-bottom: 20px; border-bottom: 1px solid #333; padding-bottom: 15px; }}
        table {{ width: 100%; border-collapse: collapse; margin-top: 10px; }}
        th, td {{ border: 1px solid #333; padding: 10px; text-align: left; }}
        th {{ background-color: #2c2c2c; color: #64b5f6; }}
        tr:nth-child(even) {{ background-color: #252525; }}
        ul {{ list-style-type: none; padding: 0; }}
        li {{ padding: 5px 0; }}
        .footer {{ font-size: 0.9em; color: #888; text-align: center; margin-top: 20px; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>WINDOWS-HEAT-WATCH DIAGNOSTICS</h1>
        <div class="section">
            <p><strong>Privilege Mode:</strong> {"ADVANCED (ADMIN)" if snapshot.cpu.is_admin_mode else "STANDARD (LIMITED/CORPORATE)"}</p>
            <p><strong>App Version:</strong> {"💎 PRO VERSION ACTIVE" if is_pro_unlocked else "🆓 FREE VERSION (Basic Safety Monitoring)"}</p>
        </div>
        
        <div class="section">
            <h3>Core Telemetry</h3>
            <p><strong>CPU Frequency:</strong> {snapshot.cpu.max_frequency_percentage:.2f}% of factory baseline</p>
            <p><strong>Thermal State:</strong> <span class="{'critical' if snapshot.cpu.is_throttling else 'normal'}">{"⚠️ CRITICAL THERMAL THROTTLING DETECTED!" if snapshot.cpu.is_throttling else "✅ NORMAL (Full Speed)"}</span></p>
            <p><strong>Memory (RAM):</strong> {snapshot.memory.used_gb} GB used / {snapshot.memory.total_gb} GB total ({snapshot.memory.usage_percentage}% Reservation)</p>
        </div>
"""
        if not is_pro_unlocked:
            html += """
        <div class="section pro-teasers">
            <p class="pro">[🔒 PRO FEATURE] SSD S.M.A.R.T. Age & Detailed Wear Telemetry</p>
            <p class="pro">[🔒 PRO FEATURE] Windows Driver Latency & Device Manager Alerts</p>
            <p class="pro">[🔒 PRO FEATURE] Active Windows Background Services (ON/OFF Controller)</p>
        </div>
"""
        else:
            html += "        <div class=\"section\">\n            <h3>Storage Devices (SSD/HDD Health)</h3>\n            <ul>\n"
            for disk in snapshot.storage_devices:
                wear = f"{disk.wear_level_percentage}% life used" if disk.wear_level_percentage is not None else "N/A"
                temp = f"{disk.temperature_celsius}&deg;C" if disk.temperature_celsius is not None else "N/A"
                html += f"                <li>&bull; [{disk.media_type}] <strong>{disk.model_name}</strong> | Wear: {wear} | Temp: {temp}</li>\n"
            html += "            </ul>\n        </div>\n        <div class=\"section\">\n            <h3>⚠️ Driver & Device Alerts</h3>\n            <ul>\n"
            if not snapshot.driver_alerts:
                html += "                <li>&bull; No driver issues detected.</li>\n"
            for alert in snapshot.driver_alerts:
                html += f"                <li>&bull; Hardware Error: '{alert.device_name}' (Code {alert.error_code})</li>\n"
            html += "            </ul>\n        </div>\n        <div class=\"section\">\n            <h3>Active Background Services</h3>\n            <ul>\n"
            for srv in snapshot.background_services[:5]:
                html += f"                <li>&bull; [{srv.status}] {srv.name} ({srv.display_name[:30]})</li>\n"
            html += "            </ul>\n        </div>\n"

        html += """
        <div class="section">
            <h3>Top Resource Consumers</h3>
            <table>
                <tr><th>Process Name</th><th>PID</th><th>CPU (%)</th><th>RAM (MB)</th></tr>
"""
        limit = 10 if is_pro_unlocked else 5
        for proc in snapshot.top_processes[:limit]:
            html += f"                <tr><td>{proc.name}</td><td>{proc.pid}</td><td>{proc.cpu_usage}</td><td>{proc.memory_usage_mb} MB</td></tr>\n"
        html += "            </table>\n        </div>\n"
        
        if not is_pro_unlocked:
            html += '        <p class="footer"><em>[💡 Upgrade to PRO for 1.99€ to unlock Top 10 processes & deeper tools]</em></p>\n'
            
        html += "    </div>\n</body>\n</html>"

        # Fájlba mentés a helyi könyvtárba
        file_path = os.path.abspath("heat_watch_dashboard.html")
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(html)
            
        # Az első indításnál megnyitjuk a böngészőt (new=1 új ablakot kér, ha a böngésző támogatja)
        if not cls._browser_opened:
            webbrowser.open(f"file://{file_path}", new=1)
            cls._browser_opened = True