# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Mit Windows starten (Verknüpfung im Autostart-Ordner)."""
import logging, os, subprocess

from system.pfade import KEIN_FENSTER, programm_datei, windows_programm
from system.version import APP


log = logging.getLogger("completionist")


def autostart_pfad():
    basis = os.environ.get("APPDATA") or os.path.expanduser("~")
    return os.path.join(basis, "Microsoft", "Windows", "Start Menu", "Programs", "Startup", APP + ".lnk")


def autostart_setzen(an):
    p = autostart_pfad()
    if not an:
        try:
            os.remove(p)
        except FileNotFoundError:
            pass
        except OSError:
            log.exception("Autostart entfernen")
            return False
        return True
    if os.name != "nt":
        return False
    ziel = programm_datei()
    ps = ("$s=(New-Object -ComObject WScript.Shell).CreateShortcut('%s');$s.TargetPath='%s';"
          "$s.Arguments='--autostart';$s.WorkingDirectory='%s';$s.Save()"
          % (p.replace("'", "''"), ziel.replace("'", "''"), os.path.dirname(ziel).replace("'", "''")))
    try:
        r = subprocess.run([windows_programm("System32", "WindowsPowerShell", "v1.0", "powershell.exe"), "-NoProfile", "-NonInteractive", "-Command", ps],
                           capture_output=True, timeout=30, creationflags=KEIN_FENSTER)
        return r.returncode == 0 and os.path.isfile(p)
    except Exception:
        log.exception("Autostart setzen")
        return False


def autostart_aktiv():
    return os.path.isfile(autostart_pfad())
