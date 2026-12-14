# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Reiter Einstellungen."""
import logging, os
import tkinter as tk
from tkinter import colorchooser, messagebox, ttk

from kern.regeln import STANDARD_PRAEFIX, STANDARD_REGELN
from kern.waechter import finde_plaetze
from oberflaeche import aussehen
from oberflaeche.helfer import Rollrahmen, mitwachsen
from spiel.dlc import DLC_NAMEN, KARTEN_DLCS
from system.autostart import autostart_aktiv, autostart_setzen
from system.pfade import daten_ordner, ordner_oeffnen
from system.spielsuche import finde_profile
from system.version import ANZEIGE_VERSION
from texte import texte as tx
from texte.texte import tr

log = logging.getLogger("completionist")


class EinstellungenTeil:
    """Reiter Einstellungen."""

    def einst_bauen(self):
        """Baut den Reiter neu auf: Sprache oben, darunter die ausklappbaren Abschnitte."""
        for w in self.t_einst.winfo_children():
            w.destroy()
        kopf = ttk.Frame(self.t_einst)
        kopf.pack(fill="x")
        self.gespeichert_l = ttk.Label(kopf, text="", style="Klein.TLabel")   # kurz "✓ Gespeichert" nach Änderungen
        self.gespeichert_l.pack(side="right", padx=8)
        rr = Rollrahmen(self.t_einst, hintergrund=self.p.bg)
        rr.pack(fill="both", expand=True)
        self.einst_rr = rr
        f = rr.innen
        pad = {"anchor": "w", "padx": 4}
        self.e.setdefault("einst_offen", ["e_bedingungen"])
        self._einst_sprache(f)
        for key, bauen in (("e_bedingungen", self._einst_bedingungen), ("e_spiel", self._einst_spiel),
                           ("e_darstellung", self._einst_darstellung), ("e_programm", self._einst_programm),
                           ("e_daten", self._einst_daten)):
            bauen(self._einst_gruppe(f, key), pad)

    def _einst_gruppe(self, f, key):
        """Ein- und ausklappbarer Abschnitt: klickbare Überschrift (▸ zu / ▾ offen), Inhalt darunter."""
        kopf = tk.Frame(f, background=self.p.karte, cursor="hand2")
        kopf.pack(fill="x", pady=(6, 0), padx=2)
        pfeil = tk.Label(kopf, background=self.p.karte, foreground=self.p.akzent, font=("Segoe UI", 11, "bold"),
                         width=2, anchor="w", cursor="hand2")
        pfeil.pack(side="left", padx=(8, 0), pady=6)
        titel = tk.Label(kopf, text=tr(key), background=self.p.karte, foreground=self.p.akzent,
                         font=("Segoe UI", 11, "bold"), anchor="w", cursor="hand2")
        titel.pack(side="left", fill="x", expand=True, pady=6)
        inhalt = ttk.Frame(f, padding=(30, 8, 8, 10))

        def zeigen():
            if key in self.e.setdefault("einst_offen", []):
                pfeil.configure(text="▾")
                inhalt.pack(fill="x", padx=2, after=kopf)
            else:
                pfeil.configure(text="▸")
                inhalt.pack_forget()

        def umschalten(_=None):
            if key in self.e.setdefault("einst_offen", []):
                self.e.setdefault("einst_offen", []).remove(key)
            else:
                self.e.setdefault("einst_offen", []).append(key)
            self.speichern(still=True)
            zeigen()
        for w in (kopf, pfeil, titel):
            w.bind("<Button-1>", umschalten)
        titel.configure(takefocus=1, highlightthickness=1, highlightbackground=self.p.karte,
                        highlightcolor=self.p.akzent)
        for taste in ("<Return>", "<space>"):                  # auch per Tastatur (Tab, dann Enter)
            titel.bind(taste, umschalten)
        inhalt.after_idle(zeigen)
        return inhalt

    def _einst_sprache(self, f):
        """Sprache ganz oben und schlank: wer die Sprache nicht versteht, findet sie hier sofort."""
        z = ttk.Frame(f)
        z.pack(fill="x", padx=6, pady=(6, 2))
        ttk.Label(z, text="Sprache · Language").pack(side="left", padx=(0, 8))
        spr = ttk.Combobox(z, values=["Deutsch", "English"], state="readonly", width=12)
        spr.current(0 if self.e["sprache"] == "de" else 1)
        spr.pack(side="left")

        def sprache(_):
            self.e["sprache"] = "de" if spr.current() == 0 else "en"
            tx.setze_sprache(self.e["sprache"])
            self.speichern()
            if self.tray:
                try:
                    self.tray.update_menu()
                except Exception:
                    log.info("Tray-Menue nicht aktualisiert", exc_info=True)
            self.neu_zeichnen()
        spr.bind("<<ComboboxSelected>>", sprache)

    def _einst_bedingungen(self, g, pad):
        """1. Was zählt, damit ein Land als komplett gilt."""
        risiko = ttk.Label(g, text="", foreground=self.p.fehler)
        self.b_vars = {}
        for k in ("staedte", "trophaeen", "videos", "fragezeichen", "garage", "versteckt"):
            v = tk.BooleanVar(value=self.e["bedingungen"].get(k, STANDARD_REGELN["bedingungen"][k]))
            self.b_vars[k] = v

            def an(k=k, v=v):
                if not v.get() and not any(x.get() for x in self.b_vars.values()):
                    if not messagebox.askyesno(tr("b_alle_aus_titel"), tr("b_alle_aus"), icon="warning",
                                               parent=self.root):
                        v.set(True)
                        return
                self.e["bedingungen"][k] = v.get()
                self._risiko_zeigen(risiko)
                self.regeln_geaendert()
            ttk.Checkbutton(g, text=tr("b_" + k), variable=v, command=an).pack(**pad)
            if k in ("garage", "versteckt"):
                mitwachsen(ttk.Label(g, text=tr("b_%s_i" % k), style="Klein.TLabel"), padx=(28, 4))
        mitwachsen(ttk.Label(g, text=tr("b_sofort"), style="Klein.TLabel"), padx=4, pady=(8, 0))
        mitwachsen(risiko, padx=4, pady=(6, 0))
        self._risiko_zeigen(risiko)

    def praefix_bestaetigen(self, alt, neu):
        """Vor dem Ändern des Namensanfangs erklären, was passiert, und die Treffer zeigen. True = übernehmen."""
        profile = {o: n for o, n, _i in finde_profile()}
        treffer = finde_plaetze(list(profile), neu)
        heikel = [n for _k, _p, o, n in treffer
                  if os.path.basename(o).lower().startswith(("auto", "quick", "multiplayer"))]
        warnung = len(neu) < 3 or bool(heikel) or len(treffer) > 10
        zeilen = ["%s · %s" % (profile.get(p, os.path.basename(p)), n or os.path.basename(o))
                  for _k, p, o, n in treffer[:15]]
        if len(treffer) > 15:
            zeilen.append("…")
        text = tr("praefix_frage", alt, neu, len(treffer)) + "\n\n" + ("\n".join(zeilen) or tr("praefix_keine"))
        if warnung:
            text += "\n\n" + tr("praefix_warnung")
        frage = messagebox.askyesno if not warnung else messagebox.askokcancel
        if warnung:
            return bool(frage(tr("e_praefix"), text, icon="warning", default="cancel", parent=self.root))
        return bool(frage(tr("e_praefix"), text, icon="question", parent=self.root))

    def _einst_spiel(self, g, pad):
        """2. Spiel und Spielstände: Namensanfang, Spielordner, Kartenübersicht und DLCs."""
        ttk.Label(g, text=tr("e_praefix")).pack(**pad)
        pv = tk.StringVar(value=self.e.get("praefix", STANDARD_PRAEFIX))
        zeile = ttk.Frame(g)
        zeile.pack(**pad)
        pe = ttk.Entry(zeile, textvariable=pv, width=30)
        pe.pack(side="left")
        ttk.Label(g, text=tr("e_praefix_i"), style="Klein.TLabel").pack(**pad)

        def praefix(*_):
            w = pv.get().strip()
            alt = self.e.get("praefix", STANDARD_PRAEFIX)
            if not w:
                pv.set(alt)
                return
            if w == alt or getattr(pe, "_fragt", False):
                return
            pe._fragt = True
            try:
                if self.praefix_bestaetigen(alt, w):
                    self.e["praefix"] = w
                    log.info("Namensanfang geaendert: %r -> %r", alt, w)
                    self.speichern()
                else:
                    pv.set(alt)
            finally:
                pe._fragt = False
        # bewusst nur per Knopf oder Enter (nicht beim Verlassen des Feldes: sonst kaeme die Rueckfrage schon,
        # wenn man nur den Reiter wechselt)
        ttk.Button(zeile, text=tr("uebernehmen"), command=praefix).pack(side="left", padx=6)
        pe.bind("<Return>", praefix)
        ttk.Separator(g).pack(fill="x", pady=8)
        mitwachsen(ttk.Label(g, text=tr("e_spielordner", self.e.get("spielordner") or "?")), padx=4)
        if self.index:
            vorhanden = set(self.index.get("index_dlcs", []))
            alle = sorted(KARTEN_DLCS, key=lambda d: DLC_NAMEN.get(d, d).lower())
            mitwachsen(ttk.Label(g, text=tr("e_index", self.index.get("erstellt", "?"), len(self.index["laender"]),
                                            len([d for d in alle if d in vorhanden]), len(alle)),
                                 style="Klein.TLabel"), padx=4)
            dl = tk.Frame(g, background=self.p.bg)
            dl.pack(anchor="w", padx=4, pady=(4, 0))
            spalten = 3
            je = (len(alle) + spalten - 1) // spalten
            for i, d in enumerate(alle):
                da = d in vorhanden
                tk.Label(dl, text=("✓ " if da else "– ") + DLC_NAMEN.get(d, d), background=self.p.bg,
                         foreground=self.p.text if da else self.p.text2, font=("Segoe UI", 9),
                         anchor="w", width=26).grid(row=i % je, column=i // je, sticky="w", padx=(0, 8))
            if len(vorhanden & set(alle)) < len(alle):
                mitwachsen(ttk.Label(g, text=tr("e_dlc_fehlt_i"), style="Klein.TLabel"), padx=4, pady=(4, 0))
        z = ttk.Frame(g)
        z.pack(anchor="w", pady=(8, 4))
        ttk.Button(z, text=tr("e_neu_einlesen"), command=self.neu_einlesen).pack(side="left")
        ttk.Button(z, text=tr("e_assistent"), command=self.assistent_erneut).pack(side="left", padx=6)
        self.neu_status = ttk.Label(g, text="")
        self.neu_status.pack(**pad)
        self.neu_balken = ttk.Progressbar(g, maximum=1000)

    def _einst_darstellung(self, g, pad):
        """3. Hell/Dunkel, Akzentfarbe, Balken, Flaggen, Kategorie-Farben."""
        z = ttk.Frame(g)
        z.pack(anchor="w")
        ttk.Label(z, text=tr("e_modus")).grid(row=0, column=0, sticky="w", padx=4, pady=2)
        mb = ttk.Combobox(z, values=[tr("modus_" + m) for m in aussehen.MODI], state="readonly", width=18)
        mb.current(aussehen.MODI.index(self.e.get("modus", "hell")) if self.e.get("modus") in aussehen.MODI else 0)
        mb.grid(row=0, column=1, sticky="w", padx=4, pady=2)
        ttk.Label(z, text=tr("e_akzent")).grid(row=1, column=0, sticky="w", padx=4, pady=2)
        ab = ttk.Combobox(z, values=[tr("akzent_" + a) for a in aussehen.AKZENTE], state="readonly", width=18,
                          height=len(aussehen.AKZENTE))                 # alle Farben ohne Scrollen
        ab.current(aussehen.AKZENTE.index(self.e.get("akzent", "blau"))
                   if self.e.get("akzent") in aussehen.AKZENTE else aussehen.AKZENTE.index("blau"))
        ab.grid(row=1, column=1, sticky="w", padx=4, pady=2)
        balken = ("kategorie", "fortschritt")
        ttk.Label(z, text=tr("e_balken")).grid(row=2, column=0, sticky="w", padx=4, pady=2)
        bb = ttk.Combobox(z, values=[tr("balken_" + b) for b in balken], state="readonly", width=34)
        bb.current(balken.index(self.e.get("balken")) if self.e.get("balken") in balken else 0)
        bb.grid(row=2, column=1, sticky="w", padx=4, pady=2)
        fv = tk.BooleanVar(value=self.e.get("flaggen", False))

        def flaggen_an():
            self.e["flaggen"] = fv.get()
            self.speichern()
            self.tabelle_zeigen()
        ttk.Checkbutton(z, text=tr("e_flaggen"), variable=fv, command=flaggen_an).grid(
            row=3, column=0, columnspan=2, sticky="w", padx=4, pady=(6, 2))

        def darstellung(_):
            self.e["modus"] = aussehen.MODI[mb.current()]
            self.e["akzent"] = aussehen.AKZENTE[ab.current()]
            self.e["balken"] = balken[bb.current()]
            self.speichern()
            self.farben_setzen()
            self.neu_zeichnen()
        for w in (mb, ab, bb):
            w.bind("<<ComboboxSelected>>", darstellung)

        ttk.Label(g, text=tr("e_farben")).pack(anchor="w", padx=4, pady=(10, 2))
        raster = ttk.Frame(g)
        raster.pack(anchor="w")
        for i, (k, key) in enumerate(tx.FARB_TEXT.items()):
            fl = tk.Label(raster, text="● " + tr(key), foreground=self.farben[k], background=self.p.bg,
                          font=("Segoe UI", 10, "bold"), width=22, anchor="w")
            fl.grid(row=i // 3, column=(i % 3) * 2, sticky="w", padx=4, pady=2)

            def waehlen(k=k, fl=fl):
                c = colorchooser.askcolor(self.farben[k], parent=self.root)[1]
                if c:
                    self.farben[k] = c
                    fl.configure(foreground=c)
                    self.karte_text.tag_configure(k, foreground=c)
                    self.speichern()
                    self.farben_ueberall()
            ttk.Button(raster, text="…", width=3, command=waehlen).grid(row=i // 3, column=(i % 3) * 2 + 1)

        def standard():
            self.farben = dict(tx.FARBEN_STANDARD)
            self.speichern()
            self.neu_zeichnen()
        ttk.Button(g, text=tr("e_farben_zurueck"), command=standard).pack(anchor="w", pady=(6, 0))

    def _einst_programm(self, g, pad):
        """4. Autostart, Updates, Ton, Unterstützen-Knopf, Version."""
        for k in ("autostart", "updates", "ton", "unterstuetzen"):
            v = tk.BooleanVar(value=autostart_aktiv() if (k == "autostart" and os.name == "nt")
                              else bool(self.e.get(k)))

            def an(k=k, v=v):
                self.e[k] = v.get()
                if k == "autostart" and os.name == "nt":
                    if not autostart_setzen(v.get()) and v.get():
                        v.set(False)
                        self.e[k] = False
                        messagebox.showerror(tr("fehler"), tr("autostart_fehler"), parent=self.root)
                self.speichern()
                if k == "unterstuetzen":
                    self.kofi_knopf_zeigen()
            ttk.Checkbutton(g, text=tr("e_" + k), variable=v, command=an).pack(**pad)
        z = ttk.Frame(g)
        z.pack(anchor="w", pady=(8, 0))
        ttk.Label(z, text=tr("e_version", ANZEIGE_VERSION), style="Klein.TLabel").pack(side="left", padx=4)
        ttk.Button(z, text=tr("neu_titel"), command=lambda: self.neuigkeiten_zeigen(None)).pack(side="left",
                                                                                              padx=8)

    def _einst_daten(self, g, pad):
        """5. Datenordner öffnen, alles löschen."""
        z = ttk.Frame(g)
        z.pack(anchor="w")
        ttk.Button(z, text=tr("e_daten_ordner"), command=lambda: ordner_oeffnen(daten_ordner())).pack(
            side="left")
        ttk.Button(z, text=tr("e_loeschen"), command=self.alles_loeschen).pack(side="left", padx=6)

    def _risiko_zeigen(self, l):
        bed = self.e["bedingungen"]
        if not any(bed.get(k, False) for k in STANDARD_REGELN["bedingungen"]):
            l.configure(text="⚠ " + tr("b_alle_aus"), font=("Segoe UI", 10, "bold"))
        elif not all(bed.get(k, True) for k in ("staedte", "trophaeen", "videos", "fragezeichen", "garage")):
            l.configure(text=tr("riskant"), font=("Segoe UI", 9))
        else:
            l.configure(text="")
