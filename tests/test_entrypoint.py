import os
import runpy
import sys
from pathlib import Path


def test_root_main_launches_existing_entrypoint(tmp_path):
    repo_root = Path(__file__).resolve().parents[1]
    launcher = repo_root / "main.py"
    assert launcher.exists()

    target_main = repo_root / "src" / "poc-prototype" / "main.py"
    assert target_main.exists()

    old_cwd = os.getcwd()
    os.chdir(repo_root)
    try:
        with __import__("contextlib").redirect_stdout(__import__("io").StringIO()):
            with __import__("contextlib").redirect_stderr(__import__("io").StringIO()):
                runpy.run_path(str(launcher), run_name="__main__")
    except SystemExit as exc:
        assert exc.code in {0, 1}
    finally:
        os.chdir(old_cwd)
