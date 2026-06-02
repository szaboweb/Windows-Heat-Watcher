import time
import sys
import os

# --- ATOMBIZTOS ELÉRÉSI ÚT BEÁLLÍTÁS ---
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.append(current_dir)

# Most már tiszta, abszolút névtereket használunk
from infra.windows_os import WindowsOS
from backend.analyzer import ThermalAnalyzer
from frontend.console_ui import ConsoleUI

def main() -> None:
    # --- MODEL BEÁLLÍTÁS TESZTELÉSHEZ ---
    # False = Ingyenes mód (Top 5 process, lakatok)
    # True  = Fizetős Pro mód (SSD SMART, Driverek, Top 10, Háttérszolgáltatások)
    IS_PRO_UNLOCKED = False 
    
    win_os = WindowsOS()
    analyzer = ThermalAnalyzer(os_interface=win_os)
    
    try:
        while True:
            snapshot = analyzer.capture_snapshot()
            ConsoleUI.render(snapshot, is_pro_unlocked=IS_PRO_UNLOCKED)
            time.sleep(2)
    except KeyboardInterrupt:
        print("\nObservation stopped. Exiting safely.")
        sys.exit(0)

if __name__ == "__main__":
    main()