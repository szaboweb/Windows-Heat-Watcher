import threading
import time
import flet as ft
from backend.models import SystemSnapshot, ProcessMetric
from backend.analyzer import ThermalAnalyzer

class FletUI:
    def __init__(self, analyzer: ThermalAnalyzer) -> None:
        self.analyzer = analyzer
        self.is_pro_unlocked = True  # Default to Pro for testing, can be toggled
        self.active_tab_index = 0
        
        # State to store current snapshot
        self.last_snapshot = None

    def run(self) -> None:
        ft.app(target=self.main)

    def main(self, page: ft.Page) -> None:
        page.title = "Windows-Heat-Watch Diagnostics"
        page.theme_mode = ft.ThemeMode.DARK
        page.window_width = 1000
        page.window_height = 700
        page.window_min_width = 850
        page.window_min_height = 600
        page.padding = 0
        page.spacing = 0

        # --- UI REFERENCES/CONTROLS TO UPDATE ---
        
        # Dashboard UI controls
        self.cpu_percentage_text = ft.Text("0.00%", size=24, weight=ft.FontWeight.BOLD, color=ft.colors.BLUE_200)
        self.cpu_progress_ring = ft.ProgressRing(value=0.0, stroke_width=8, color=ft.colors.BLUE_400, bgcolor=ft.colors.SURFACE_VARIANT)
        
        self.throttling_status_text = ft.Text("Checking state...", size=16, weight=ft.FontWeight.BOLD)
        self.throttling_card = ft.Container(
            content=ft.Row([
                ft.Icon(ft.icons.THERMOSTAT_ROUNDED, size=24),
                self.throttling_status_text
            ], alignment=ft.MainAxisAlignment.CENTER),
            padding=12,
            border_radius=8,
            bgcolor=ft.colors.SURFACE_VARIANT
        )

        self.ram_percentage_text = ft.Text("0.0%", size=24, weight=ft.FontWeight.BOLD, color=ft.colors.GREEN_200)
        self.ram_progress_ring = ft.ProgressRing(value=0.0, stroke_width=8, color=ft.colors.GREEN_400, bgcolor=ft.colors.SURFACE_VARIANT)
        self.ram_detail_text = ft.Text("0.00 GB used / 0.00 GB total", size=13, color=ft.colors.ON_SURFACE_VARIANT)

        # Processes UI controls
        self.processes_table = ft.DataTable(
            columns=[
                ft.DataColumn(ft.Text("Process Name", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("PID", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("CPU (%)", weight=ft.FontWeight.BOLD)),
                ft.DataColumn(ft.Text("RAM (MB)", weight=ft.FontWeight.BOLD)),
            ],
            rows=[]
        )
        self.processes_pro_teaser = ft.Container(
            content=ft.Text("🔒 In Free version, only the top 5 CPU processes are shown. Upgrade to PRO to view all 10.", color=ft.colors.YELLOW_600, weight=ft.FontWeight.BOLD),
            padding=10,
            border_radius=6,
            bgcolor=ft.colors.with_opacity(0.1, ft.colors.YELLOW_600),
            visible=False
        )

        # Storage UI controls
        self.storage_grid = ft.Column(spacing=10, scroll=ft.ScrollMode.AUTO, expand=True)
        self.storage_lock_card = ft.Container(
            content=ft.Column([
                ft.Icon(ft.icons.LOCK_ROUNDED, size=48, color=ft.colors.YELLOW_500),
                ft.Text("PRO Feature Locked", size=20, weight=ft.FontWeight.BOLD),
                ft.Text("Unlock SSD S.M.A.R.T. health, wear levels, and temperature telemetry for €1.99.", textAlign=ft.TextAlign.CENTER),
            ], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
            bgcolor=ft.colors.with_opacity(0.1, ft.colors.SURFACE_VARIANT),
            padding=30,
            border_radius=12,
            alignment=ft.alignment.center,
            expand=True
        )

        # Drivers UI controls
        self.drivers_list = ft.Column(spacing=10, scroll=ft.ScrollMode.AUTO, expand=True)
        self.drivers_lock_card = ft.Container(
            content=ft.Column([
                ft.Icon(ft.icons.LOCK_ROUNDED, size=48, color=ft.colors.YELLOW_500),
                ft.Text("PRO Feature Locked", size=20, weight=ft.FontWeight.BOLD),
                ft.Text("Unlock real-time Windows Driver integrity checks & hardware alerts.", textAlign=ft.TextAlign.CENTER),
            ], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
            bgcolor=ft.colors.with_opacity(0.1, ft.colors.SURFACE_VARIANT),
            padding=30,
            border_radius=12,
            alignment=ft.alignment.center,
            expand=True
        )

        # Services UI controls
        self.services_list = ft.Column(spacing=8, scroll=ft.ScrollMode.AUTO, expand=True)
        self.services_lock_card = ft.Container(
            content=ft.Column([
                ft.Icon(ft.icons.LOCK_ROUNDED, size=48, color=ft.colors.YELLOW_500),
                ft.Text("PRO Feature Locked", size=20, weight=ft.FontWeight.BOLD),
                ft.Text("Unlock management and views of active background Windows services.", textAlign=ft.TextAlign.CENTER),
            ], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
            bgcolor=ft.colors.with_opacity(0.1, ft.colors.SURFACE_VARIANT),
            padding=30,
            border_radius=12,
            alignment=ft.alignment.center,
            expand=True
        )

        # Privilege status in sidebar
        self.privilege_status = ft.Text("Standard Mode", size=11, color=ft.colors.ON_SURFACE_VARIANT)

        # Main panel content switcher container
        self.content_container = ft.Container(
            padding=30,
            expand=True,
            bgcolor=ft.colors.BACKGROUND
        )

        # --- SIDEBAR NAVIGATION DESIGN ---

        def change_tab(e):
            self.active_tab_index = e.control.selected_index
            self.refresh_ui_tab()
            page.update()

        self.nav_rail = ft.NavigationRail(
            selected_index=0,
            label_type=ft.NavigationRailLabelType.ALL,
            min_width=110,
            min_extended_width=200,
            group_alignment=-0.9,
            destinations=[
                ft.NavigationRailDestination(
                    icon=ft.icons.DASHBOARD_ROUNDED,
                    selected_icon=ft.icons.DASHBOARD_ROUNDED,
                    label="Dashboard",
                ),
                ft.NavigationRailDestination(
                    icon=ft.icons.LIST_ALT_ROUNDED,
                    selected_icon=ft.icons.LIST_ALT_ROUNDED,
                    label="Processes",
                ),
                ft.NavigationRailDestination(
                    icon=ft.icons.STORAGE_ROUNDED,
                    selected_icon=ft.icons.STORAGE_ROUNDED,
                    label="Storage",
                ),
                ft.NavigationRailDestination(
                    icon=ft.icons.WARNING_ROUNDED,
                    selected_icon=ft.icons.WARNING_ROUNDED,
                    label="Drivers",
                ),
                ft.NavigationRailDestination(
                    icon=ft.icons.SETTINGS_INPUT_COMPONENT_ROUNDED,
                    selected_icon=ft.icons.SETTINGS_INPUT_COMPONENT_ROUNDED,
                    label="Services",
                ),
            ],
            on_change=change_tab,
            bgcolor=ft.colors.SURFACE
        )

        def pro_toggle_changed(e):
            self.is_pro_unlocked = e.control.value
            self.refresh_ui_tab()
            page.update()

        self.pro_toggle = ft.Switch(
            label="PRO Simulator",
            value=self.is_pro_unlocked,
            on_change=pro_toggle_changed,
            active_color=ft.colors.YELLOW_600
        )

        sidebar_container = ft.Container(
            content=ft.Column([
                # Logo & App Title
                ft.Container(
                    content=ft.Column([
                        ft.Icon(ft.icons.FLAME_ROUNDED, size=40, color=ft.colors.ORANGE_400),
                        ft.Text("Heat-Watch", size=18, weight=ft.FontWeight.BOLD),
                        self.privilege_status
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                    padding=20,
                    alignment=ft.alignment.center
                ),
                ft.Divider(height=1, thickness=1),
                
                # Navigation items
                ft.Container(content=self.nav_rail, expand=True),
                
                ft.Divider(height=1, thickness=1),
                # Settings & Toggle
                ft.Container(
                    content=ft.Column([
                        self.pro_toggle,
                        ft.Text("Ver: 1.0.0 (PoC)", size=10, color=ft.colors.ON_SURFACE_VARIANT)
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                    padding=15,
                    alignment=ft.alignment.center
                )
            ], spacing=0),
            width=130,
            bgcolor=ft.colors.SURFACE,
            border=ft.border.only(right=ft.BorderSide(1, ft.colors.SURFACE_VARIANT))
        )

        # Assemble the UI Layout
        page.add(
            ft.Row([
                sidebar_container,
                self.content_container
            ], expand=True, spacing=0)
        )

        # Initial UI render
        self.refresh_ui_tab()
        page.update()

        # Start background thread to capture snapshots and update variables
        def background_thread():
            while True:
                try:
                    snapshot = self.analyzer.capture_snapshot()
                    self.last_snapshot = snapshot
                    self.update_telemetry_fields()
                    page.update()
                except Exception as ex:
                    print(f"Background capture error: {ex}")
                time.sleep(2)

        t = threading.Thread(target=background_thread, daemon=True)
        t.start()

    # --- UI UPDATE LOGIC ---

    def update_telemetry_fields(self) -> None:
        if not self.last_snapshot:
            return

        # 1. Update privilege mode string
        priv_str = "ADVANCED (ADMIN)" if self.last_snapshot.cpu.is_admin_mode else "STANDARD (USER)"
        self.privilege_status.value = priv_str
        self.privilege_status.color = ft.colors.GREEN_400 if self.last_snapshot.cpu.is_admin_mode else ft.colors.ON_SURFACE_VARIANT

        # 2. Update CPU Core controls
        cpu_pct = self.last_snapshot.cpu.max_frequency_percentage
        self.cpu_percentage_text.value = f"{cpu_pct:.2f}%"
        self.cpu_progress_ring.value = cpu_pct / 100.0
        
        if self.last_snapshot.cpu.is_throttling:
            self.throttling_status_text.value = "⚠️ CRITICAL THERMAL THROTTLING!"
            self.throttling_status_text.color = ft.colors.RED_100
            self.throttling_card.bgcolor = ft.colors.RED_900
        else:
            self.throttling_status_text.value = "✅ THERMAL STATE: NORMAL"
            self.throttling_status_text.color = ft.colors.GREEN_100
            self.throttling_card.bgcolor = ft.colors.GREEN_900

        # 3. Update RAM Core controls
        ram = self.last_snapshot.memory
        self.ram_percentage_text.value = f"{ram.usage_percentage}%"
        self.ram_progress_ring.value = ram.usage_percentage / 100.0
        self.ram_detail_text.value = f"{ram.used_gb:.2f} GB used / {ram.total_gb:.2f} GB total"

        # 4. Update Processes list rows
        self.processes_pro_teaser.visible = not self.is_pro_unlocked
        
        limit = 10 if self.is_pro_unlocked else 5
        self.processes_table.rows.clear()
        for proc in self.last_snapshot.top_processes[:limit]:
            self.processes_table.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(proc.name, weight=ft.FontWeight.W_500)),
                        ft.DataCell(ft.Text(str(proc.pid))),
                        ft.DataCell(ft.Text(f"{proc.cpu_usage}%", color=ft.colors.RED_200 if proc.cpu_usage > 20 else None)),
                        ft.DataCell(ft.Text(f"{proc.memory_usage_mb:.1f} MB")),
                    ]
                )
            )

        # 5. Update Storage Grid if Pro
        if self.is_pro_unlocked:
            self.storage_grid.controls.clear()
            if not self.last_snapshot.storage_devices:
                self.storage_grid.controls.append(
                    ft.Text("No storage telemetry available.", italic=True, color=ft.colors.ON_SURFACE_VARIANT)
                )
            for disk in self.last_snapshot.storage_devices:
                wear = f"{disk.wear_level_percentage}%" if disk.wear_level_percentage is not None else "N/A"
                temp = f"{disk.temperature_celsius}°C" if disk.temperature_celsius is not None else "N/A"
                
                # Card colors based on health/temp thresholds
                temp_color = ft.colors.GREEN_400
                if disk.temperature_celsius and disk.temperature_celsius > 55:
                    temp_color = ft.colors.RED_400
                elif disk.temperature_celsius and disk.temperature_celsius > 45:
                    temp_color = ft.colors.YELLOW_400

                self.storage_grid.controls.append(
                    ft.Card(
                        content=ft.Container(
                            content=ft.Column([
                                ft.Row([
                                    ft.Icon(ft.icons.SD_STORAGE_ROUNDED, color=ft.colors.BLUE_400),
                                    ft.Text(disk.model_name, weight=ft.FontWeight.BOLD, size=14, overflow=ft.TextOverflow.ELLIPSIS),
                                ], spacing=8),
                                ft.Divider(height=10),
                                ft.Row([
                                    ft.Text(f"Type: {disk.media_type}", size=12),
                                    ft.Text(f"Life Used: {wear}", size=12, color=ft.colors.YELLOW_600 if disk.wear_level_percentage and disk.wear_level_percentage > 80 else None),
                                    ft.Text(f"Temp: {temp}", size=12, color=temp_color, weight=ft.FontWeight.BOLD),
                                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
                            ]),
                            padding=15
                        ),
                        bgcolor=ft.colors.SURFACE_VARIANT
                    )
                )

        # 6. Update Drivers alert list
        if self.is_pro_unlocked:
            self.drivers_list.controls.clear()
            if not self.last_snapshot.driver_alerts:
                self.drivers_list.controls.append(
                    ft.Row([
                        ft.Icon(ft.icons.CHECK_CIRCLE_ROUNDED, color=ft.colors.GREEN_400),
                        ft.Text("No driver or device errors detected.", color=ft.colors.GREEN_200)
                    ], spacing=10)
                )
            for alert in self.last_snapshot.driver_alerts:
                self.drivers_list.controls.append(
                    ft.Card(
                        content=ft.Container(
                            content=ft.Row([
                                ft.Icon(ft.icons.WARNING_ROUNDED, color=ft.colors.RED_400),
                                ft.Column([
                                    ft.Text(alert.device_name, weight=ft.FontWeight.BOLD),
                                    ft.Text(f"Config Manager Error Code: {alert.error_code}", size=12, color=ft.colors.ON_SURFACE_VARIANT)
                                ], expand=True)
                            ], spacing=12),
                            padding=12
                        ),
                        bgcolor=ft.colors.with_opacity(0.1, ft.colors.RED_900)
                    )
                )

        # 7. Update Services list
        if self.is_pro_unlocked:
            self.services_list.controls.clear()
            for srv in self.last_snapshot.background_services[:10]:
                self.services_list.controls.append(
                    ft.Container(
                        content=ft.Row([
                            ft.Icon(ft.icons.PLAY_ARROW_ROUNDED, color=ft.colors.GREEN_400, size=18),
                            ft.Text(srv.name, weight=ft.FontWeight.BOLD, size=13),
                            ft.Text(f"({srv.display_name})", size=12, color=ft.colors.ON_SURFACE_VARIANT, overflow=ft.TextOverflow.ELLIPSIS)
                        ], alignment=ft.MainAxisAlignment.START, spacing=8),
                        padding=8,
                        border_radius=4,
                        bgcolor=ft.colors.with_opacity(0.05, ft.colors.ON_SURFACE)
                    )
                )

    def refresh_ui_tab(self) -> None:
        """Handles switching between different sub-views."""
        title_style = ft.TextStyle(size=22, weight=ft.FontWeight.BOLD, color=ft.colors.PRIMARY)
        
        # 1. Dashboard View Page
        if self.active_tab_index == 0:
            self.content_container.content = ft.Column([
                ft.Text("Core Telemetry Dashboard", style=title_style),
                ft.Text("Real-time tracking of thermal throttling thresholds and memory reservation metrics.", color=ft.colors.ON_SURFACE_VARIANT),
                ft.Divider(height=20),
                
                # Health Cards Row
                ft.Row([
                    # CPU Card
                    ft.Card(
                        content=ft.Container(
                            content=ft.Column([
                                ft.Text("CPU Clock Frequency", weight=ft.FontWeight.BOLD, size=16),
                                ft.Divider(height=10),
                                ft.Row([
                                    self.cpu_progress_ring,
                                    self.cpu_percentage_text
                                ], alignment=ft.MainAxisAlignment.SPACE_EVENLY, spacing=20),
                                ft.Text("Frequency relative to factory baseline.", size=12, color=ft.colors.ON_SURFACE_VARIANT),
                                self.throttling_card
                            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=15),
                            padding=20,
                            width=380
                        ),
                        bgcolor=ft.colors.SURFACE
                    ),
                    # RAM Card
                    ft.Card(
                        content=ft.Container(
                            content=ft.Column([
                                ft.Text("System Memory (RAM)", weight=ft.FontWeight.BOLD, size=16),
                                ft.Divider(height=10),
                                ft.Row([
                                    self.ram_progress_ring,
                                    self.ram_percentage_text
                                ], alignment=ft.MainAxisAlignment.SPACE_EVENLY, spacing=20),
                                self.ram_detail_text,
                                ft.Text("High reservation rate might affect background multitasking.", size=12, color=ft.colors.ON_SURFACE_VARIANT)
                            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=15),
                            padding=20,
                            width=380
                        ),
                        bgcolor=ft.colors.SURFACE
                    )
                ], spacing=20, alignment=ft.MainAxisAlignment.START),
            ], spacing=10)

        # 2. Processes View Page
        elif self.active_tab_index == 1:
            self.content_container.content = ft.Column([
                ft.Text("Top Resource Consumers", style=title_style),
                ft.Text("Real-time list of background software consuming system bandwidth.", color=ft.colors.ON_SURFACE_VARIANT),
                ft.Divider(height=20),
                self.processes_pro_teaser,
                ft.Container(
                    content=self.processes_table,
                    border_radius=8,
                    border=ft.border.all(1, ft.colors.SURFACE_VARIANT),
                    bgcolor=ft.colors.SURFACE,
                    expand=True
                )
            ], spacing=10)

        # 3. Storage View Page
        elif self.active_tab_index == 2:
            self.content_container.content = ft.Column([
                ft.Text("SSD & Storage Telemetry", style=title_style),
                ft.Text("Monitor Wear-level percentages and internal SSD temperatures.", color=ft.colors.ON_SURFACE_VARIANT),
                ft.Divider(height=20),
                self.storage_grid if self.is_pro_unlocked else self.storage_lock_card
            ], spacing=10)

        # 4. Drivers View Page
        elif self.active_tab_index == 3:
            self.content_container.content = ft.Column([
                ft.Text("Driver & Device manager Integrity", style=title_style),
                ft.Text("Live scanning of Windows PnP Entity exceptions and missing device connections.", color=ft.colors.ON_SURFACE_VARIANT),
                ft.Divider(height=20),
                self.drivers_list if self.is_pro_unlocked else self.drivers_lock_card
            ], spacing=10)

        # 5. Services View Page
        elif self.active_tab_index == 4:
            self.content_container.content = ft.Column([
                ft.Text("Background Windows Services", style=title_style),
                ft.Text("List of active background processes for diagnostic tuning.", color=ft.colors.ON_SURFACE_VARIANT),
                ft.Divider(height=20),
                self.services_list if self.is_pro_unlocked else self.services_lock_card
            ], spacing=10)

        # Force field synchronization with newly built UI controls
        self.update_telemetry_fields()
