# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Einrichtungs-Assistent (9 Schritte)."""
import logging, os, threading, time
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from kern.kartenindex import _sicht_cache
from kern.waechter import finde_plaetze, liste_spielstaende, vorschau
from oberflaeche import aussehen
from oberflaeche.helfer import Rollrahmen, fehler_text, zeit_text
from spiel.spielstand import profil_anzeigename
from system.autostart import autostart_setzen
from system.extractor import EXTRACTOR_SEITE, PLATZ_BENOETIGT, einrichten, finde_extractor, lade_extractor
from system.pfade import daten_ordner, oeffne_url
from system.spielsuche import finde_cloud_profile, finde_profile, finde_spielordner, freier_platz, index_passt, pruefe_spielordner, unterordner_korrigieren
from system.updates import virustotal_url
from system.version import REPO
from texte import texte as tx
from texte.texte import tr

log = logging.getLogger("completionist")


SCHRITTE = 9


class AssistentTeil:
    """Einrichtungs-Assistent (9 Schritte)."""

    def assistent(self, schritt):
        self.a_schritt = schritt
        f = self.neu_aufbauen()
        kopf = ttk.Frame(f)
        kopf.pack(fill="x")
        ttk.Label(kopf, text=tr("titel"), style="Titel.TLabel").pack(side="left")
        ttk.Label(kopf, text=tr("a_schritt", schritt, SCHRITTE), style="Klein.TLabel").pack(side="right")
        ttk.Label(f, text=tr("untertitel"), style="Unter.TLabel").pack(anchor="w", pady=(0, 10))
        ttk.Separator(f).pack(fill="x")
        unten = ttk.Frame(f)
        unten.pack(side="bottom", fill="x", pady=(10, 0))
        ttk.Separator(f).pack(side="bottom", fill="x")
        self.a_inhalt = ttk.Frame(f, padding=(4, 12))
        self.a_inhalt.pack(fill="both", expand=True)
        self.a_zurueck = ttk.Button(unten, text=tr("zurueck"), command=lambda: self.assistent(schritt - 1))
        if schritt > 1:
            self.a_zurueck.pack(side="left")
        if self.e.get("eingerichtet") and schritt == 1:
            # neu gestartete Einrichtung: nur auf der ersten Seite zurück ohne Änderungen (nicht mitten im Einlesen)
            ttk.Button(unten, text=tr("abbrechen"), command=self._a_abbrechen).pack(side="left", padx=6)
        self.a_weiter = ttk.Button(unten, text=tr("fertig") if schritt == SCHRITTE else tr("weiter"),
                                   command=self._a_weiter)
        self.a_weiter.pack(side="right")
        self.a_nach = None
        getattr(self, "_a%d" % schritt)(self.a_inhalt)

    def _a_abbrechen(self):
        self.pausiert = False
        log.info("Einrichtung abgebrochen, zurueck zum Hauptfenster")
        self.hauptfenster()

    def _a_ok(self, ok):
        self.a_weiter.configure(state="normal" if ok else "disabled")

    def _a_weiter(self):
        if self.a_nach:
            if self.a_nach() is False:
                return
        if self.a_schritt < SCHRITTE:
            self.assistent(self.a_schritt + 1)

    def _a_titel(self, f, key):
        ttk.Label(f, text=tr(key), style="Fett.TLabel", font=("Segoe UI", 13, "bold")).pack(anchor="w",
                                                                                              pady=(0, 8))

    def _text(self, f, text, **kw):
        l = ttk.Label(f, text=text, wraplength=860, justify="left", **kw)
        l.pack(anchor="w", fill="x", pady=(0, 8))
        f.bind("<Configure>", lambda e: l.configure(wraplength=max(300, e.width - 20)), add="+")
        return l

    # 1 Sprache
    def _a1(self, f):
        self._a_titel(f, "a1_titel")
        self._text(f, tr("a1_text"))
        wahl = tk.StringVar(value=self.e["sprache"])

        def setzen():
            self.e["sprache"] = wahl.get()
            tx.setze_sprache(wahl.get())
            self.speichern()
            self.root.title(tr("titel"))
            self.assistent(1)
        for code, name in (("de", "Deutsch"), ("en", "English")):
            ttk.Radiobutton(f, text=name, value=code, variable=wahl, command=setzen).pack(anchor="w", pady=3)

        # Aussehen gleich beim ersten Start waehlen; die Seite faerbt sich sofort um
        ttk.Separator(f).pack(fill="x", pady=12)
        ttk.Label(f, text=tr("a1_aussehen"), style="Fett.TLabel").pack(anchor="w", pady=(0, 6))
        z = ttk.Frame(f)
        z.pack(anchor="w")
        modus = tk.StringVar(value=self.e.get("modus", "hell"))
        akzent = tk.StringVar(value=self.e.get("akzent", "blau"))

        def aussehen_setzen():
            self.e["modus"], self.e["akzent"] = modus.get(), akzent.get()
            self.speichern()
            self.farben_setzen()
            self.assistent(1)
        ttk.Label(z, text=tr("e_modus")).grid(row=0, column=0, sticky="w", padx=(0, 12), pady=3)
        for i, m in enumerate(aussehen.MODI):
            ttk.Radiobutton(z, text=tr("modus_" + m), value=m, variable=modus, command=aussehen_setzen).grid(
                row=0, column=1 + i, sticky="w", padx=(0, 14))
        ttk.Label(z, text=tr("e_akzent")).grid(row=1, column=0, sticky="nw", padx=(0, 12), pady=3)
        farben = tk.Frame(z, background=self.p.bg)
        farben.grid(row=1, column=1, columnspan=6, sticky="w", pady=3)
        for i, a in enumerate(aussehen.AKZENTE):
            c = aussehen.AKZENT_FARBEN[a][1 if self.p.dunkel else 0]
            zelle = tk.Frame(farben, background=self.p.bg)
            zelle.grid(row=i // 6, column=i % 6, sticky="w", padx=(0, 14), pady=2)
            tk.Label(zelle, text="●", foreground=c, background=self.p.bg, font=("Segoe UI", 12)).pack(side="left")
            ttk.Radiobutton(zelle, text=tr("akzent_" + a), value=a, variable=akzent,
                            command=aussehen_setzen).pack(side="left")

    # 2 Wozu
    def _a2(self, f):
        self._a_titel(f, "a2_titel")
        self._wozu_inhalt(f)

    def _wozu_inhalt(self, f, mit_windows=True):
        rr = Rollrahmen(f)
        rr.pack(fill="both", expand=True)
        self._text(rr.innen, tr("wozu_text"))
        if mit_windows:
            ttk.Separator(rr.innen).pack(fill="x", pady=8)
            self._windows_hinweis(rr.innen)

    def _windows_hinweis(self, f, sha=None):
        self._text(f, tr("windows_hinweis"), style="Klein.TLabel")
        z = ttk.Frame(f)
        z.pack(anchor="w")
        url = ("https://www.virustotal.com/gui/file/" + sha) if sha else None
        ttk.Button(z, text=tr("virustotal"),
                   command=lambda: oeffne_url(url or virustotal_url())).pack(side="left")
        ttk.Label(z, text=" · ").pack(side="left")
        l = ttk.Label(z, text=tr("mehr_erfahren"), foreground=self.p.akzent, cursor="hand2")
        l.pack(side="left")
        l.bind("<Button-1>", lambda e: oeffne_url("https://github.com/%s#windows-hinweis" % REPO))

    # 3 Spielordner
    def _a3(self, f):
        self._a_titel(f, "a3_titel")
        self._text(f, tr("a3_text"))
        if not self.e.get("spielordner"):
            self.e["spielordner"] = finde_spielordner()
            self.a3_auto = bool(self.e["spielordner"])
        else:
            self.a3_auto = getattr(self, "a3_auto", False)
        if self.a3_auto:
            ttk.Label(f, text=tr("a3_gefunden")).pack(anchor="w")
        else:
            self._text(f, tr("a3_nicht_gefunden"))
        z = ttk.Frame(f)
        z.pack(fill="x", pady=4)
        var = tk.StringVar(value=self.e.get("spielordner") or "")
        ttk.Entry(z, textvariable=var).pack(side="left", fill="x", expand=True)
        status = ttk.Label(f, text="")
        status.pack(anchor="w", pady=6)

        def pruefen(*_):
            p = var.get().strip()
            g = pruefe_spielordner(p)
            if g == "unterordner":
                p = unterordner_korrigieren(p)
                var.set(p)
                return
            self.e["spielordner"] = p if g is None else None
            status.configure(text=tr("ordner_ok") if g is None else tr("ordner_" + g),
                             foreground=self.p.ok if g is None else self.p.fehler)
            self._a_ok(g is None)

        def suchen():
            p = filedialog.askdirectory(initialdir=var.get() or None, title=tr("a3_titel"))
            if p:
                var.set(os.path.normpath(p))
        ttk.Button(z, text=tr("durchsuchen"), command=suchen).pack(side="left", padx=(6, 0))
        var.trace_add("write", pruefen)
        pruefen()
        self.a_nach = self.speichern

    # 4 Profile
    def _a4(self, f):
        self._a_titel(f, "a4_titel")
        self._text(f, tr("a4_text"))
        liste = ttk.Frame(f)
        liste.pack(fill="x", pady=4)
        hinweis = ttk.Label(f, text="", foreground=self.p.fehler)

        def fuellen():
            for w in liste.winfo_children():
                w.destroy()
            prof = finde_profile()
            if not prof:
                ttk.Label(liste, text=tr("a4_keine"), foreground=self.p.fehler).pack(anchor="w")
            for p, name, pid in prof:
                ttk.Label(liste, text="•  %s (%s)" % (name, pid)).pack(anchor="w")
            cloud = finde_cloud_profile()
            hinweis.configure(text=tr("a4_cloud_gefunden", "\n".join("•  %s (%s)" % c for c in cloud))
                              if cloud else "")
        fuellen()
        hinweis.pack(anchor="w", pady=(6, 0))
        ttk.Separator(f).pack(fill="x", pady=8)
        self._text(f, tr("a4_cloud"), style="Klein.TLabel")
        z = ttk.Frame(f)
        z.pack(anchor="w")
        bestaetigt = ttk.Label(z, text="")

        def neu_suchen():
            fuellen()
            self.bestaetigen(bestaetigt, tr("profile_gesucht", time.strftime("%H:%M"), len(finde_profile())), 4000)
        ttk.Button(z, text=tr("erneut_suchen"), command=neu_suchen).pack(side="left")
        bestaetigt.pack(side="left", padx=8)

    # 5 Extractor
    def _a5(self, f):
        self._a_titel(f, "a5_titel")
        self._text(f, tr("a5_text"))
        status = ttk.Label(f, text="", wraplength=860, justify="left")
        knoepfe = ttk.Frame(f)
        knoepfe.pack(anchor="w", pady=6)
        status.pack(anchor="w", pady=6)

        def zeigen():
            p = finde_extractor(self.e)
            if p:
                status.configure(text=tr("a5_vorhanden", p), foreground=self.p.ok)
            self._a_ok(bool(p))

        def laden():
            status.configure(text=tr("a5_laedt"), foreground=self.p.text)
            b1.configure(state="disabled")

            def arbeit():
                try:
                    lade_extractor()
                    self.e["extractor_eigen"] = None
                    self.q.put({"typ": "ui", "f": lambda: (zeigen(), b1.configure(state="normal"))})
                except Exception as fehler:
                    log.exception("Extractor laden")
                    m = fehler_text(fehler)
                    self.q.put({"typ": "ui", "f": lambda: (status.configure(text=tr("a5_fehler", m),
                                                                            foreground=self.p.fehler),
                                                           b1.configure(state="normal"))})
            threading.Thread(target=arbeit, daemon=True).start()

        def eigen():
            p = filedialog.askopenfilename(title="extractor.exe",
                                           filetypes=[("extractor.exe", "*.exe"), ("*", "*")])
            if p:
                self.e["extractor_eigen"] = os.path.normpath(p)
                self.speichern()
                zeigen()
        b1 = ttk.Button(knoepfe, text=tr("a5_laden"), command=laden)
        b1.pack(side="left")
        ttk.Button(knoepfe, text=tr("a5_eigen"), command=eigen).pack(side="left", padx=8)
        l = ttk.Label(f, text=EXTRACTOR_SEITE, foreground=self.p.akzent, cursor="hand2")
        l.pack(anchor="w")
        l.bind("<Button-1>", lambda e: oeffne_url(EXTRACTOR_SEITE))
        zeigen()
        self.a_nach = self.speichern

    # 6 Einlesen
    def _a6(self, f):
        self._a_titel(f, "a6_titel")
        self._text(f, tr("a6_text"))
        frei = freier_platz(daten_ordner())
        brauch = PLATZ_BENOETIGT / 1024 ** 3
        genug = frei is None or frei >= PLATZ_BENOETIGT
        if frei is not None:
            ttk.Label(f, text=tr("a6_platz", tx.zahl(frei / 1024 ** 3, 1), tx.zahl(brauch, 0))).pack(anchor="w")
        if not genug:
            ttk.Label(f, text=tr("a6_zu_wenig"), foreground=self.p.fehler).pack(anchor="w")
        self.a6_balken = ttk.Progressbar(f, maximum=1000, length=600)
        self.a6_balken.pack(fill="x", pady=10)
        self.a6_status = ttk.Label(f, text="", wraplength=860, justify="left")
        self.a6_status.pack(anchor="w")
        self.a6_knopf = ttk.Button(f, text=tr("a6_start"), command=self._a6_start)
        self.a6_knopf.pack(anchor="w", pady=8)
        if not genug:
            self.a6_knopf.configure(state="disabled")
        fertig = self.index is not None and index_passt(self.index, self.e.get("spielordner")) \
            and self.index.get("quellen")
        if fertig:
            self.a6_balken["value"] = 1000
            self._a6_fertig_text()
        self._a_ok(bool(fertig))

    def _a6_fertig_text(self):
        self.a6_status.configure(text=tr("a6_fertig", len(self.index["laender"]),
                                         sum(len(l["staedte"]) for l in self.index["laender"].values())),
                                 foreground=self.p.ok)

    def _fortschritt_text(self, info):
        if info[0] == "entpacken":
            return tr("a6_entpacken", info[1], info[2], info[3])
        sub = info[1]
        if isinstance(sub, tuple) and sub[0] == "karte":
            return tr("a6_karte", sub[1], sub[2])
        return tr("a6_schritt")

    def _a6_start(self):
        self.a6_knopf.configure(state="disabled")
        self.a_zurueck.configure(state="disabled")
        self._a_ok(False)
        self.einlesen_laeuft = True

        def fs(anteil, info):
            if self.fortschritt_gedrosselt(anteil):
                self.q.put({"typ": "ui", "f": lambda: self._a6_fs(anteil, info)})

        def arbeit():
            try:
                idx = einrichten(self.e["spielordner"], fs, finde_extractor(self.e))

                def ok():
                    self.index = idx
                    self.einlesen_laeuft = False
                    self.status_anzeige()
                    if not (getattr(self, "a6_balken", None) and self.a6_balken.winfo_exists()):
                        # Einrichtungsseite gibt es nicht mehr: Ergebnis trotzdem übernehmen
                        _sicht_cache.clear()
                        self.waechter_starten()
                        self.hauptfenster()
                        return
                    self.a6_balken["value"] = 1000
                    self._a6_fertig_text()
                    self.a_zurueck.configure(state="normal")
                    self._a_ok(True)
                self.q.put({"typ": "ui", "f": ok})
            except Exception as fehler:
                log.exception("Einrichtung")
                m = fehler_text(fehler)

                def schlecht():
                    self.einlesen_laeuft = False
                    self.status_anzeige()
                    if not (getattr(self, "a6_status", None) and self.a6_status.winfo_exists()):
                        self.einlesen_fehlgeschlagen(m)
                        return
                    self.a6_status.configure(text=tr("a6_fehler", m), foreground=self.p.fehler)
                    self.a6_knopf.configure(state="normal")
                    self.a_zurueck.configure(state="normal")
                self.q.put({"typ": "ui", "f": schlecht})
        threading.Thread(target=arbeit, daemon=True).start()

    def _a6_fs(self, anteil, info):
        if getattr(self, "a6_balken", None) and self.a6_balken.winfo_exists():
            self.a6_balken["value"] = int(anteil * 1000)
            self.a6_status.configure(text=self._fortschritt_text(info), foreground=self.p.text)

    # 7 Autostart
    def _a7(self, f):
        self._a_titel(f, "a7_titel")
        self._text(f, tr("a7_text"))
        z = ttk.Frame(f)
        z.pack(anchor="w", pady=8)

        def setzen(an):
            if os.name == "nt" and not autostart_setzen(an) and an:
                messagebox.showerror(tr("fehler"), tr("autostart_fehler"), parent=self.root)
                an = False
            self.e["autostart"] = an
            self.speichern()
            self.assistent(8)
        ttk.Button(z, text=tr("ja"), command=lambda: setzen(True)).pack(side="left")
        ttk.Button(z, text=tr("nein"), command=lambda: setzen(False)).pack(side="left", padx=8)
        self.a_weiter.pack_forget()

    # 8 Spielstand anlegen
    def _a8(self, f):
        self._a_titel(f, "a8_titel")
        self._text(f, tr("a8_anleitung"))
        self.a8_gefunden = ttk.Label(f, text="")
        self.a8_gefunden.pack(anchor="w", pady=(0, 8))
        ttk.Separator(f).pack(fill="x", pady=6)
        self.a8_bereich = ttk.Frame(f)
        self.a8_bereich.pack(fill="both", expand=True)
        staende = liste_spielstaende([p for p, _, _ in finde_profile()])
        self.a8_staende = staende
        self._a8_vorschau(staende[0] if staende else None)
        self._a8_suchen()

    def _a8_suchen(self):
        if self.a_schritt != 8 or not self.a8_gefunden.winfo_exists():
            return
        try:
            pl = finde_plaetze([p for p, _, _ in finde_profile()], self.e.get("praefix"))
        except Exception:
            pl = []
        if pl:
            self.a8_gefunden.configure(text=tr("a8_gefunden", pl[0][3], profil_anzeigename(pl[0][1])),
                                       foreground=self.p.ok)
        else:
            self.a8_gefunden.configure(text=tr("a8_warte", self.e.get("praefix")), foreground=self.p.text2)
        self.root.after(2500, self._a8_suchen)

    def _a8_vorschau(self, stand):
        for w in self.a8_bereich.winfo_children():
            w.destroy()
        f = self.a8_bereich
        self._a_ok(True)
        if not stand:
            ttk.Label(f, text=tr("a8_keine")).pack(anchor="w")
            return
        mtime, pfad, prof, name = stand
        z = ttk.Frame(f)
        z.pack(fill="x")
        ttk.Label(z, text=tr("a8_letzter", name, zeit_text(time.strftime("%Y-%m-%d %H:%M:%S",
                                                                         time.localtime(mtime))), prof),
                  wraplength=640, justify="left").pack(side="left")
        if len(self.a8_staende) > 1:
            ttk.Button(z, text=tr("a8_anderer"), command=self._a8_anderer).pack(side="right")
        try:
            n_st, laender = vorschau(self.index, pfad, {
                "bedingungen": self.e["bedingungen"]})
        except Exception as fehler:
            log.warning("Vorschau: %s", fehler)
            binaer = getattr(fehler, "art", None) == "binaer"
            ttk.Label(f, text=tr("w_binaer") if binaer else tr("w_lesen", fehler), foreground=self.p.fehler,
                      wraplength=820, justify="left").pack(anchor="w", pady=6)
            return
        if not n_st:
            return
        rahmen = ttk.Frame(f, padding=10, relief="groove")
        rahmen.pack(fill="x", pady=8)
        txt = tr("a8_vorschau", n_st, tr("a8_laender", len(laender)) if laender else "")
        self._text(rahmen, txt)
        var = tk.BooleanVar(value=False)
        ttk.Checkbutton(rahmen, text=tr("a8_verstanden"), variable=var,
                        command=lambda: self._a_ok(var.get())).pack(anchor="w")
        self._a_ok(False)

    def _a8_anderer(self):
        d = self.dialog(tr("a8_anderer"))
        lb = tk.Listbox(d, width=80, height=14)
        lb.pack(fill="both", expand=True, padx=10, pady=10)
        for mtime, pfad, prof, name in self.a8_staende[:200]:
            lb.insert("end", "%s  ·  %s  ·  %s" % (name, prof, time.strftime("%Y-%m-%d %H:%M",
                                                                            time.localtime(mtime))))

        def ok():
            s = lb.curselection()
            if s:
                self._a8_vorschau(self.a8_staende[s[0]])
            d.destroy()
        ttk.Button(d, text=tr("ok"), command=ok).pack(pady=(0, 10))
        lb.bind("<Double-1>", lambda e: ok())

    # 9 Fertig
    def _a9(self, f):
        self._a_titel(f, "a9_titel")
        self._text(f, tr("a9_text"))

        def ende():
            self.pausiert = False
            self.e["eingerichtet"] = True
            self.speichern()
            log.info("Einrichtung abgeschlossen")
            self.hauptfenster()
            self.waechter_starten()
            return False
        self.a_nach = ende
