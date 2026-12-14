# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Reiter Übersicht: Letzte Prüfung und Länder-Tabelle."""
import time
import tkinter as tk
from tkinter import ttk

from kern.kartenindex import name_trophaee, name_video
from kern.regeln import GARAGE_GROSS, STANDARD_REGELN
from oberflaeche import aussehen, flaggen
from oberflaeche.helfer import Rollrahmen, mitwachsen
from texte import texte as tx
from texte.texte import tr


class UebersichtTeil:
    """Reiter Übersicht: Letzte Prüfung und Länder-Tabelle."""

    def uebersicht_bauen(self):
        f = self.t_ueb
        self.kein_platz = mitwachsen(ttk.Label(f, text="", foreground=self.p.fehler), anchor="w")
        karte = ttk.LabelFrame(f, text=tr("letzte"), padding=8)
        karte.pack(fill="x", pady=(4, 8))
        kz = ttk.Frame(karte)
        kz.pack(fill="x")
        self.karte_text = tk.Text(kz, height=3, wrap="word", relief="flat", borderwidth=0,
                                  background=self.p.karte, foreground=self.p.text,
                                  font=("Segoe UI", 10), cursor="arrow", padx=8, pady=6,
                                  highlightthickness=1, highlightbackground=self.p.linie,
                                  highlightcolor=self.p.linie)
        self.karte_sb = ttk.Scrollbar(kz, orient="vertical", command=self.karte_text.yview)
        self.karte_text.configure(yscrollcommand=self.karte_sb.set)
        self.karte_text.pack(side="left", fill="x", expand=True)
        for k, farbe in self.farben.items():
            self.karte_text.tag_configure(k, foreground=farbe, font=("Segoe UI", 10, "bold"))
        self.karte_text.tag_configure("normal", foreground=self.p.text)
        self.karte_text.tag_configure("klein", foreground=self.p.text2)
        kk = ttk.Frame(karte)
        kk.pack(fill="x", pady=(6, 0))
        ttk.Button(kk, text=tr("rueckgaengig") + " …", command=lambda: self.rueckgaengig(self.platz)).pack(
            side="right")

        ttk.Label(f, text=tr("tab_laender"), style="Fett.TLabel").pack(anchor="w")
        self.tabelle = Rollrahmen(f, quer=True, hintergrund=self.p.bg)
        self.tabelle.pack(fill="both", expand=True, pady=(2, 6))

        self.verlauf_offen = False
        self.verlauf_k = ttk.Button(f, text="▸ " + tr("verlauf"), command=self.verlauf_umschalten)
        self.verlauf_k.pack(anchor="w")
        self.verlauf_rahmen = ttk.Frame(f)

    def uebersicht_aktualisieren(self):
        if not self.da("karte_text"):
            return
        self.kein_platz.configure(text="" if self.plaetze or self.waechter is None or self.waechter.plaetze is None
                                  else tr("kein_platz", self.e.get("praefix")))
        self.karte_zeigen()
        self.tabelle_zeigen()
        if self.verlauf_offen:
            self.verlauf_zeigen()

    def karte_zeilen(self, ev):
        """[(Kategorie, Text)] fuer die Karte "Letzte Pruefung"."""
        z = []
        if ev["typ"] == "fehler":
            art = ev.get("art")
            if art == "binaer":
                t = tr("w_binaer")
            elif art == "unvollstaendig":
                t = tr("w_unvollstaendig")
            elif art == "veraltet":
                t = tr("w_veraltet")
            elif art == "schreiben":
                t = tr("w_schreiben", ev.get("text", ""))
            else:
                t = tr("w_lesen", ev.get("text", art))
            z.append(("warnung", "⚠ " + t))
            return z
        neu = ev.get("neu", {})
        sp = tx.SPRACHE
        # neu besuchte und aufgedeckte Staedte in einer Zeile (meist sind es dieselben)
        staedte = sorted({self.stadt(s) for d in neu.values() for s in d.get("staedte", [])}
                         | {self.stadt(s) for s in ev["staedte"]})
        if staedte:
            z.append(("stadt", "%s: %s" % (tr("k_stadt" if len(staedte) == 1 else "k_staedte"),
                                           ", ".join(staedte))))
        if ev["laender"]:
            z.append(("land", "%s: %s" % (tr("k_land"), ", ".join(tx.land_name(l) for l in ev["laender"]))))
        vids, tro, frage, verst, garagen = [], [], [], 0, []
        for land, d in neu.items():
            vst = (self.index["laender"].get(land) or {}).get("video_stadt", {})
            for o in d.get("videos", []):
                n = name_video(self.index, o, sp)
                vids.append(n if n != "?" else tr("aussicht_bei", self.stadt(vst.get(o)) or "?"))
            tro += [name_trophaee(self.index, x, sp) for x in d.get("trophaeen", [])]
            for x in d.get("fragezeichen", []):
                art, s = x.split(":", 1)
                frage.append(tr("haendler_in" if art == "H" else "agentur_in", self.stadt(s)))
            verst += d.get("versteckt", 0)
            if d.get("garage"):
                garagen.append(self.stadt(d["garage"]))
        if vids:
            z.append(("video", "%s: %s" % (tr("k_video" if len(vids) == 1 else "k_videos"), ", ".join(vids))))
        if frage:
            z.append(("frage", "%s: %s" % (tr("k_frage" if len(frage) == 1 else "k_fragen"), ", ".join(frage))))
        if tro:
            z.append(("trophaee", "%s: %s" % (tr("k_trophaee" if len(tro) == 1 else "k_trophaeen"), ", ".join(tro))))
        if verst:
            z.append(("versteckt", "%s: %s" % (tr("k_versteckt"), tr("versteckt_n", verst))))
        if garagen:
            z.append(("garage", "%s: %s" % (tr("k_garage"), ", ".join(tr("garage_ausgebaut", s) for s in garagen))))
        if not z:
            z.append(("nichts", tr("k_nichts")))
        for art, inhalt in ev.get("warnungen", []):
            key = {"dlc_fehlt_im_index": "w_dlc", "dlc_unbekannt": "w_dlc_unbekannt", "kartenmod": "w_kartenmod",
                   "kartenmod_vielleicht": "w_kartenmod_vielleicht", "mods": "w_mods"}.get(art)
            if not key:
                continue
            if art in ("kartenmod_vielleicht", "mods", "dlc_unbekannt"):     # nur Hinweis: ruhig, nicht rot
                z.append(("klein", "ⓘ " + tr(key, inhalt)))
            else:
                z.append(("warnung", "⚠ " + tr(key, inhalt)))
        return z

    @staticmethod
    def hat_neues(ev):
        return bool(ev.get("geschrieben") or ev.get("neu") or ev.get("staedte") or ev.get("laender"))

    def karte_zeigen(self):
        t = self.karte_text
        t.configure(state="normal")
        t.delete("1.0", "end")
        ev = self.letzte.get(self.platz)
        if not ev:
            t.insert("end", tr("noch_keine"), "klein")
        else:
            kopf = "%s · %s" % (ev.get("zeit", time.strftime("%H:%M")), ev.get("name") or "")
            if ev.get("profil"):
                kopf += " (%s)" % ev["profil"]
            t.insert("end", kopf + "\n", "klein")
            if ev.get("erstes_mal"):
                t.insert("end", tr("erstes_mal") + "\n", "land")
            for kat, zeile in self.karte_zeilen(ev):
                if ":" in zeile and kat not in ("nichts", "warnung", "klein"):
                    a, b = zeile.split(":", 1)
                    t.insert("end", a + ":", kat)
                    t.insert("end", b + "\n", "normal")
                else:
                    t.insert("end", zeile + "\n", kat)
            if ev.get("geschrieben"):
                t.insert("end", "↻ " + tr("neu_laden") + ("\n" if ev.get("danach") else ""), "klein")
            if ev.get("danach"):
                t.insert("end", tr("danach_nichts", ev["danach"]), "klein")
        t.update_idletasks()
        try:
            zeilen = t.count("1.0", "end", "displaylines")[0]
        except Exception:
            zeilen = int(t.index("end-1c").split(".")[0])
        hoehe = max(3, min(zeilen, 12))
        t.configure(height=hoehe, state="disabled")
        if zeilen > 12:
            self.karte_sb.pack(side="right", fill="y")
        else:
            self.karte_sb.pack_forget()

    SPALTEN = (("staedte", "sp_staedte", "stadt"), ("trophaeen", "sp_trophaeen", "trophaee"),
               ("videos", "sp_videos", "video"), ("fragezeichen", "sp_frage", "frage"),
               ("versteckt", "sp_versteckt", "versteckt"), ("garage", "sp_garage", "garage"))

    def _zellwert(self, d, feld):
        """(Anteil 0..1 oder None, Text) einer Zelle; None = entfaellt/unbekannt (zaehlt nicht mit)."""
        if feld == "garage":
            hs, stufe = d.get("garage") or (None, None)
            if not hs:
                return None, tr("entfaellt")
            if stufe == GARAGE_GROSS:
                return 1.0, "%s ✓" % self.stadt(hs)
            return {0: 0, 1: 0, 2: 0.5}.get(stufe, 0), "%s: %s" % (
                self.stadt(hs), tr("garage_%d" % stufe) if stufe in (0, 1, 2) else tr("unbekannt"))
        ist, soll = d[feld]
        if soll is None or ist is None:
            return None, tr("unbekannt")
        n = len(ist) if not isinstance(ist, int) else ist
        anteil = 1.0 if soll == 0 else n / soll
        return anteil, ("%d/%d ✓" % (n, soll) if anteil >= 1 else "%d/%d · %s %%" % (n, soll, tx.zahl(anteil * 100, 2)))

    def _gesamt(self, d, bed):
        """Durchschnitt der Prozente aller eingeschalteten Bedingungen (jede Spalte zaehlt gleich)."""
        werte = []
        for feld, _, _ in self.SPALTEN:
            if bed.get(feld, STANDARD_REGELN["bedingungen"].get(feld, True)):
                a, _ = self._zellwert(d, feld)
                if a is not None:
                    werte.append(min(1.0, a))
        if d.get("erledigt"):
            return 1.0
        return sum(werte) / len(werte) if werte else 0.0

    def _sortieren(self, spalte):
        s = self.e.setdefault("tabelle_sort", {"spalte": "land", "ab": False})
        if s.get("spalte") == spalte:
            s["ab"] = not s.get("ab")
        else:
            s["spalte"], s["ab"] = spalte, spalte != "land"      # Prozente: groesste zuerst, Land: A-Z
        self.speichern(still=True)
        self.tabelle_zeigen()

    def _flaggen_zelle(self, z, land, text, farbe, bg, schrift):
        """Laender-Zelle: Flagge in echter Groesse (rechts weich auslaufend), dahinter der Name."""
        import tkinter.font as tkfont
        f = tkfont.Font(family=schrift[0], size=schrift[1], weight="bold")
        h = f.metrics("linespace") + 10
        fb = flaggen.flaggen_breite(h - 2)
        w = f.measure(text) + fb + 12
        c = tk.Canvas(z, width=w, height=h, highlightthickness=0, borderwidth=0, background=bg)
        c.pack(fill="both", expand=True, padx=(0, 0), pady=0)
        schl = (land, bg, h)
        bilder = self.__dict__.setdefault("_flaggen_bilder", {})
        if len(bilder) > 200:            # nach Farb- oder Moduswechseln nicht endlos alte Bilder sammeln
            bilder.clear()
        if schl not in bilder:
            bild = tk.PhotoImage(width=fb, height=h)
            if flaggen.FLAGGEN.get(land):
                bild.put(flaggen.verlauf(land, h, bg))
            bilder[schl] = bild
        c.create_image(0, 0, image=bilder[schl], anchor="nw")
        c.create_text(fb + 8, h // 2, text=text, anchor="w", fill=farbe, font=f)
        c._schrift = f            # Schrift-Objekt am Leben halten, sonst faellt die Schrift zurueck

    def tabelle_zeigen(self):
        p = self.p
        innen = self.tabelle.innen
        for w in innen.winfo_children():
            w.destroy()
        st = self.waechter.stand_von(self.platz) if (self.waechter and self.platz) else None
        if not st:
            tk.Label(innen, text=tr("keine_laender"), background=p.bg, foreground=p.text2,
                     font=("Segoe UI", 10)).grid(row=0, column=0, sticky="w")
            return
        tab = tk.Frame(innen, background=p.linie, padx=1, pady=1)        # aeussere und innere Linien
        tab.grid(row=0, column=0, sticky="nsew")
        innen.columnconfigure(0, weight=1)
        tab.columnconfigure(0, weight=1)
        bed = self.e.get("bedingungen", {})
        klein, fett = ("Segoe UI", 9), ("Segoe UI", 10, "bold")
        flaggen_an = self.e.get("flaggen", False)
        sortierung = self.e.get("tabelle_sort") or {"spalte": "land", "ab": False}

        def zelle(r, c, bg, **kw):
            z = tk.Frame(tab, background=bg, padx=0 if (c == 0 and flaggen_an and r) else 7,
                         pady=0 if (c == 0 and flaggen_an and r) else 5)
            z.grid(row=r, column=c, sticky="nsew", padx=(1 if c else 0, 0), pady=(1 if r else 0, 0), **kw)
            return z

        # Kopfzeile: anklickbar zum Sortieren, ▲/▼ an der aktiven Spalte
        kopf = [("land", tr("sp_land"), p.text2, ""), ("gesamt", tr("sp_gesamt"), self.farben["gesamt"], "● ")] + \
               [(feld, tr(key), self.farben[farbe], "● ") for feld, key, farbe in self.SPALTEN]
        for j, (sp, name, farbe, punkt) in enumerate(kopf):
            z = zelle(0, j, p.karte)
            pfeil = (" ▼" if sortierung.get("ab") else " ▲") if sortierung.get("spalte") == sp else ""
            l = tk.Label(z, text=punkt + name + pfeil, background=p.karte, foreground=farbe, font=fett,
                         cursor="hand2", takefocus=1, highlightthickness=1, highlightbackground=p.karte,
                         highlightcolor=p.akzent)
            l.pack(anchor="w")
            for w in (z, l):
                w.bind("<Button-1>", lambda e, sp=sp: self._sortieren(sp))
            for taste in ("<Return>", "<space>"):              # auch per Tastatur (Tab, dann Enter)
                l.bind(taste, lambda e, sp=sp: self._sortieren(sp))

        werte = {land: {feld: self._zellwert(st[land], feld) for feld, _, _ in self.SPALTEN} for land in st}
        gesamt = {land: self._gesamt(st[land], bed) for land in st}
        sp = sortierung.get("spalte", "land")
        if sp == "land":
            reihen = sorted(st, key=lambda l: tx.sortier_name(tx.land_name(l)), reverse=sortierung.get("ab", False))
        else:
            def wert(l):
                a = gesamt[l] if sp == "gesamt" else werte[l].get(sp, (None, ""))[0]
                return -1.0 if a is None else a
            reihen = sorted(st, key=lambda l: tx.sortier_name(tx.land_name(l)))
            reihen.sort(key=wert, reverse=sortierung.get("ab", True))

        for i, land in enumerate(reihen, 1):
            d = st[land]
            fertig = d["erledigt"]
            bg = p.zebra if i % 2 == 0 else p.karte
            if fertig:
                bg = aussehen.mischen(bg, p.ok, .22)
            name = ("✓ " if fertig else "") + tx.land_name(land)
            z = zelle(i, 0, bg)
            if flaggen_an:
                self._flaggen_zelle(z, land, name, p.ok if fertig else p.text, bg, fett)
            else:
                tk.Label(z, text=name, background=bg, foreground=p.ok if fertig else p.text,
                         font=fett).pack(anchor="w")
            spalten = [("gesamt", None, gesamt[land], ("%s %%" % tx.zahl(gesamt[land] * 100, 0)) +
                        (" ✓" if gesamt[land] >= 1 else ""), False)]
            for feld, _, farbe in self.SPALTEN:
                a, text = werte[land][feld]
                aus = not bed.get(feld, STANDARD_REGELN["bedingungen"].get(feld, True))
                spalten.append((feld, farbe, a, text + (" (%s)" % tr("aus") if aus else ""), aus))
            for j, (feld, farbe, anteil, text, aus) in enumerate(spalten, 1):
                z = zelle(i, j, bg)
                if anteil is None:
                    tk.Label(z, text=text, background=bg, foreground=p.text2, font=klein).pack(anchor="w")
                    continue
                reihe = tk.Frame(z, background=bg)
                reihe.pack(anchor="w")
                c = tk.Canvas(reihe, width=40, height=7, highlightthickness=0, background=p.spur)
                c.pack(side="left", padx=(0, 6))
                if anteil > 0:
                    if aus:
                        fuell = p.text2
                    elif feld == "gesamt" or self.e.get("balken") == "fortschritt":
                        fuell = self.fortschritt_farbe(anteil) if self.e.get("balken") == "fortschritt" \
                            else self.farben["gesamt"]
                    else:
                        fuell = self.farben[farbe]
                    c.create_rectangle(0, 0, max(2, int(40 * min(1.0, anteil))), 7, outline="", fill=fuell)
                tk.Label(reihe, text=text, background=bg, foreground=p.text2 if aus else p.text,
                         font=fett if feld == "gesamt" else klein).pack(side="left")
        innen.update_idletasks()
        self.tabelle._groesse()

    def fortschritt_farbe(self, anteil):
        """rot (wenig) -> gelb (halb) -> gruen (fertig), passend zum hellen/dunklen Modus."""
        p = self.p
        if anteil >= 1:
            return p.ok
        if anteil < .5:
            return aussehen.mischen(p.fehler, p.warte, anteil * 2)
        return aussehen.mischen(p.warte, p.ok, (anteil - .5) * 2)
