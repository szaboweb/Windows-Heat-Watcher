import time
import sys
import os
import ctypes

current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.append(current_dir)

# Most már tiszta, abszolút névtereket használunk
from infra.windows_os import WindowsOS  # noqa: E402
from backend.analyzer import ThermalAnalyzer  # noqa: E402
from config import DEBUG_MODE  # noqa: E402

try:
    from frontend.flet_ui import FletUI  # noqa: E402
except ImportError:
    FletUI = None

try:
    from frontend.console_ui import ConsoleUI  # noqa: E402
except ImportError:
    ConsoleUI = None

def main() -> None:
    # --- RENDSZERGAZDA JOG AUTOMATIKUS KERESE ---
    try:
        if not ctypes.windll.shell32.IsUserAnAdmin():
            # Ujrainditjuk a programot "runas" (Rendszergazda) parameterrel
            ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, " ".join(sys.argv[1:]), None, 1)
            sys.exit(0)
    except Exception:
        pass

    try:
        win_os = WindowsOS()
        analyzer = ThermalAnalyzer(os_interface=win_os)

        if FletUI is not None:
            ui = FletUI(analyzer=analyzer)
            ui.run()
        elif ConsoleUI is not None:
            snapshot = analyzer.capture_snapshot()
            ConsoleUI.render(snapshot, is_pro_unlocked=True)
        else:
            raise ImportError("No supported UI backend is available")
    except KeyboardInterrupt:
        print("\nObservation stopped. Exiting safely.")
        sys.exit(0)
    except Exception as e:
        print(f"\n[FATAL ERROR] Bekovetkezett egy varatlan hiba: {e}")
        if DEBUG_MODE:
            import traceback
            traceback.print_exc()
        print("\nNyomj Enter-t a kilepeshez...")
        input()
        sys.exit(1)

if __name__ == "__main__":
    main()