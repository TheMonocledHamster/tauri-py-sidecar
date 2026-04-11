from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = ROOT / "backend-python"
DIST_DIR = BACKEND_DIR / "dist"
TAURI_BIN_DIR = ROOT / "src-tauri" / "binaries"


def platform_binary_name() -> str:
    if sys.platform.startswith("win"):
        return "portfolio-backend-x86_64-pc-windows-msvc.exe"
    if sys.platform == "darwin":
        return "portfolio-backend-aarch64-apple-darwin"
    return "portfolio-backend-x86_64-unknown-linux-gnu"


def main() -> int:
    command = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--onefile",
        "--name",
        "portfolio-backend",
        "--collect-all",
        "polars",
        "--paths",
        str(BACKEND_DIR),
        str(BACKEND_DIR / "portfolio_backend" / "main.py"),
    ]

    if sys.platform.startswith("win"):
        command.insert(5, "--noconsole")

    subprocess.run(command, cwd=BACKEND_DIR, check=True)

    built_executable = DIST_DIR / (
        "portfolio-backend.exe" if sys.platform.startswith("win") else "portfolio-backend"
    )
    TAURI_BIN_DIR.mkdir(parents=True, exist_ok=True)
    target = TAURI_BIN_DIR / platform_binary_name()
    shutil.copy2(built_executable, target)
    print(f"Copied {built_executable} -> {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
