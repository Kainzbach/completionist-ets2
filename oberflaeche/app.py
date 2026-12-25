# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Hauptprogramm: Fenster, Taskleiste, Ereignisse, Überwachung im Hintergrund."""
import logging, os, queue, re, sys, threading, time
import tkinter as tk
from tkinter import messagebox, ttk

from kern.kartenindex import lade_index, name_stadt, sicht_cache_leeren
from kern.regeln import regeln_aus
from kern.waechter import Waechter
from oberflaeche import aussehen
from oberflaeche.assistent import AssistentTeil
from oberflaeche.dialoge import DialogeTeil
from oberflaeche.einstellungen_seite import EinstellungenTeil
from oberflaeche.fehlt import FehltTeil
from oberflaeche.helfer import fehler_text, mitwachsen, symbol_bild, system_sprache, ton
from oberflaeche.protokoll_seite import ProtokollTeil
from oberflaeche.uebersicht import UebersichtTeil
from oberflaeche.verlauf import VerlaufTeil
from system.bericht import alles_loeschen
from system.extractor import einrichten, finde_extractor
from system.konfig import einstellungen_laden, einstellungen_speichern
from system.pfade import (daten_ordner, index_pfad, ist_tragbar, json_lesen, nach_beenden_starten, oeffne_url,
                          ordner_oeffnen)
from system.spielsuche import finde_profile, index_passt, pruefe_spielordner
from system.updates import pruefe_update, unter_mindestversion
from system.version import KOFI, REPO, STEAM_SPIELEN, VERSION
from texte import texte as tx
from texte.texte import tr

log = logging.getLogger("completionist")


