# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Kleine Helfer für das Fenster."""
import datetime, locale, logging, os
import tkinter as tk
from tkinter import ttk

from texte import texte as tx
from texte.texte import tr

log = logging.getLogger("completionist")


def dpi_scharf():
    if os.name == "nt":
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            try:
                import ctypes
                ctypes.windll.user32.SetProcessDPIAware()
            except Exception:
                log.info("Hohe Bildschirmaufloesung (DPI) nicht gesetzt", exc_info=True)


def system_sprache():
    """'de', wenn Windows (bzw. das System) auf Deutsch eingestellt ist, sonst 'en'."""
    if os.name == "nt":
        try:
            import ctypes
            return "de" if (ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF) == 0x07 else "en"
        except Exception:
            log.info("Systemsprache nicht lesbar", exc_info=True)
    try:
        name = locale.getlocale()[0] or os.environ.get("LANG", "")
    except ValueError:
        name = os.environ.get("LANG", "")
    return "de" if name.lower().startswith(("de", "german")) else "en"


def symbol_bild(groesse=64):
    """Programmsymbol (Kartennadel mit Haken), mit Pillow gezeichnet. None ohne Pillow."""
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return None
    g = groesse
    im = Image.new("RGBA", (g, g), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((g * .14, g * .04, g * .86, g * .76), fill=(21, 101, 192, 255))
    d.polygon([(g * .27, g * .58), (g * .73, g * .58), (g * .5, g * .97)], fill=(21, 101, 192, 255))
    w = max(2, int(g * .09))
    d.line([(g * .32, g * .40), (g * .45, g * .53), (g * .69, g * .26)], fill=(255, 255, 255, 255), width=w)
    return im


def ton():
    try:
        if os.name == "nt":
            import winsound
            winsound.PlaySound("SystemAsterisk", winsound.SND_ALIAS | winsound.SND_ASYNC)
            return True
    except Exception:
        log.info("Ton nicht abgespielt", exc_info=True)
    return False


MONATE_EN = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def zeit_text(zeit):
    """'2026-12-02 14:32:10' -> 'Heute 14:32' / 'Gestern 09:10' / '30.11. 18:00'."""
    try:
        d = datetime.datetime.strptime(zeit[:19], "%Y-%m-%d %H:%M:%S")
    except (ValueError, TypeError):
        return zeit or ""
    heute = datetime.date.today()
    if d.date() == heute:
        return "%s %s" % (tr("heute"), d.strftime("%H:%M"))
    if d.date() == heute - datetime.timedelta(days=1):
        return "%s %s" % (tr("gestern"), d.strftime("%H:%M"))
    if tx.SPRACHE == "de":
        return d.strftime("%d.%m. %H:%M")
    return "%s %d, %s" % (MONATE_EN[d.month - 1], d.day, d.strftime("%H:%M"))   # unabhaengig von der Windows-Sprache


def mitwachsen(label, **pack):
    """Packt ein Textfeld über die ganze Breite; der Zeilenumbruch folgt der Fensterbreite
    (statt fester 760 Pixel, die bei kleineren Fenstern rechts abgeschnitten wurden)."""
    label.configure(justify="left")
    label.pack(fill="x", **pack)
    label.bind("<Configure>", lambda e: label.configure(wraplength=max(150, e.width - 4)))
    return label


class Rollrahmen(ttk.Frame):
    """Rahmen mit senkrechter Bildlaufleiste."""

    def __init__(self, eltern, hintergrund=None, **kw):
        super().__init__(eltern, **kw)
        self.c = tk.Canvas(self, highlightthickness=0, borderwidth=0)
        if hintergrund:
            self.c.configure(background=hintergrund)
        self.sb = ttk.Scrollbar(self, orient="vertical", command=self.c.yview)
        self.innen = tk.Frame(self.c, background=hintergrund) if hintergrund else ttk.Frame(self.c)
        self.fenster = self.c.create_window((0, 0), window=self.innen, anchor="nw")
        self.c.configure(yscrollcommand=self.sb.set)
        self.sb.pack(side="right", fill="y")
        self.c.pack(side="left", fill="both", expand=True)
        self.innen.bind("<Configure>", self._groesse)
        self.c.bind("<Configure>", self._groesse)
        self.c.bind("<Enter>", self._rad_an)
        self.c.bind("<Leave>", self._rad_aus)

    RAD = ("<MouseWheel>", "<Button-4>", "<Button-5>")       # Windows/macOS; Linux meldet Button-4/5

    def _rad_an(self, _=None):
        for r in self.RAD:
            self.c.bind_all(r, self._rad)

    def _rad_aus(self, _=None):
        for r in self.RAD:
            self.c.unbind_all(r)

    def _groesse(self, _=None):
        self.c.itemconfigure(self.fenster, width=self.c.winfo_width())
        self.c.configure(scrollregion=self.c.bbox("all"))

    def _rad(self, e):
        if getattr(e, "num", None) in (4, 5):
            self.c.yview_scroll(-1 if e.num == 4 else 1, "units")
        else:
            self.c.yview_scroll(int(-e.delta / 120) or (-1 if e.delta > 0 else 1), "units")


class Zeichentabelle(Rollrahmen):
    """Bildlaufrahmen, dessen Inhalt direkt auf die Zeichenflaeche self.c gemalt wird. Elemente mit der Marke
    "breit" reichen ueber die ganze Breite, solche mit "rechts" ruecken mit, wenn das Fenster breiter wird."""

    def __init__(self, eltern, hintergrund=None, **kw):
        super().__init__(eltern, hintergrund, **kw)
        self.c.delete(self.fenster)
        self.innen.destroy()
        self.sbq = ttk.Scrollbar(self, orient="horizontal", command=self.c.xview)
        self.c.configure(xscrollcommand=self.sbq.set)
        self.sbq.pack(side="bottom", fill="x", before=self.sb)
        self.breite = self.hoehe = self.extra = 0

    def leeren(self):
        self.c.delete("all")
        for w in self.c.winfo_children():
            w.destroy()

    def fertig(self, breite, hoehe):
        """Nach dem Malen: Grundbreite und Hoehe merken und an das Fenster anpassen."""
        self.breite, self.hoehe, self.extra = breite, hoehe, 0
        self._groesse()

    def _groesse(self, _=None):
        extra = max(0, self.c.winfo_width() - 1 - self.breite) if self.breite else 0
        if extra != self.extra:
            self.c.move("rechts", extra - self.extra, 0)
            for o in self.c.find_withtag("breit"):
                x0, y0, _x1, y1 = self.c.coords(o)
                self.c.coords(o, x0, y0, self.breite + extra, y1)
            self.extra = extra
        self.c.configure(scrollregion=(0, 0, self.breite + extra + 1, self.hoehe + 1))


def fehler_text(fehler):
    """Verstaendliche Meldung, besonders wenn ein Virenscanner eine Datei blockiert."""
    if isinstance(fehler, PermissionError) or getattr(fehler, "errno", None) == 13:
        return tr("datei_blockiert", getattr(fehler, "filename", None) or "?")
    return str(fehler)
