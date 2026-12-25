# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Kleine Fenster: Was ist neu, Hilfe, Melden, Alles löschen, Update."""
import logging, os, sys, threading, time
import tkinter as tk
from tkinter import messagebox, ttk

from oberflaeche.helfer import fehler_text
from system.bericht import ARTEN, MAIL, betreff, issues_url, mail_url, neue_kennung, problembericht
from system.pfade import ablage_ordner, daten_ordner, datei_zeigen, ist_tragbar, oeffne_url, unterordner
from system.updates import update_installieren, update_laden
from system.version import ANZEIGE_VERSION, KOFI, REPO, VERSION, version_tupel
from texte import neuigkeiten as neu
from texte.texte import tr

log = logging.getLogger("completionist")


class DialogeTeil:
    """Kleine Fenster: Was ist neu, Hilfe, Melden, Alles löschen, Update."""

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
        if self.neu_ausstehend and self.root.state() != "withdrawn":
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
        d.geometry("%dx%d" % (min(760, d.winfo_screenwidth() - 80), min(620, d.winfo_screenheight() - 120)))
        f = ttk.Frame(d, padding=12)
        f.pack(fill="both", expand=True)
        ttk.Label(f, text=tr("a2_titel"), style="Fett.TLabel").pack(anchor="w", pady=(0, 8))
        self._wozu_inhalt(f)
        z = ttk.Frame(f)
        z.pack(fill="x", pady=(8, 0))
        ttk.Label(z, text="Completionist %s" % ANZEIGE_VERSION, style="Klein.TLabel").pack(side="left")
        ttk.Button(z, text=tr("projektseite"), command=lambda: oeffne_url("https://github.com/%s" % REPO)).pack(
            side="left", padx=8)
        ttk.Button(z, text=tr("kofi"), command=lambda: oeffne_url(KOFI)).pack(side="left")
        ttk.Button(z, text=tr("schliessen"), command=d.destroy).pack(side="right")

    def auswahl(self, titel, text, knoepfe, standard=None, breite=560):
        """Kleines Fenster mit Text und eigenen Knoepfen [(Schluessel, Beschriftung)]; wartet und liefert den
        Schluessel (None, wenn das Fenster geschlossen wurde). Knoepfe von links nach rechts in Leserichtung."""
        d = self.dialog(titel)
        erg = {"k": None}
        f = ttk.Frame(d, padding=14)
        f.pack(fill="both", expand=True)
        ttk.Label(f, text=text, wraplength=breite, justify="left").pack(anchor="w")
        z = ttk.Frame(f)
        z.pack(fill="x", pady=(14, 0))

        def wahl(k):
            erg["k"] = k
            d.destroy()
        for k, beschriftung in reversed(knoepfe):
            b = ttk.Button(z, text=beschriftung, command=lambda k=k: wahl(k))
            b.pack(side="right", padx=(6, 0))
            if k == standard:
                b.focus_set()
        d.grab_set()
        self.root.wait_window(d)
        return erg["k"]

    def problem_melden(self, ziel=None, warten=False):
        """Melden: Fehler, Wunsch, Hilfe/Frage oder Sonstiges. Erstellt die Bericht-ZIP mit Kennung und oeffnet
        E-Mail oder GitHub. ziel: Ordner fuer die ZIP (Standard: Datenordner/berichte). warten: erst
        zurueckkehren, wenn alles geschlossen ist (fuer den Loesch-Ablauf)."""
        d = self.dialog(tr("m_titel"))
        f = ttk.Frame(d, padding=12)
        f.pack(fill="both", expand=True)
        ttk.Label(f, text=tr("m_art"), style="Fett.TLabel").pack(anchor="w")
        art = tk.StringVar(value="F")
        z = ttk.Frame(f)
        z.pack(anchor="w", pady=(4, 0))
        for a in ARTEN:
            ttk.Radiobutton(z, text=tr("m_art_" + a), value=a, variable=art).pack(side="left", padx=(0, 12))
        art_info = ttk.Label(f, text="", style="Klein.TLabel")
        art_info.pack(anchor="w", pady=(2, 8))
        frage = ttk.Label(f, text="", style="Fett.TLabel")
        frage.pack(anchor="w")
        feld = tk.Text(f, height=7, width=70, wrap="word", background=self.p.feld, foreground=self.p.text,
                       insertbackground=self.p.text, relief="flat", highlightthickness=1,
                       highlightbackground=self.p.linie, highlightcolor=self.p.akzent, font=("Segoe UI", 10))
        feld.pack(fill="both", expand=True, pady=(4, 6))

        # Spielstand des gewaehlten Completionist-Platzes und die letzten zwei Sicherungen
        aktuell, sicherungen = None, []
        try:
            # die zuletzt gefundenen Plaetze der Ueberwachung (kein erneutes Durchsuchen im Fenster-Thread)
            for k, _prof, o, _n in ((self.waechter.plaetze or []) if self.waechter else []):
                if k == self.platz:
                    aktuell = os.path.join(o, "game.sii")
                    sicherungen = [pf for _z, pf, _m in self.waechter.sich.liste(k)][:2]
        except Exception:
            log.exception("Spielstand fuer Bericht")
        groesse = sum(os.path.getsize(x) for x in [aktuell] + sicherungen if x and os.path.isfile(x))
        mit_stand = tk.BooleanVar(value=False)            # nie vorausgewaehlt: der Spielstand ist persoenlich
        if aktuell:
            ttk.Checkbutton(f, text=tr("m_spielstand", max(1, round(groesse / 1e6))),
                            variable=mit_stand).pack(anchor="w")
            ttk.Label(f, text=tr("m_spielstand_i"), style="Klein.TLabel", wraplength=536,
                      justify="left").pack(anchor="w", padx=(24, 0))
        ttk.Label(f, text=tr("m_bericht_info"), style="Klein.TLabel", wraplength=560,
                  justify="left").pack(anchor="w", pady=(8, 0))

        knoepfe = ttk.Frame(f)
        knoepfe.pack(fill="x", pady=(10, 0))
        k_mail = ttk.Button(knoepfe, text=tr("m_mail"), command=lambda: senden("mail"))
        k_git = ttk.Button(knoepfe, text=tr("m_github"), command=lambda: senden("github"))
        k_mail.pack(side="right")
        k_git.pack(side="right", padx=6)
        ttk.Button(knoepfe, text=tr("abbrechen"), command=d.destroy).pack(side="right")
        zu_kurz = ttk.Label(knoepfe, text=tr("m_zu_kurz"), style="Klein.TLabel")

        def text():
            return feld.get("1.0", "end").strip()

        def pruefen(*_):
            genug = len(text()) >= 15
            k_mail.configure(state="normal" if genug else "disabled")
            k_git.configure(state="normal" if genug else "disabled")
            if genug:
                zu_kurz.pack_forget()
            elif not zu_kurz.winfo_ismapped():
                zu_kurz.pack(side="left")

        def art_gewechselt(*_):
            a = art.get()
            art_info.configure(text=tr("m_info_" + a))
            frage.configure(text=tr("m_frage_" + a))
        art.trace_add("write", art_gewechselt)
        feld.bind("<KeyRelease>", pruefen)
        art_gewechselt()
        pruefen()
        feld.focus_set()

        def senden(weg):
            if weg == "github" and aktuell and mit_stand.get() and not messagebox.askyesno(
                    tr("m_github"), tr("m_github_oeffentlich"), icon="warning", default="no", parent=d):
                return
            kennung = neue_kennung(art.get())
            beschreibung = text()
            try:
                p = problembericht(ziel or unterordner("berichte"),
                                   "Art: %s\n\n%s" % (tr("m_art_" + art.get()), beschreibung), kennung,
                                   (aktuell, sicherungen) if (aktuell and mit_stand.get()) else None)
            except Exception as fehler:
                log.exception("Bericht")
                messagebox.showerror(tr("fehler"), fehler_text(fehler), parent=d)
                return
            log.info("Meldung %s erstellt (%s)", kennung, weg)
            d.destroy()
            datei_zeigen(p)
            b = betreff(kennung)
            anhang = tr("m_github_anhang", os.path.basename(p))
            if weg == "mail":
                oeffne_url(mail_url(b, beschreibung, tr("m_text_einfuegen")))
            else:
                oeffne_url(issues_url(b, beschreibung + "\n\n" + anhang, tr("m_text_einfuegen") + "\n\n" + anhang))
            self.melden_fertig(weg, kennung, b, beschreibung, os.path.basename(p), warten)

        if warten:
            d.grab_set()
            self.root.wait_window(d)
            if self.da("_melden_fertig"):
                self.root.wait_window(self._melden_fertig)

    def melden_fertig(self, weg, kennung, b, beschreibung, zipname, warten=False):
        """Hinweis nach dem Erstellen: wie die Mail aussehen soll, mit Kopier-Knoepfen."""
        d = self.dialog(tr("m_fertig_titel"))
        self._melden_fertig = d
        f = ttk.Frame(d, padding=14)
        f.pack(fill="both", expand=True)
        ttk.Label(f, text=tr("m_fertig_" + weg), style="Fett.TLabel", wraplength=560,
                  justify="left").pack(anchor="w", pady=(0, 8))
        g = ttk.Frame(f)
        g.pack(fill="x")

        def kopieren(t, knopf):
            self.root.clipboard_clear()
            self.root.clipboard_append(t)
            knopf.configure(text="✓ " + tr("m_kopiert"))
        zeilen = [("m_an", MAIL, True), ("m_betreff", b, True), ("m_textzeile", beschreibung, True),
                  ("m_anhaengen", tr("m_anhang_wo", zipname), False)]
        if weg == "github":
            zeilen = [("m_anhaengen", tr("m_anhang_wo", zipname), False)]
        for r, (k, wert, kopierbar) in enumerate(zeilen):
            ttk.Label(g, text=tr(k), style="Fett.TLabel").grid(row=r, column=0, sticky="nw", padx=(0, 8), pady=2)
            kurz = wert if len(wert) < 70 else wert[:67].replace("\n", " ") + " …"
            ttk.Label(g, text=kurz.replace("\n", " "), wraplength=420, justify="left").grid(
                row=r, column=1, sticky="w", pady=2)
            if kopierbar:
                kn = ttk.Button(g, text=tr("m_kopieren"))
                kn.configure(command=lambda t=wert, kn=kn: kopieren(t, kn))
                kn.grid(row=r, column=2, sticky="e", padx=(8, 0), pady=2)
        ttk.Label(f, text=tr("m_kennung", kennung), style="Klein.TLabel").pack(anchor="w", pady=(10, 0))
        ttk.Button(f, text=tr("m_fertig"), command=d.destroy).pack(anchor="e", pady=(10, 0))
        if warten:
            d.grab_set()

    def loeschen_ablauf(self):
        """Alles loeschen in fuenf Schritten: zwei Warnungen, Rueckmeldung, Auswahl, Abschied.
        Liefert None (abgebrochen), "daten" oder "alles"."""
        if self.auswahl(tr("e_loeschen"), tr("l_warnung1", daten_ordner()),
                        [("weiter", tr("weiter")), ("ab", tr("abbrechen"))], "ab") != "weiter":
            return None
        if self.auswahl(tr("e_loeschen"), tr("l_warnung2"),
                        [("weiter", tr("weiter")), ("ab", tr("abbrechen"))], "ab") != "weiter":
            return None
        if self.auswahl(tr("e_loeschen"), tr("l_rueckmeldung"),
                        [("melden", tr("l_melden")), ("weiter", tr("l_ueberspringen"))], "weiter") == "melden":
            self.problem_melden(ziel=ablage_ordner(), warten=True)
        knoepfe = [("daten", tr("l_nur_daten"))] + ([] if ist_tragbar() else [("alles", tr("l_alles"))])
        k = self.auswahl(tr("e_loeschen"), tr("l_auswahl_zip" if ist_tragbar() else "l_auswahl"),
                         knoepfe + [("ab", tr("abbrechen"))], "ab")
        return k if k in ("daten", "alles") else None

    def update_hinweis_pruefen(self):
        """Neue Version einmal als Fenster anbieten (der Balken oben bleibt ohnehin). Nicht beim Einlesen, nicht
        solange nur das Tray-Symbol da ist; nach „Später" erst wieder nach 7 Tagen."""
        info = self.update_info
        if (not info or self.upd_hinweis_gezeigt or self.einlesen_laeuft
                or self.root.state() == "withdrawn" or self.update_laeuft
                or not self.da("upd_rahmen")):
            return
        sp = self.e.get("update_spaeter") or {}
        if sp.get("version") == info["version"] and time.time() < sp.get("bis", 0):
            return
        self.update_dialog(hinweis=True)

    def update_dialog(self, hinweis=False):
        info = self.update_info
        self.upd_hinweis_gezeigt = True                 # nie zwei Update-Fenster
        d = self.dialog(tr("upd_jetzt"))

        def spaeter():
            if hinweis:
                self.e["update_spaeter"] = {"version": info["version"], "bis": time.time() + 7 * 86400}
                self.speichern()
            d.destroy()
        d.protocol("WM_DELETE_WINDOW", spaeter)
        weg = tr("upd_spaeter") if hinweis else tr("abbrechen")
        f = ttk.Frame(d, padding=12)
        f.pack(fill="both", expand=True)
        ttk.Label(f, text=tr("upd_da", info["version"]), style="Fett.TLabel").pack(anchor="w", pady=(0, 6))
        if ist_tragbar():
            # ZIP-Fassung: nichts installieren, nur zur Download-Seite schicken
            ttk.Label(f, text=tr("upd_tragbar"), wraplength=560, justify="left").pack(anchor="w", pady=(0, 8))
            z = ttk.Frame(f)
            z.pack(fill="x", pady=(6, 0))
            ttk.Button(z, text=weg, command=spaeter).pack(side="right")
            ttk.Button(z, text=tr("upd_seite"), command=lambda: (oeffne_url(info.get("seite") or
                                                                           "https://github.com/%s/releases" % REPO),
                                                                d.destroy())).pack(side="right", padx=6)
            return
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
            self.update_laeuft = True

            def arbeit():
                try:
                    setup = update_laden(info)

                    def neu():
                        update_installieren(setup)      # startet erst 3 s spaeter, wenn wir zu sind
                        self.beenden()
                    self.q.put({"typ": "ui", "f": neu})
                except Exception as fehler:
                    log.exception("Update")
                    m = fehler_text(fehler)
                    self.update_laeuft = False
                    self.q.put({"typ": "ui", "f": lambda: (status.configure(text=tr("upd_fehler", m),
                                                                            foreground=self.p.fehler),
                                                           k.configure(state="normal"))})
            threading.Thread(target=arbeit, daemon=True).start()
        ttk.Button(z, text=weg, command=spaeter).pack(side="right")
        k = ttk.Button(z, text=tr("upd_jetzt"), command=los)
        k.pack(side="right", padx=6)
