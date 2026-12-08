# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Kleine Fenster: Was ist neu, Hilfe, Problem melden, Update."""
import logging, os, sys, threading
import tkinter as tk
from tkinter import messagebox, ttk

from oberflaeche.helfer import fehler_text
from system.bericht import issues_url, problembericht
from system.pfade import oeffne_url, ordner_oeffnen, unterordner
from system.updates import update_installieren, update_laden
from system.version import VERSION, version_tupel
from texte import neuigkeiten as neu
from texte.texte import tr

log = logging.getLogger("completionist")


class DialogeTeil:
    """Kleine Fenster: Was ist neu, Hilfe, Problem melden, Update."""

    def _neuigkeiten_vormerken(self):
        """Nach einem Update einmal zeigen, was seit der zuletzt benutzten Version neu ist."""
        self.neu_ausstehend = False
        alt = self.e.get("zuletzt_version")
        if self.e.get("eingerichtet") and (alt is None or version_tupel(alt) < version_tupel(VERSION)):
            # alt None: noch nie gemerkt -> nur die aktuelle Version zeigen
            seit = alt if alt else self._vorige_version()
            if neu.neuigkeiten(seit, VERSION):
                self.neu_ausstehend = seit or True
        if alt != VERSION:
            self.e["zuletzt_version"] = VERSION
            self.speichern()
        if self.neu_ausstehend and "--autostart" not in self.argv:
            self.root.after(900, self._neuigkeiten_falls_ausstehend)

    @staticmethod
    def _vorige_version():
        versionen = [v for v, _ in neu.NEUIGKEITEN if version_tupel(v) < version_tupel(VERSION)]
        return versionen[0] if versionen else None

    def _neuigkeiten_falls_ausstehend(self):
        if getattr(self, "neu_ausstehend", False) and self.root.state() != "withdrawn":
            seit = self.neu_ausstehend
            self.neu_ausstehend = False
            self.neuigkeiten_zeigen(None if seit is True else seit, nach_update=True)

    def neuigkeiten_zeigen(self, seit=None, nach_update=False):
        eintraege = neu.neuigkeiten(seit, VERSION)
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        d = self.dialog(tr("neu_titel"), min(600, int(sw * .42)), min(460, int(sh * .5)))
        ttk.Label(d, text=tr("neu_seit") if nach_update else tr("neu_alle"), style="Fett.TLabel").pack(
            anchor="w", padx=14, pady=(12, 6))
        rahmen = ttk.Frame(d)
        rahmen.pack(fill="both", expand=True, padx=14)
        t = tk.Text(rahmen, wrap="word", relief="flat", background=self.p.karte, foreground=self.p.text,
                    font=("Segoe UI", 10), padx=10, pady=8, highlightthickness=0, borderwidth=0)
        sb = ttk.Scrollbar(rahmen, command=t.yview)
        t.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        t.pack(side="left", fill="both", expand=True)
        t.tag_configure("version", foreground=self.p.akzent, font=("Segoe UI", 11, "bold"), spacing1=8)
        t.tag_configure("punkt", lmargin1=6, lmargin2=20, spacing1=2)
        for v, punkte in eintraege:
            t.insert("end", "Version %s\n" % v, "version")
            for x in punkte:
                t.insert("end", "•  %s\n" % x, "punkt")
        t.configure(state="disabled")
        ttk.Button(d, text=tr("ok"), command=d.destroy).pack(anchor="e", padx=14, pady=10)
        d.lift()
        d.focus_force()

    def hilfe(self):
        d = self.dialog(tr("a2_titel"))
        d.geometry("760x620")
        f = ttk.Frame(d, padding=12)
        f.pack(fill="both", expand=True)
        ttk.Label(f, text=tr("a2_titel"), style="Fett.TLabel").pack(anchor="w", pady=(0, 8))
        self._wozu_inhalt(f)
        ttk.Button(f, text=tr("schliessen"), command=d.destroy).pack(anchor="e", pady=(8, 0))

    def problem_melden(self):
        d = self.dialog(tr("m_titel"))
        f = ttk.Frame(d, padding=12)
        f.pack(fill="both", expand=True)
        ttk.Label(f, text=tr("m_text"), wraplength=520, justify="left").pack(anchor="w")

        def los():
            try:
                p = problembericht(unterordner("berichte"))
                log.info("Problembericht erstellt: %s", os.path.basename(p))
                ordner_oeffnen(os.path.dirname(p))
                oeffne_url(issues_url())
                d.destroy()
            except Exception as fehler:
                log.exception("Problembericht")
                messagebox.showerror(tr("fehler"), str(fehler), parent=d)
        z = ttk.Frame(f)
        z.pack(fill="x", pady=(10, 0))
        ttk.Button(z, text=tr("abbrechen"), command=d.destroy).pack(side="right")
        ttk.Button(z, text=tr("m_erstellen"), command=los).pack(side="right", padx=6)

    def update_dialog(self):
        info = self.update_info
        d = self.dialog(tr("upd_jetzt"))
        f = ttk.Frame(d, padding=12)
        f.pack(fill="both", expand=True)
        ttk.Label(f, text=tr("upd_da", info["version"]), style="Fett.TLabel").pack(anchor="w", pady=(0, 6))
        ttk.Label(f, text=tr("upd_info"), wraplength=560, justify="left").pack(anchor="w", pady=(0, 8))
        self._windows_hinweis(f, info.get("sha256"))
        status = ttk.Label(f, text="")
        status.pack(anchor="w", pady=6)
        z = ttk.Frame(f)
        z.pack(fill="x", pady=(6, 0))

        def los():
            if not getattr(sys, "frozen", False):
                status.configure(text=tr("upd_nur_exe"), foreground=self.p.fehler)
                return
            status.configure(text=tr("upd_laedt"), foreground=self.p.text)
            k.configure(state="disabled")

            def arbeit():
                try:
                    setup = update_laden(info)

                    def neu():
                        if getattr(self, "instanz", None):
                            self.instanz.schliessen()
                        update_installieren(setup)
                        self.beenden()
                    self.q.put({"typ": "ui", "f": neu})
                except Exception as fehler:
                    log.exception("Update")
                    m = fehler_text(fehler)
                    self.q.put({"typ": "ui", "f": lambda: (status.configure(text=tr("upd_fehler", m),
                                                                            foreground=self.p.fehler),
                                                           k.configure(state="normal"))})
            threading.Thread(target=arbeit, daemon=True).start()
        ttk.Button(z, text=tr("abbrechen"), command=d.destroy).pack(side="right")
        k = ttk.Button(z, text=tr("upd_jetzt"), command=los)
        k.pack(side="right", padx=6)
