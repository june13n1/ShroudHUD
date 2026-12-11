# -*- coding: utf-8 -*-
"""
ShroudHUD — Tek Dosya Windows .exe Paketleyici (PyInstaller)
Gereksinim: pip install pyinstaller
Kullanım:   python build_exe.py
Çıktı:      dist/ShroudHUD.exe
"""

import subprocess
import sys
from pathlib import Path


def main():
    root = Path(__file__).resolve().parent
    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--onefile",
        "--windowed",
        "--name",
        "ShroudHUD",
        "--icon",
        str(root / "assets" / "shadow_icon.ico"),
        "--add-data",
        f"{root / 'assets'};assets",
        str(root / "ShroudHUD.pyw"),
    ]
    print("Running:", " ".join(cmd))
    subprocess.check_call(cmd, cwd=str(root))
    print(f"\nBuild complete: {root / 'dist' / 'ShroudHUD.exe'}")


if __name__ == "__main__":
    main()
