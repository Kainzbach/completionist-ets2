# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Kleine Helfer für das Fenster."""
import datetime, locale, os
import tkinter as tk
from tkinter import ttk

from texte import texte as tx
from texte.texte import tr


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
                pass


def system_sprache():
    """'de', wenn Windows (bzw. das System) auf Deutsch eingestellt ist, sonst 'en'."""
    if os.name == "nt":
        try:
            import ctypes
            return "de" if (ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF) == 0x07 else "en"
        except Exception:
            pass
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
        pass
    return False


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
    return d.strftime("%d.%m. %H:%M") if tx.SPRACHE == "de" else d.strftime("%b %d, %H:%M")


def mitwachsen(label, **pack):
    """Packt ein Textfeld über die ganze Breite; der Zeilenumbruch folgt der Fensterbreite
    (statt fester 760 Pixel, die bei kleineren Fenstern rechts abgeschnitten wurden)."""
    label.configure(justify="left")
    label.pack(fill="x", **pack)
    label.bind("<Configure>", lambda e: label.configure(wraplength=max(150, e.width - 4)))
    return label


class Rollrahmen(ttk.Frame):
    """Rahmen mit Bildlaufleiste (senkrecht, auf Wunsch auch waagrecht)."""

    def __init__(self, eltern, quer=False, hintergrund=None, **kw):
        super().__init__(eltern, **kw)
        self.quer = quer
        self.c = tk.Canvas(self, highlightthickness=0, borderwidth=0)
        if hintergrund:
            self.c.configure(background=hintergrund)
        self.sb = ttk.Scrollbar(self, orient="vertical", command=self.c.yview)
        self.innen = tk.Frame(self.c, background=hintergrund) if hintergrund else ttk.Frame(self.c)
        self.fenster = self.c.create_window((0, 0), window=self.innen, anchor="nw")
        self.c.configure(yscrollcommand=self.sb.set)
        if quer:
            self.sbq = ttk.Scrollbar(self, orient="horizontal", command=self.c.xview)
            self.c.configure(xscrollcommand=self.sbq.set)
            self.sbq.pack(side="bottom", fill="x")
        self.sb.pack(side="right", fill="y")
        self.c.pack(side="left", fill="both", expand=True)
        self.innen.bind("<Configure>", self._groesse)
        self.c.bind("<Configure>", self._groesse)
        self.c.bind("<Enter>", lambda e: self.c.bind_all("<MouseWheel>", self._rad))
        self.c.bind("<Leave>", lambda e: self.c.unbind_all("<MouseWheel>"))

    def _groesse(self, _=None):
        breite = self.c.winfo_width()
        if self.quer:
            breite = max(breite, self.innen.winfo_reqwidth())
        self.c.itemconfigure(self.fenster, width=breite)
        self.c.configure(scrollregion=self.c.bbox("all"))

    def _rad(self, e):
        self.c.yview_scroll(int(-e.delta / 120) or (-1 if e.delta > 0 else 1), "units")


def fehler_text(fehler):
    """Verstaendliche Meldung, besonders wenn ein Virenscanner eine Datei blockiert."""
    if isinstance(fehler, PermissionError) or getattr(fehler, "errno", None) == 13:
        return tr("datei_blockiert", getattr(fehler, "filename", None) or "?")
    return str(fehler)
