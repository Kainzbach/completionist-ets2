# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Verlauf und Rückgängig (Sicherungen zurückholen)."""
import logging, datetime, json, os, threading, time
import tkinter as tk
from tkinter import messagebox, ttk

from oberflaeche.helfer import Rollrahmen, zeit_text
from texte import texte as tx
from texte.texte import tr

log = logging.getLogger("completionist")


class VerlaufTeil:
    """Verlauf und Rückgängig (Sicherungen zurückholen)."""

    def verlauf_eintragen(self, ev):
        self.verlauf.insert(0, {"zeit": time.strftime("%Y-%m-%d %H:%M:%S"), "platz": ev["platz"],
                                "name": ev.get("name"), "profil": ev.get("profil"),
                                "staedte": ev["staedte"], "laender": ev["laender"], "sicherung": ev.get("sicherung"),
                                "erstes_mal": ev.get("erstes_mal")})
        del self.verlauf[100:]
        try:
            with open(self.verlauf_pfad + ".neu", "w", encoding="utf-8") as fh:
                json.dump(self.verlauf, fh, ensure_ascii=False)
            os.replace(self.verlauf_pfad + ".neu", self.verlauf_pfad)
        except OSError:
            log.exception("Verlauf speichern")

    def verlauf_umschalten(self):
        self.verlauf_offen = not self.verlauf_offen
        self.verlauf_k.configure(text=("▾ " if self.verlauf_offen else "▸ ") + tr("verlauf"))
        if self.verlauf_offen:
            self.verlauf_rahmen.pack(fill="x")
            self.verlauf_zeigen()
        else:
            self.verlauf_rahmen.pack_forget()

    def verlauf_text(self, v):
        teile = []
        if v.get("staedte"):
            teile.append("%s: %s" % (tr("k_stadt" if len(v["staedte"]) == 1 else "k_staedte"),
                                     ", ".join(self.stadt(s) for s in v["staedte"])))
        if v.get("laender"):
            teile.append("%s: %s" % (tr("k_land"), ", ".join(tx.land_name(l) for l in v["laender"])))
        return "%s · %s — %s" % (zeit_text(v["zeit"]), v.get("name") or "", "; ".join(teile) or tr("k_nichts"))

    def verlauf_zeigen(self):
        for w in self.verlauf_rahmen.winfo_children():
            w.destroy()
        eintraege = [v for v in self.verlauf if v["platz"] == self.platz] or []
        if not eintraege:
            ttk.Label(self.verlauf_rahmen, text=tr("verlauf_leer"), style="Klein.TLabel").pack(anchor="w")
            return
        rr = Rollrahmen(self.verlauf_rahmen, height=160)
        rr.pack(fill="x")
        rr.c.configure(height=160)
        for v in eintraege[:50]:
            z = ttk.Frame(rr.innen)
            z.pack(fill="x", pady=1)
            ttk.Label(z, text=self.verlauf_text(v), wraplength=760, justify="left").pack(side="left", fill="x",
                                                                                     expand=True)
            if v.get("sicherung") and os.path.isfile(v["sicherung"]):
                ttk.Button(z, text=tr("rueckgaengig"),
                           command=lambda v=v: self.rueckgaengig(v["platz"], v["sicherung"])).pack(side="right")

    def sicherung_spalten(self, meta, neueste=False):
        """(Zeitpunkt, Stand in der Sicherung, was danach passierte) fuer die Rueckgaengig-Liste."""
        try:
            d = datetime.datetime.strptime(meta.get("zeit", "")[:19], "%Y-%m-%d %H:%M:%S")
            zeit = d.strftime("%d.%m.%Y %H:%M") if tx.SPRACHE == "de" else d.strftime("%Y-%m-%d %H:%M")
        except ValueError:
            zeit = meta.get("zeit", "")
        if neueste:
            zeit += " (%s)" % tr("u_neueste")
        if meta.get("n_besucht") is not None:
            fotos = meta.get("n_fotos")
            nk = meta.get("n_komplett", 0)
            stand = tr("u_stand", meta["n_besucht"], "?" if fotos is None else fotos,
                       tr("u_land1") if nk == 1 else tr("u_laender", nk))
        else:
            stand = "–"
        if meta.get("art") == "vor_zurueckholen":
            danach = tr("u_danach_zurueck")
        else:
            namen = [self.stadt(s) for s in meta.get("staedte", [])] + \
                    [tx.land_name(l) for l in meta.get("laender", [])]
            danach = tr("u_danach_auf", ", ".join(namen[:6]) + (" …" if len(namen) > 6 else "")) if namen else "–"
        return zeit, stand, danach

    def rueckgaengig(self, platz, vorwahl=None):
        if not self.waechter or not platz:
            return
        liste = self.waechter.sich.liste(platz)
        if not liste:
            messagebox.showinfo(tr("u_titel"), tr("verlauf_leer"), parent=self.root)
            return
        name = next((n for k, _, n in self.plaetze if k == platz), self.e.get("praefix"))
        d = self.dialog(tr("u_titel"))
        d.grab_set()
        ttk.Label(d, text=tr("u_frage"), style="Fett.TLabel").pack(anchor="w", padx=12, pady=(12, 4))
        ttk.Label(d, text=tr("u_text", name), wraplength=900, justify="left").pack(anchor="w", padx=12)
        spalten = ("zeit", "stand", "danach")
        lb = ttk.Treeview(d, columns=spalten, show="headings", height=min(10, len(liste)), selectmode="browse")
        try:
            skala = float(self.root.tk.call("tk", "scaling")) / 1.3333       # Bildschirm-Skalierung (DPI)
        except (tk.TclError, ValueError):
            skala = 1.0
        for sp, breite in zip(spalten, (210, 330, 440)):
            lb.heading(sp, text=tr("u_sp_" + sp), anchor="w")
            lb.column(sp, width=int(breite * max(1.0, skala)), anchor="w", stretch=(sp == "danach"))
        lb.pack(fill="both", expand=True, padx=12, pady=8)
        gewaehlt = None
        for i, (_, pfad, meta) in enumerate(liste):
            lb.insert("", "end", iid=str(i), values=self.sicherung_spalten(meta, neueste=(i == 0)))
            if vorwahl and os.path.normcase(pfad) == os.path.normcase(vorwahl):
                gewaehlt = str(i)
        lb.selection_set(gewaehlt or "0")
        lb.see(gewaehlt or "0")
        z = ttk.Frame(d)
        z.pack(fill="x", padx=12, pady=(0, 12))

        def ok():
            s = lb.selection()
            if not s:
                return
            pfad = liste[int(s[0])][1]
            d.destroy()

            def fertig(fehler=None):
                if fehler is not None:
                    messagebox.showerror(tr("fehler"), str(fehler), parent=self.root)
                    return
                self.fehlt_cache.pop(platz, None)
                self.uebersicht_aktualisieren()
                messagebox.showinfo(tr("u_titel"), tr("u_ok", name), parent=self.root)
                if not self.pausiert and messagebox.askyesno(tr("u_titel"), tr("u_pause"), parent=self.root):
                    self.pause_umschalten()

            def arbeit():                    # im Hintergrund, damit das Fenster nicht einfriert
                try:
                    with self.sperre:
                        self.waechter.zurueckholen(platz, pfad)
                    self.q.put({"typ": "ui", "f": fertig})
                except Exception as fehler:
                    log.exception("Zurueckholen")
                    self.q.put({"typ": "ui", "f": lambda f=fehler: fertig(f)})
            threading.Thread(target=arbeit, daemon=True).start()
        ttk.Button(z, text=tr("abbrechen"), command=d.destroy).pack(side="right")
        ttk.Button(z, text=tr("rueckgaengig"), command=ok).pack(side="right", padx=6)
