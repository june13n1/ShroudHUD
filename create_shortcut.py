# -*- coding: utf-8 -*-
"""
ShroudHUD — Windows Masaüstü Kısayolu Oluşturucu
Kullanım: python create_shortcut.py
"""

import os
import subprocess
import sys
from pathlib import Path


def create_desktop_shortcut() -> Path:
    if os.name != "nt":
        raise RuntimeError("Masaüstü kısayol oluşturucu yalnızca Windows üzerinde çalışır.")

    proj_dir = Path(__file__).resolve().parent
    script_path = proj_dir / "ShroudHUD.pyw"
    icon_path = proj_dir / "assets" / "shadow_icon.ico"

    python_exe = Path(sys.executable)
    pythonw = python_exe.with_name("pythonw.exe")
    target = pythonw if pythonw.exists() else python_exe

    ps_script = (
        "$desktop = [Environment]::GetFolderPath('Desktop'); "
        "$lnk = Join-Path $desktop 'ShroudHUD.lnk'; "
        "$wsh = New-Object -ComObject WScript.Shell; "
        "$sc = $wsh.CreateShortcut($lnk); "
        f"$sc.TargetPath = '{target}'; "
        f"$sc.Arguments = '\"{script_path}\"'; "
        f"$sc.WorkingDirectory = '{proj_dir}'; "
        f"$sc.IconLocation = '{icon_path}'; "
        "$sc.Description = 'ShroudHUD — Path of Exile 2 (1.0) Shadow Speedrun HUD & Companion'; "
        "$sc.Save(); "
        "Write-Output $lnk"
    )
    out = subprocess.check_output(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps_script],
        text=True,
    ).strip()
    return Path(out)


if __name__ == "__main__":
    lnk_path = create_desktop_shortcut()
    print(f"ShroudHUD masaüstü kısayolu oluşturuldu: {lnk_path}")