def platz_sortierung(platz):
    """Spielstaende nach Profil, dann Name; Zahlen im Namen natuerlich (2 vor 10)."""
    _, profil, name = platz
    teile = [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", name or "")]
    return ((profil or "").lower(), [(0, t) if isinstance(t, int) else (1, t) for t in teile])


class App(AssistentTeil, UebersichtTeil, VerlaufTeil, FehltTeil, ProtokollTeil, EinstellungenTeil, DialogeTeil):
    """Hauptprogramm: Fenster, Taskleiste, Ereignisse, Überwachung im Hintergrund."""

    LOESCHEN_WARTEN = 60                  # Sekunden, die „Alles löschen“ auf einen laufenden Durchlauf wartet

    def __init__(self, root, argv=()):
        self.root = root
        self.argv = list(argv)
        self.e = einstellungen_laden()
        if not self.e.get("sprache"):
            self.e["sprache"] = system_sprache()
        tx.setze_sprache(self.e["sprache"])
        if self.e.get("modus") not in aussehen.MODI:
            # erster Start: einmalig das nehmen, was Windows gerade benutzt
            self.e["modus"] = "dunkel" if aussehen.windows_dunkel() else "hell"
        self.q = queue.Queue()
        self.sperre = threading.Lock()
        self.lauf_sperre = threading.Lock()      # gehalten, solange ein Durchlauf der Ueberwachung laeuft
        self.loeschen_laeuft = False
        self.stop = threading.Event()
        self.index = None
        self.waechter = None
        self.thread = None
        self.pausiert = False
        self.einlesen_laeuft = False
        self.letzte = {}                 # Platz -> letztes Pruef-Ereignis
        self.plaetze = []                # [(Schluessel, Profil, Name)]
        self.platz = None
        self.update_info = None
        self.veraltet = None              # Mindestversion, wenn diese Version zu alt ist (dann wird nichts geschrieben)
        self.update_laeuft = False       # Update wird geladen: Beenden aus dem Tray wartet
        self.upd_hinweis_gezeigt = False # Update-Fenster in dieser Sitzung schon gezeigt
        self.einlesen_anteil = 0.0
        self.instanz = None              # wird von start.py gesetzt
        self.neu_ausstehend = False      # "Was ist neu" wartet, bis das Fenster sichtbar ist
        self.tray = None
        self.fehlt_cache = {}
        self.verlauf_pfad = os.path.join(daten_ordner(), "verlauf.json")
        try:
            v = json_lesen(self.verlauf_pfad)
            self.verlauf = [x for x in v if isinstance(x, dict) and isinstance(x.get("platz"), str)] \
                if isinstance(v, list) else []
        except (OSError, ValueError):
            self.verlauf = []
        self.farben = dict(tx.FARBEN_STANDARD, **{k: v for k, v in (self.e.get("farben") or {}).items()
                                                     if k in tx.FARBEN_STANDARD and tx.ist_farbe(v)})

        root.title(tr("titel"))
        self._startgroesse()
        # Mausrad ueber Auswahlfeldern soll nichts verstellen, sondern die Seite weiter scrollen
        # (die Klassenbindung wird geleert; das Scrollen des Rollrahmens haengt an "all" und laeuft weiter)
        for ereignis in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            root.bind_class("TCombobox", ereignis, lambda e: None)
        self.bild = symbol_bild(64)
        if self.bild is not None:
            try:
                from PIL import ImageTk
                self._icon = ImageTk.PhotoImage(self.bild)
                root.iconphoto(True, self._icon)
            except Exception:
                log.info("Fenstersymbol nicht gesetzt", exc_info=True)
        self.farben_setzen()
        root.protocol("WM_DELETE_WINDOW", self.fenster_zu)
        root.report_callback_exception = lambda *a: log.error("Fehler im Fenster", exc_info=a)
        self.rahmen = None
        self.tray_starten()
        if self.e.get("eingerichtet") and self._index_laden():
            self.hauptfenster()
            self.waechter_starten()
            if "--autostart" in self.argv and self.tray:
                root.after(50, root.withdraw)
        elif self.e.get("eingerichtet") and os.path.isfile(index_pfad()) and finde_extractor(self.e) \
                and pruefe_spielordner(self.e.get("spielordner")) is None:
            # Kartenuebersicht einer aelteren Version: im Hintergrund neu einlesen, ohne Assistent
            log.info("Kartenuebersicht ist veraltet, wird neu eingelesen")
            self.hauptfenster()
            root.after(500, lambda: self.neu_einlesen(automatisch=True, text_key="index_veraltet"))
        else:
            self.assistent(1)
        threading.Thread(target=self._update_suchen, daemon=True).start()
        self._neuigkeiten_vormerken()
        root.after(300, self.pumpe)

    def farben_setzen(self):
        self.p = aussehen.Palette(self.e.get("modus", "hell"), self.e.get("akzent", "blau"))
        aussehen.anwenden(self.root, self.p)

    def _startgroesse(self):
        """Hauptfenster mittig, mittelgross (zuletzt benutzte normale Groesse, hoechstens 80 % des Bildschirms)."""
        r = self.root
        sw, sh = r.winfo_screenwidth(), r.winfo_screenheight()
        r.minsize(min(900, int(sw * .9)), min(640, int(sh * .85)))
        w, h = int(sw * .7), int(sh * .72)
        m = re.match(r"(\d+)x(\d+)", str(self.e.get("fenster") or ""))
        if m:
            w, h = int(m.group(1)), int(m.group(2))
        w = max(min(w, int(sw * .8)), min(900, int(sw * .9)))
        h = max(min(h, int(sh * .8)), min(640, int(sh * .85)))
        r.geometry("%dx%d+%d+%d" % (w, h, max(0, (sw - w) // 2), max(0, (sh - h) // 2 - 20)))

    def _groesse_merken(self):
        """Nur die Groesse im normalen Zustand merken (maximiert/minimiert zaehlt nicht)."""
        try:
            if self.root.state() == "normal":
                self.e["fenster"] = "%dx%d" % (self.root.winfo_width(), self.root.winfo_height())
        except tk.TclError:
            pass

    def zentrieren(self, d, breite=None, hoehe=None):
        """Dialog mittig ueber dem Hauptfenster (oder dem Bildschirm, wenn das Hauptfenster versteckt ist)."""
        try:
            d.update_idletasks()
            w = breite or d.winfo_reqwidth()
            h = hoehe or d.winfo_reqheight()
            sw, sh = d.winfo_screenwidth(), d.winfo_screenheight()
            if self.root.state() in ("normal", "zoomed"):
                cx = self.root.winfo_rootx() + self.root.winfo_width() // 2
                cy = self.root.winfo_rooty() + self.root.winfo_height() // 2
            else:
                cx, cy = sw // 2, sh // 2
            x = min(max(0, cx - w // 2), max(0, sw - w))
            y = min(max(0, cy - h // 2), max(0, sh - h - 40))
            d.geometry(("%dx%d" % (w, h) if (breite or hoehe) else "") + "+%d+%d" % (x, y))
        except tk.TclError:
            pass

    def dialog(self, titel, breite=None, hoehe=None):
        d = tk.Toplevel(self.root, background=self.p.bg)
        d.title(titel)
        d.transient(self.root)
        aussehen.dunkle_titelleiste(d, self.p.dunkel)
        d.after_idle(lambda: self.zentrieren(d, breite, hoehe))
        return d

    def da(self, name):
        """Das Fenster-Element self.<name>, falls es (noch) existiert, sonst None."""
        w = getattr(self, name, None)
        try:
            return w if w is not None and w.winfo_exists() else None
        except tk.TclError:
            return None

    def _index_laden(self):
        try:
            self.index = lade_index(index_pfad())
            return True
        except Exception as f:
            log.info("Kein gueltiger Index: %s", f)
            self.index = None
            return False

    def speichern(self, still=False):
        """Einstellungen speichern. still: ohne „✓ Gespeichert“ (fuer Ansichtssachen wie Sortieren, Aufklappen)."""
        self.e["farben"] = {k: v for k, v in self.farben.items() if tx.FARBEN_STANDARD.get(k) != v}
        einstellungen_speichern(self.e)
        if not still:
            self.bestaetigen(getattr(self, "gespeichert_l", None), tr("gespeichert"))

    def kofi_knopf_zeigen(self):
        """Knopf „♥ Unterstützen“ im Kopf – lässt sich in den Einstellungen ausblenden (im „?“ immer da)."""
        k = self.da("kofi_knopf")
        if not k:
            return
        if self.e.get("unterstuetzen", True):
            if not k.winfo_ismapped():
                k.pack(side="right")
        else:
            k.pack_forget()

    def bestaetigen(self, label, text, dauer=2500):
        """Kurze Rueckmeldung neben einem Knopf (z. B. 'Gespeichert'), verschwindet von selbst."""
        if not label or not label.winfo_exists():
            return
        label.configure(text="✓ " + text, foreground=self.p.ok)
        nr = getattr(label, "_nr", 0) + 1
        label._nr = nr
        self.root.after(dauer, lambda: label.winfo_exists() and getattr(label, "_nr", 0) == nr
                        and label.configure(text=""))

    def neu_aufbauen(self):
        if self.rahmen is not None:
            self.rahmen.destroy()
        self.rahmen = ttk.Frame(self.root, padding=14)
        self.rahmen.pack(fill="both", expand=True)
        return self.rahmen

    def zeigen(self):
        self.root.deiconify()
        self.root.lift()
        try:
            self.root.attributes("-topmost", True)
            self.root.after(300, lambda: self.root.attributes("-topmost", False))
        except tk.TclError:
            pass
        self.root.focus_force()
        if self.neu_ausstehend:
            self.root.after(500, self._neuigkeiten_falls_ausstehend)
        self.root.after(1500, self.update_hinweis_pruefen)

    def fenster_zu(self):
        if self.tray and self.e.get("eingerichtet"):
            self.root.withdraw()
            if not self.e.get("tray_hinweis_gezeigt"):
                self.e["tray_hinweis_gezeigt"] = True
                self.speichern()
                self.melden(tr("im_hintergrund"))
        else:
            self.beenden_wenn_frei()

    def beenden_wenn_frei(self):
        """Beenden aus dem Infobereich: nicht, solange die Karte eingelesen oder ein Update geladen wird."""
        if self.einlesen_laeuft or self.update_laeuft:
            self.zeigen()
            messagebox.showinfo(tr("noti_titel"), tr("beschaeftigt"), parent=self.root)
            return
        self.beenden()

    def beenden(self):
        try:
            self._groesse_merken()
            self.speichern()
        except Exception:
            log.warning("Einstellungen beim Beenden nicht gespeichert", exc_info=True)
        log.info("Completionist beendet")
        self._abschliessen()

    def _abschliessen(self):
        """Überwachung, Tray-Symbol, Port/Markierung und Fenster schließen (ohne zu speichern)."""
        self.stop.set()
        if self.tray:
            try:
                self.tray.stop()
            except Exception:
                log.info("Taskleistensymbol nicht beendet", exc_info=True)
        if self.instanz:
            self.instanz.schliessen()
        self.root.destroy()

    def tray_starten(self):
        if self.bild is None:
            return
        try:
            import pystray
        except Exception:
            return
        ruf = lambda f: (lambda *a: self.q.put({"typ": "ui", "f": f}))
        menue = pystray.Menu(pystray.MenuItem(lambda i: tr("tray_oeffnen"), ruf(self.zeigen), default=True),
                             pystray.MenuItem(lambda i: tr("tray_beenden"), ruf(self.beenden_wenn_frei)))
        self.tray = pystray.Icon("Completionist", self.bild, "Completionist", menue)
        try:
            alt = self.tray._on_notify          # Klick auf die Benachrichtigung holt das Fenster nach vorn

            def neu(wparam, lparam):
                if lparam == 0x0405:           # NIN_BALLOONUSERCLICK
                    self.q.put({"typ": "ui", "f": self.zeigen})
                return alt(wparam, lparam)
            self.tray._on_notify = neu
            self.tray._message_handlers = {k: (neu if v == alt else v)
                                           for k, v in getattr(self.tray, "_message_handlers", {}).items()}
        except Exception:
            log.info("Klick auf Benachrichtigung nicht verbunden (pystray)", exc_info=True)
        try:
            self.tray.run_detached()
        except Exception:
            log.exception("Taskleistensymbol")
            self.tray = None

    def melden(self, text):
        if self.tray:
            try:
                self.tray.notify(text, tr("noti_titel"))
            except Exception as f:
                log.info("Benachrichtigung nicht angezeigt: %s", f)

    def pumpe(self):
        try:
            while True:
                ev = self.q.get_nowait()
                try:
                    self.ereignis(ev)
                except Exception:
                    log.exception("Ereignis %s", ev.get("typ"))
        except queue.Empty:
            pass
        if not self.stop.is_set():
            self.root.after(250, self.pumpe)

    def ereignis(self, ev):
        typ = ev["typ"]
        if typ == "ui":
            ev["f"]()
        elif typ == "plaetze":
            self.plaetze = sorted(ev["plaetze"], key=platz_sortierung)
            if self.platz not in [p[0] for p in self.plaetze]:
                self.platz = self.plaetze[0][0] if self.plaetze else None
            self.platz_anzeige()
        elif typ in ("gespeichert", "fehler"):
            vorige = self.letzte.get(ev["platz"])
            if typ == "gespeichert" and not self.hat_neues(ev) and vorige and vorige["typ"] == "gespeichert" \
                    and self.hat_neues(vorige):
                # Pruefung ohne Neuigkeiten ueberschreibt die letzte Meldung nicht (sonst verschwindet sie,
                # wenn das Spiel kurz danach noch einmal speichert, z. B. Autosave)
                vorige["danach"] = time.strftime("%H:%M:%S")
            else:
                self.letzte[ev["platz"]] = ev
            if typ == "gespeichert" and ev["geschrieben"]:
                self.verlauf_eintragen(ev)
                # nur Ton: Windows-Meldungen zeigt Windows im Vollbild-Spiel nicht an
                if self.e.get("ton", True) and (ev["staedte"] or ev["laender"]):
                    if not ton():
                        self.root.bell()
            self.fehlt_cache.pop(ev["platz"], None)
            if ev["platz"] == self.platz or self.platz is None:
                self.platz = ev["platz"]
                self.uebersicht_aktualisieren()
        elif typ == "neu_einrichten":
            self.neu_einlesen(automatisch=True)
        elif typ == "update":
            self.update_info = ev["info"] or self.update_info
            self.veraltet = ev.get("veraltet")
            if self.waechter:
                self.waechter.schreibsperre = self.veraltet
            self.update_leiste()
        elif typ == "fehlt":
            self.fehlt_cache[ev["platz"]] = ev["daten"]
            self.fehlt_zeigen()

    def waechter_starten(self):
        if self.index is None:
            return
        if self.waechter is None:
            self.waechter = Waechter(
                lambda: [p for p, _, _ in finde_profile()], self.index, lambda: self.e, daten_ordner(),
                index_pruefen=lambda: index_passt(self.index, self.e.get("spielordner")))
        else:
            self.waechter.index = self.index
        self.waechter.schreibsperre = self.veraltet
        if self.thread is None or not self.thread.is_alive():
            self.thread = threading.Thread(target=self._schleife, daemon=True)
            self.thread.start()
        log.info("Ueberwachung gestartet (Praefix %r, Regeln %s)", self.e.get("praefix"), self.waechter.regeln())
        self.status_anzeige()

    def _schleife(self):
        while not self.stop.is_set():
            with self.lauf_sperre:                # "Alles loeschen" wartet hierauf
                if not self.pausiert and not self.einlesen_laeuft and not self.loeschen_laeuft and self.waechter:
                    try:
                        for e in self.waechter.schritt(self.sperre):
                            self.q.put(e)
                    except Exception as f:        # z. B. Profilordner nicht lesbar; einzelne Plaetze faengt schritt
                        log.exception("Ueberwachung")
                        self.q.put({"typ": "fehler", "art": "lesen", "platz": self.platz or "", "name": "",
                                    "text": str(f)})
            self.stop.wait(3)

    def regeln_geaendert(self):
        """Nach geaenderten Regeln alle Completionist-Staende neu pruefen."""
        bed = regeln_aus(self.e)["bedingungen"]
        log.info("Regeln geaendert: %s", ", ".join("%s %s" % (k, "an" if v else "aus") for k, v in bed.items()))
        self.speichern()
        if self.waechter:
            self.waechter.alles_neu_pruefen()     # ohne Sperre: das Fenster wartet nie auf die Ueberwachung
        self.fehlt_cache.clear()

    def stadt(self, s):
        return name_stadt(self.index, s) if self.index else s

    def hauptfenster(self):
        f = self.neu_aufbauen()
        self.root.title(tr("titel"))
        kopf = ttk.Frame(f)
        kopf.pack(fill="x")
        links = ttk.Frame(kopf)
        links.pack(side="left")
        ttk.Label(links, text=tr("titel"), style="Titel.TLabel").pack(anchor="w")
        ttk.Label(links, text=tr("untertitel"), style="Unter.TLabel").pack(anchor="w")
        rechts = ttk.Frame(kopf)
        rechts.pack(side="right")
        ttk.Button(rechts, text=tr("hilfe"), width=3, command=self.hilfe).pack(side="right")
        ttk.Button(rechts, text=tr("problem"), command=self.problem_melden).pack(side="right", padx=6)
        self.kofi_knopf = ttk.Button(rechts, text=tr("kofi_kurz"), command=lambda: oeffne_url(KOFI))
        self.kofi_knopf_zeigen()
        self.upd_rahmen = ttk.Frame(f)
        self.upd_rahmen.pack(fill="x")
        self.update_leiste()

        leiste = ttk.Frame(f, padding=(0, 10))
        leiste.pack(fill="x")
        ttk.Button(leiste, text=tr("spielen"), style="Gross.TButton",
                   command=lambda: oeffne_url(STEAM_SPIELEN)).pack(side="left")
        self.punkt = tk.Canvas(leiste, width=18, height=18, highlightthickness=0, background=self.p.bg)
        self.punkt.pack(side="left", padx=(16, 4))
        self.status_l = ttk.Label(leiste, text="")
        self.status_l.pack(side="left")
        self.pause_k = ttk.Button(leiste, text=tr("pause"), command=self.pause_umschalten)
        self.pause_k.pack(side="left", padx=10)
        self.platz_rahmen = ttk.Frame(leiste)
        self.platz_rahmen.pack(side="right")

        self.nb = ttk.Notebook(f)
        self.nb.pack(fill="both", expand=True)
        self.t_ueb = ttk.Frame(self.nb, padding=8)
        self.t_fehlt = ttk.Frame(self.nb, padding=8)
        self.t_prot = ttk.Frame(self.nb, padding=8)
        self.t_einst = ttk.Frame(self.nb, padding=8)
        for fr, k in ((self.t_ueb, "tab_uebersicht"), (self.t_fehlt, "tab_fehlt"), (self.t_prot, "tab_protokoll"),
                      (self.t_einst, "tab_einst")):
            self.nb.add(fr, text=tr(k))
        self.nb.bind("<<NotebookTabChanged>>", self._tab_gewechselt)
        self.uebersicht_bauen()
        self.fehlt_bauen()
        self.protokoll_bauen()
        self.einst_bauen()
        self.status_anzeige()
        self.platz_anzeige()

    def farben_ueberall(self):
        """Kategorie-Farben sofort in Letzter Pruefung, Tabelle und Was fehlt uebernehmen."""
        for k, c in self.farben.items():
            try:
                self.karte_text.tag_configure(k, foreground=c)
            except (tk.TclError, AttributeError):
                pass
        for f in (self.tabelle_zeigen, self.fehlt_laden):
            try:
                f()
            except Exception:
                log.exception("Farben neu zeichnen")

    def neu_zeichnen(self):
        """Fenster nach Aenderung von Sprache/Darstellung neu aufbauen, dabei Reiter und Scrollstelle behalten."""
        try:
            reiter = self.nb.index("current")
        except (tk.TclError, AttributeError):
            reiter = 0
        try:
            stelle = self.einst_rr.c.yview()[0]
        except (tk.TclError, AttributeError):
            stelle = 0.0
        self.hauptfenster()
        try:
            self.nb.select(reiter)
            self.root.update_idletasks()
            self.einst_rr.c.yview_moveto(stelle)
        except (tk.TclError, AttributeError):
            pass

    def _tab_gewechselt(self, _=None):
        i = self.nb.index(self.nb.select())
        if i == 1:
            self.fehlt_laden()
        elif i == 2:
            self.protokoll_zeigen()

    def status_anzeige(self):
        if not self.da("punkt"):
            return
        an = self.thread is not None and self.thread.is_alive() and not self.pausiert
        self.punkt.delete("all")
        self.reiter_sperren(self.einlesen_laeuft)
        self.pause_k.configure(text=tr("fortsetzen") if self.pausiert else tr("pause"))
        if self.einlesen_laeuft:                 # waehrend des Einlesens wird nichts aufgedeckt: deutlich zeigen
            farbe, text = self.p.fehler, tr("einlesen_status", int(self.einlesen_anteil * 100))
        elif an:
            farbe, text = self.p.ok, tr("laeuft")
        else:
            farbe, text = self.p.fehler, tr("pausiert") if self.pausiert else tr("laeuft_nicht")
        self.punkt.create_oval(3, 3, 15, 15, fill=farbe, outline="")
        self.status_l.configure(text=text)

    def pause_umschalten(self):
        self.pausiert = not self.pausiert
        log.info("Ueberwachung %s", "pausiert" if self.pausiert else "fortgesetzt")
        self.status_anzeige()

    def platz_anzeige(self):
        if not self.da("platz_rahmen"):
            return
        for w in self.platz_rahmen.winfo_children():
            w.destroy()
        if len(self.plaetze) > 1:
            ttk.Label(self.platz_rahmen, text=tr("platz")).pack(side="left")
            texte = ["%s · %s" % (p, n) for _, p, n in self.plaetze]      # Profil zuerst
            box = ttk.Combobox(self.platz_rahmen, values=texte, state="readonly", width=34)
            keys = [k for k, _, _ in self.plaetze]
            if self.platz in keys:
                box.current(keys.index(self.platz))
            box.pack(side="left", padx=4)

            def wahl(_):
                self.platz = keys[box.current()]
                self.uebersicht_aktualisieren()
                if self.nb.index(self.nb.select()) == 1:
                    self.fehlt_laden()
            box.bind("<<ComboboxSelected>>", wahl)
        self.uebersicht_aktualisieren()

    def assistent_erneut(self):
        self.pausiert = True
        self.assistent(1)

    def reiter_sperren(self, an):
        """Waehrend des Einlesens nur die Uebersicht zeigen (andere Reiter gesperrt), danach wieder frei."""
        nb = self.da("nb")
        try:
            if not nb:
                return
            if an and nb.index("current") != 0:
                nb.select(0)
            for i in range(1, nb.index("end")):
                nb.tab(i, state="disabled" if an else "normal")
        except tk.TclError:
            pass

    def fortschritt_gedrosselt(self, anteil):
        """Fortschritt hoechstens fuenfmal pro Sekunde ans Fenster melden. Sonst flutet das Einlesen die
        Warteschlange, das Fenster kommt nicht mehr zum Zeichnen und wirkt eingefroren. Die kurze Pause beim
        Melden gibt dem Fenster zusaetzlich Rechenzeit (nur dann, sonst bremst sie das Einlesen)."""
        jetzt = time.monotonic()
        if anteil < 1.0 and jetzt - getattr(self, "_fs_zuletzt", 0.0) < 0.2:
            return False
        self._fs_zuletzt = jetzt
        time.sleep(0.001)
        return True

    def einlesen_fehlgeschlagen(self, meldung):
        """Einlesen hat nicht geklappt: klar sagen und anbieten, es erneut zu versuchen oder neu einzurichten."""
        d = self.dialog(tr("fehler"))
        f = ttk.Frame(d, padding=12)
        f.pack(fill="both", expand=True)
        ttk.Label(f, text=tr("einlesen_fehlgeschlagen", meldung), wraplength=520, justify="left").pack(anchor="w")
        z = ttk.Frame(f)
        z.pack(fill="x", pady=(10, 0))
        ttk.Button(z, text=tr("schliessen"), command=d.destroy).pack(side="right")
        ttk.Button(z, text=tr("e_assistent"), command=lambda: (d.destroy(), self.assistent_erneut())).pack(
            side="right", padx=6)
        ttk.Button(z, text=tr("e_neu_einlesen"), command=lambda: (d.destroy(), self.neu_einlesen())).pack(
            side="right")

    def neu_einlesen(self, automatisch=False, text_key="neu_einrichten_laeuft"):
        if self.einlesen_laeuft:
            return
        exe = finde_extractor(self.e)
        if not exe or pruefe_spielordner(self.e.get("spielordner")) is not None:
            self.assistent(3)
            return
        self.einlesen_laeuft = True
        self.einlesen_anteil = 0.0
        self.status_anzeige()
        if automatisch:
            self.melden(tr(text_key))
            log.info("Spiel hat sich geaendert, Karte wird neu eingelesen")
        if self.da("neu_balken"):
            self.neu_balken.pack(fill="x", pady=4)
            self.neu_status.configure(text=tr(text_key) if automatisch else "")
        if self.da("kein_platz") and automatisch:
            self.kein_platz.configure(text=tr(text_key), foreground=self.p.fehler)

        def ui(anteil, info):
            self.einlesen_anteil = anteil
            self.status_anzeige()
            if self.da("neu_balken"):
                self.neu_balken["value"] = int(anteil * 1000)
                self.neu_status.configure(text=self._fortschritt_text(info))
            if automatisch and self.da("kein_platz"):
                self.kein_platz.configure(text="%s  (%d %%)" % (tr(text_key), int(anteil * 100)),
                                          foreground=self.p.fehler)

        def ok():
            self.waechter_starten()
            self.hauptfenster()

        def schlecht(m):
            self.einlesen_fehlgeschlagen(m)
            if self.da("neu_status"):
                self.neu_status.configure(text=tr("a6_fehler", m), foreground=self.p.fehler)
        self.einlesen_starten(exe, ui, ok, schlecht)

    def einlesen_starten(self, exe, fortschritt, ok, schlecht):
        """Karte im Hintergrund einlesen (Assistent und Einstellungen). Im Fenster laufen dann fortschritt(anteil,
        info) und am Ende ok() oder schlecht(Meldung); die neue Kartenuebersicht ist bei ok() schon uebernommen."""
        self.einlesen_laeuft = True

        def fs(anteil, info):
            if self.fortschritt_gedrosselt(anteil):
                self.q.put({"typ": "ui", "f": lambda: fortschritt(anteil, info)})

        def fertig(idx):
            self.index = idx
            sicht_cache_leeren()
            self.fehlt_cache.clear()
            if self.waechter:
                self.waechter.index = idx
                self.waechter.alles_neu_pruefen()
            self.einlesen_laeuft = False
            self.status_anzeige()
            ok()

        def gescheitert(meldung):
            self.einlesen_laeuft = False
            self.status_anzeige()
            schlecht(meldung)

        def arbeit():
            try:
                idx = einrichten(self.e["spielordner"], fs, exe)
                self.q.put({"typ": "ui", "f": lambda: fertig(idx)})
            except Exception as fehler:
                log.exception("Karte einlesen")
                m = fehler_text(fehler)
                self.q.put({"typ": "ui", "f": lambda: gescheitert(m)})
        threading.Thread(target=arbeit, daemon=True).start()

    def alles_loeschen(self):
        if self.loeschen_laeuft:
            return
        was = self.loeschen_ablauf()
        if not was:
            return
        # Die Ueberwachung darf danach nichts mehr anlegen: keinen neuen Durchlauf beginnen und auf einen
        # laufenden warten. Gewartet wird im Hintergrund, damit das Fenster reagiert.
        self.loeschen_laeuft = True
        ergebnis = {}

        def warten():
            frei = self.lauf_sperre.acquire(timeout=self.LOESCHEN_WARTEN)
            if frei:
                self.lauf_sperre.release()        # neue Durchlaeufe verhindert loeschen_laeuft
            ergebnis["frei"] = frei

        t = threading.Thread(target=warten, daemon=True)
        t.start()
        try:
            self.root.configure(cursor="watch")
        except tk.TclError:
            pass

        def pruefen():
            if t.is_alive():
                self.root.after(200, pruefen)
                return
            try:
                self.root.configure(cursor="")
            except tk.TclError:
                pass
            if not ergebnis.get("frei"):          # Zeit abgelaufen: abbrechen statt trotzdem loeschen
                self.loeschen_laeuft = False
                log.warning("Alles loeschen abgebrochen: Ueberwachung nach 60 s noch beschaeftigt")
                messagebox.showerror(tr("fehler"), tr("l_beschaeftigt"), parent=self.root)
                return
            self._alles_loeschen_ausfuehren(was)

        pruefen()

    def _alles_loeschen_ausfuehren(self, was):
        self.stop.set()
        log.info("Alles loeschen (%s)", was)
        alles_loeschen()
        if was == "alles":
            messagebox.showinfo(tr("l_tschuess_titel"), tr("l_tschuess_alles"), parent=self.root)
            deinst = os.path.join(os.path.dirname(os.path.abspath(sys.executable)), "unins000.exe")
            try:
                # /SILENT: du hast schon zweimal bestaetigt, und die Daten sind schon geloescht (keine zweite Frage)
                nach_beenden_starten(deinst, "/SILENT")
            except Exception:
                log.exception("Deinstallation starten")
                messagebox.showerror(tr("fehler"), tr("l_deinst_fehler"), parent=self.root)
        else:
            messagebox.showinfo(tr("l_tschuess_titel"),
                                tr("l_tschuess_zip") if ist_tragbar() else tr("l_tschuess_daten"),
                                parent=self.root)
            if ist_tragbar():
                ordner_oeffnen(os.path.dirname(os.path.abspath(sys.executable)))
        self._abschliessen()

    def _update_suchen(self):
        """Beim Start und danach einmal am Tag (mit Autostart laeuft Completionist oft wochenlang)."""
        while not self.stop.is_set():
            if self.e.get("updates", True):
                try:
                    info, mindest = pruefe_update()
                    veraltet = mindest if unter_mindestversion(mindest) else None
                    if self.waechter:
                        self.waechter.schreibsperre = veraltet
                    if veraltet:
                        log.warning("Version %s ist aelter als die Mindestversion %s: Spielstaende werden nicht "
                                    "mehr veraendert", VERSION, mindest)
                    if info:
                        log.info("Update verfuegbar: %s", info["version"])
                    if info or veraltet != self.veraltet:
                        self.q.put({"typ": "update", "info": info, "veraltet": veraltet})
                except Exception as f:
                    log.info("Update-Pruefung nicht moeglich: %s", f)
            self.stop.wait(24 * 3600)

    def update_leiste(self):
        if not self.da("upd_rahmen"):
            return
        for w in self.upd_rahmen.winfo_children():
            w.destroy()
        if self.veraltet:                            # Mindestversion: deutlich und dauerhaft, ohne „Später“
            z = tk.Frame(self.upd_rahmen, background=self.p.fehler, padx=8, pady=6)
            z.pack(fill="x", pady=(6, 0))
            mitwachsen(tk.Label(z, text=tr("upd_veraltet", VERSION, self.veraltet), background=self.p.fehler,
                                foreground="#ffffff", justify="left", font=("Segoe UI", 10, "bold")), side="left", expand=True)
            if self.update_info:
                ttk.Button(z, text=tr("upd_seite" if ist_tragbar() else "upd_jetzt"),
                           command=self.update_dialog).pack(side="right")
            else:
                ttk.Button(z, text=tr("upd_seite"), command=lambda: oeffne_url(
                    "https://github.com/%s/releases/latest" % REPO)).pack(side="right")
            return
        if not self.update_info:
            return
        z = ttk.Frame(self.upd_rahmen, padding=6, relief="groove")
        z.pack(fill="x", pady=(6, 0))
        ttk.Label(z, text=tr("upd_da", self.update_info["version"]), style="Fett.TLabel").pack(side="left")
        ttk.Button(z, text=tr("upd_seite" if ist_tragbar() else "upd_jetzt"),
                   command=self.update_dialog).pack(side="right")
        self.root.after(1500, self.update_hinweis_pruefen)
