import os
import runpy
import sys


if __name__ == "__main__":
    project_root = os.path.dirname(os.path.abspath(__file__))
    target_main = os.path.join(project_root, "src", "poc-prototype", "main.py")
    if not os.path.exists(target_main):
        raise FileNotFoundError(f"Application entry point not found: {target_main}")

    sys.path.insert(0, os.path.dirname(target_main))
    runpy.run_path(target_main, run_name="__main__")
