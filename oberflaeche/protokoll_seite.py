# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Reiter Protokoll."""
import tkinter as tk
from tkinter import ttk

from system.pfade import ordner_oeffnen, unterordner
from system.protokoll import protokoll_lesen, protokoll_tage
from texte.texte import tr


class ProtokollTeil:
    """Reiter Protokoll."""

    def protokoll_bauen(self):
        f = self.t_prot
        oben = ttk.Frame(f)
        oben.pack(fill="x")
        ttk.Label(oben, text=tr("p_tag")).pack(side="left")
        self.p_box = ttk.Combobox(oben, state="readonly", width=14)
        self.p_box.pack(side="left", padx=6)
        self.p_box.bind("<<ComboboxSelected>>", lambda e: self.protokoll_zeigen(self.p_box.get()))
        ttk.Button(oben, text=tr("aktualisieren"), command=lambda: self.protokoll_zeigen(self.p_box.get())).pack(
            side="left")
        ttk.Button(oben, text=tr("p_ordner"),
                   command=lambda: ordner_oeffnen(unterordner("protokolle"))).pack(side="right")
        r = ttk.Frame(f)
        r.pack(fill="both", expand=True, pady=6)
        self.p_text = tk.Text(r, wrap="none", font=("Consolas", 9))
        sb = ttk.Scrollbar(r, orient="vertical", command=self.p_text.yview)
        self.p_text.configure(yscrollcommand=sb.set)
        self.p_text.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

    def protokoll_zeigen(self, tag=None):
        tage = protokoll_tage()
        self.p_box.configure(values=tage)
        if not tag or tag not in tage:
            tag = tage[0] if tage else ""
        self.p_box.set(tag)
        self.p_text.configure(state="normal")
        self.p_text.delete("1.0", "end")
        self.p_text.insert("end", protokoll_lesen(tag) if tag else "")
        self.p_text.see("end")
        self.p_text.configure(state="disabled")
