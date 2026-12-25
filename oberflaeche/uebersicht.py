# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Reiter Übersicht: Letzte Prüfung und Länder-Tabelle."""
import time
import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk

from kern.kartenindex import name_trophaee, name_video
from kern.regeln import GARAGE_GROSS, STANDARD_REGELN
from oberflaeche import aussehen, flaggen
from oberflaeche.helfer import Zeichentabelle, mitwachsen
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
        self.tabelle = Zeichentabelle(f, hintergrund=self.p.bg)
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
                   "kartenmod_vielleicht": "w_kartenmod_vielleicht", "mods": "w_mods",
                   "dlc_karte_unbekannt": "w_dlc_karte_unbekannt", "entpack_fehler": "w_entpack_fehler"}.get(art)
            if not key:
                continue
            if art in ("kartenmod_vielleicht", "mods", "dlc_unbekannt", "dlc_karte_unbekannt"):     # nur Hinweis: ruhig, nicht rot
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

    def _flagge(self, land, h, bg):
        """Bild der Flagge in Zeilenhoehe, rechts weich auslaufend (zwischengespeichert)."""
        bilder = self.__dict__.setdefault("_flaggen_bilder", {})
        if len(bilder) > 200:            # nach Farb- oder Moduswechseln nicht endlos alte Bilder sammeln
            bilder.clear()
        schl = (land, bg, h)
        if schl not in bilder:
            bild = tk.PhotoImage(width=flaggen.flaggen_breite(h - 2), height=h)
            if flaggen.FLAGGEN.get(land):
                bild.put(flaggen.verlauf(land, h, bg))
            bilder[schl] = bild
        return bilder[schl]

    def _textbreite(self, schrift, text):
        """Breite eines Textes in Pixeln (gemerkt: das Ausmessen ist der langsamste Teil des Zeichnens)."""
        breiten = self.__dict__.setdefault("_textbreiten", {})
        if len(breiten) > 5000:
            breiten.clear()
        schl = (str(schrift), text)
        if schl not in breiten:
            breiten[schl] = schrift.measure(text)
        return breiten[schl]

    def _tabelle_werte(self, st, bed):
        """Zeilen in Anzeigereihenfolge: [(Land, erledigt, [(Feld, Farbe, Anteil, Text, ausgeschaltet)])]."""
        sortierung = self.e.get("tabelle_sort") or {}
        sp, ab = sortierung.get("spalte", "land"), sortierung.get("ab", False)
        zeilen = []
        for land in sorted(st, key=lambda l: tx.sortier_name(tx.land_name(l)), reverse=sp == "land" and ab):
            gesamt = self._gesamt(st[land], bed)
            spalten = [("gesamt", self.farben["gesamt"], gesamt,
                        "%s %%%s" % (tx.zahl(gesamt * 100, 0), " ✓" if gesamt >= 1 else ""), False)]
            for feld, _, farbe in self.SPALTEN:
                a, text = self._zellwert(st[land], feld)
                aus = not bed.get(feld, STANDARD_REGELN["bedingungen"].get(feld, True))
                spalten.append((feld, self.farben[farbe], a, text + (" (%s)" % tr("aus") if aus else ""), aus))
            zeilen.append((land, st[land]["erledigt"], spalten))
        if sp != "land":
            zeilen.sort(key=lambda z: next((-1.0 if x[2] is None else x[2] for x in z[2] if x[0] == sp), -1.0),
                        reverse=ab)
        return zeilen

    def tabelle_zeigen(self):
        """Malt die Laender-Tabelle auf eine einzige Zeichenflaeche. Frueher war jede Zelle aus eigenen
        Fensterteilen (ueber 1000 Stueck); das Neuzeichnen hielt das Fenster unter Windows etwa eine Sekunde an."""
        p, c = self.p, self.tabelle.c
        self.tabelle.leeren()
        st = self.waechter.stand_von(self.platz) if (self.waechter and self.platz) else None
        if not st:
            c.create_text(2, 2, text=tr("keine_laender"), anchor="nw", fill=p.text2, font=("Segoe UI", 10))
            self.tabelle.fertig(0, 0)
            return
        if not hasattr(self, "_tabelle_schrift"):    # einmal anlegen: das Ausmessen neuer Schriften ist langsam
            self._tabelle_schrift = (tkfont.Font(root=self.root, family="Segoe UI", size=9),
                                     tkfont.Font(root=self.root, family="Segoe UI", size=10, weight="bold"))
        klein, fett = self._tabelle_schrift
        zeilen = self._tabelle_werte(st, self.e.get("bedingungen", {}))
        flaggen_an = self.e.get("flaggen", False)
        sortierung = self.e.get("tabelle_sort") or {}
        h = fett.metrics("linespace") + 12
        balken, rand = 40, 8
        links = flaggen.flaggen_breite(h - 2) + 8 if flaggen_an else rand
        namen = {land: ("✓ " if fertig else "") + tx.land_name(land) for land, fertig, _ in zeilen}

        # Kopfzeile: anklickbar zum Sortieren, ▲/▼ an der aktiven Spalte. Eigene Elemente, damit sie auch per
        # Tastatur erreichbar sind (Tab, dann Enter).
        kopf = []
        for sp, name, farbe in [("land", tr("sp_land"), p.text2), ("gesamt", "● " + tr("sp_gesamt"),
                                                                  self.farben["gesamt"])] + \
                [(feld, "● " + tr(key), self.farben[farbe]) for feld, key, farbe in self.SPALTEN]:
            pfeil = (" ▼" if sortierung.get("ab") else " ▲") if sortierung.get("spalte", "land") == sp else ""
            l = tk.Label(c, text=name + pfeil, background=p.karte, foreground=farbe, font=fett, cursor="hand2",
                         takefocus=1, highlightthickness=1, highlightbackground=p.karte, highlightcolor=p.akzent)
            for ereignis in ("<Button-1>", "<Return>", "<space>"):
                l.bind(ereignis, lambda e, sp=sp: self._sortieren(sp))
            kopf.append(l)

        def zellbreite(spalte):
            feld, _, anteil, text, _ = spalte
            return self._textbreite(fett if feld == "gesamt" else klein, text) + (0 if anteil is None else balken + 6)
        breiten = [max([kopf[0].winfo_reqwidth() + rand] + [links + self._textbreite(fett, n) for n in namen.values()]) + rand]
        for j in range(len(zeilen[0][2])):
            breiten.append(max([kopf[j + 1].winfo_reqwidth()] + [zellbreite(z[2][j]) for z in zeilen]) + 2 * rand)
        xs = [0]                                     # linker Rand jeder Spalte
        for b in breiten:
            xs.append(xs[-1] + b)

        # "breit": reicht ueber die ganze Breite. "rechts": rueckt mit, wenn die Land-Spalte breiter wird.
        c.create_rectangle(0, 0, xs[-1], h, fill=p.karte, outline="", tags="breit")
        for j, l in enumerate(kopf):
            c.create_window(xs[j] + rand - 2, h // 2, window=l, anchor="w", tags="rechts" if j else "")
        for i, (land, fertig, spalten) in enumerate(zeilen, 1):
            y = i * h
            bg = p.zebra if i % 2 == 0 else p.karte
            if fertig:
                bg = aussehen.mischen(bg, p.ok, .22)
            c.create_rectangle(0, y, xs[-1], y + h, fill=bg, outline="", tags="breit")
            if flaggen_an:
                c.create_image(0, y, image=self._flagge(land, h, bg), anchor="nw")
            c.create_text(links, y + h // 2, text=namen[land], anchor="w", font=fett,
                          fill=p.ok if fertig else p.text)
            for j, (feld, farbe, anteil, text, aus) in enumerate(spalten, 1):
                x, m = xs[j] + rand, y + h // 2
                if anteil is not None:
                    c.create_rectangle(x, m - 3, x + balken, m + 4, fill=p.spur, outline="", tags="rechts")
                    if anteil > 0:
                        if aus:
                            farbe = p.text2
                        elif self.e.get("balken") == "fortschritt":
                            farbe = self.fortschritt_farbe(anteil)
                        c.create_rectangle(x, m - 3, x + max(2, int(balken * min(1.0, anteil))), m + 4, fill=farbe,
                                           outline="", tags="rechts")
                    x += balken + 6
                c.create_text(x, m, text=text, anchor="w", font=fett if feld == "gesamt" else klein,
                              fill=p.text2 if aus or anteil is None else p.text, tags="rechts")
        hoehe = (len(zeilen) + 1) * h
        for i in range(len(zeilen) + 2):
            c.create_line(0, i * h, xs[-1], i * h, fill=p.linie, tags="breit")
        for j, x in enumerate(xs):
            c.create_line(x, 0, x, hoehe, fill=p.linie, tags="rechts" if j else "")
        self.tabelle.fertig(xs[-1], hoehe)

    def fortschritt_farbe(self, anteil):
        """rot (wenig) -> gelb (halb) -> gruen (fertig), passend zum hellen/dunklen Modus."""
        p = self.p
        if anteil >= 1:
            return p.ok
        if anteil < .5:
            return aussehen.mischen(p.fehler, p.warte, anteil * 2)
        return aussehen.mischen(p.warte, p.ok, (anteil - .5) * 2)
