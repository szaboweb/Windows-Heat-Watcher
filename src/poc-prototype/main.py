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
from frontend.console_ui import ConsoleUI  # noqa: E402
from frontend.browser_ui import BrowserUI  # noqa: E402
from config import DEBUG_MODE  # noqa: E402

def main() -> None:
    # --- RENDSZERGAZDA JOG AUTOMATIKUS KERESE ---
    try:
        if not ctypes.windll.shell32.IsUserAnAdmin():
            # Ujrainditjuk a programot "runas" (Rendszergazda) parameterrel
            ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, " ".join(sys.argv[1:]), None, 1)
            sys.exit(0)
    except Exception:
        pass

    # --- MODEL BEÁLLÍTÁS TESZTELÉSHEZ ---
    # False = Ingyenes mód (Top 5 process, lakatok)
    # True  = Fizetős Pro mód (SSD SMART, Driverek, Top 10, Háttérszolgáltatások)
    IS_PRO_UNLOCKED = True 
    
    try:
        win_os = WindowsOS()
        analyzer = ThermalAnalyzer(os_interface=win_os)
        
        while True:
            snapshot = analyzer.capture_snapshot()
            ConsoleUI.render(snapshot, is_pro_unlocked=IS_PRO_UNLOCKED)
            BrowserUI.render(snapshot, is_pro_unlocked=IS_PRO_UNLOCKED)
            time.sleep(2)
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