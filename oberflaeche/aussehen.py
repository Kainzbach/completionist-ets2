# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Farben und Aussehen: Hell oder Dunkel, dazu eine Akzentfarbe."""
import logging, os
import tkinter as tk
from tkinter import ttk

log = logging.getLogger("completionist")

MODI = ("hell", "dunkel")
AKZENTE = ("rot", "orange", "gelb", "lime", "gruen", "tuerkis", "blau", "indigo", "lila", "pink", "grau")
# Farbkreis, Grau am Ende. Voreinstellung: Blau.

# Akzent: (Farbe hell, Farbe dunkel)
AKZENT_FARBEN = {
    "gruen": ("#3b7d23", "#7cc152"),
    "blau": ("#1f6fd1", "#5aa2f2"),
    "lila": ("#6a4bc4", "#a693f0"),
    "rot": ("#b8322f", "#ee7a77"),
    "orange": ("#c25a00", "#f39a4c"),
    "tuerkis": ("#00796f", "#4fd1c5"),
    "pink": ("#c2185b", "#f48fb1"),
    "gelb": ("#8a6d00", "#f2c94c"),
    "lime": ("#4f7a00", "#b6e04a"),
    "indigo": ("#3a3fb0", "#8a90ff"),
    "grau": ("#55595f", "#b4b7bc"),
}

BASIS = {
    "hell": {"bg": "#f4f4f2", "karte": "#ffffff", "feld": "#ffffff", "linie": "#d9d8d2", "text": "#1f1f1d",
             "text2": "#66655f", "zebra": "#ebeae5", "spur": "#e1e0da", "knopf": "#ffffff", "knopf_hover": "#ecebe6",
             "auswahl": "#dbe6f5"},
    "dunkel": {"bg": "#1b1c1e", "karte": "#232428", "feld": "#2a2b30", "linie": "#3f4046", "text": "#ececea",
               "text2": "#a09f99", "zebra": "#2f3036", "spur": "#45464d", "knopf": "#2c2d32",
               "knopf_hover": "#383940", "auswahl": "#34415a"},
}


def windows_dunkel():
    """True, wenn Windows auf dunkle Apps eingestellt ist."""
    if os.name != "nt":
        return False
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                            r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize") as k:
            return winreg.QueryValueEx(k, "AppsUseLightTheme")[0] == 0
    except OSError:
        return False


def mischen(a, b, anteil):
    a = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * anteil) for x, y in zip(a, b))


class Palette:
    def __init__(self, modus="hell", akzent="blau"):
        self.dunkel = modus == "dunkel"
        b = dict(BASIS["dunkel" if self.dunkel else "hell"])
        akz = AKZENT_FARBEN.get(akzent, AKZENT_FARBEN["blau"])[1 if self.dunkel else 0]
        self.akzent = akz
        for k, anteil in (("bg", .07), ("karte", .04), ("zebra", .09), ("linie", .14), ("feld", .03)):
            b[k] = mischen(b[k], akz, anteil)                # leichter Farbton der Akzentfarbe im Hintergrund
        b["auswahl"] = mischen(b["karte"], akz, .30)
        b["ok"] = "#7cc152" if self.dunkel else "#2e7d32"
        b["fehler"] = "#ff7b72" if self.dunkel else "#c62828"
        b["warte"] = "#e0b25a" if self.dunkel else "#8a5a00"
        self.__dict__.update(b)
        # Text auf Akzentflaechen: je nach Helligkeit der Akzentfarbe schwarz oder weiss
        r, g, bl = (int(akz[i:i + 2], 16) / 255 for i in (1, 3, 5))
        self.akzent_text = "#111214" if (0.299 * r + 0.587 * g + 0.114 * bl) > 0.55 else "#ffffff"


def dunkle_titelleiste(fenster, dunkel):
    """Titelleiste unter Windows 10/11 passend einfaerben (ohne Wirkung auf anderen Systemen)."""
    if os.name != "nt":
        return
    try:
        import ctypes
        fenster.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(fenster.winfo_id())
        wert = ctypes.c_int(1 if dunkel else 0)
        for attr in (20, 19):                          # DWMWA_USE_IMMERSIVE_DARK_MODE (neu, alt)
            if ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, attr, ctypes.byref(wert),
                                                          ctypes.sizeof(wert)) == 0:
                break
    except Exception:
        log.info("Dunkle Titelleiste nicht gesetzt", exc_info=True)

# ------------------------------------------------------------ Haekchen
# Das clam-Thema zeichnet ein angehaktes Kaestchen als Kreuz (sieht aus wie "aus"). Deshalb eigene Bilder:
# leeres Kaestchen und gefuelltes Kaestchen mit Haken, passend zu Modus und Akzentfarbe.
_HAKEN = {}


def _abstand_strecke(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return ((px - ax - t * dx) ** 2 + (py - ay - t * dy) ** 2) ** .5


def _kaestchen_zeichnen(bild, n, rand, fuell, haken):
    """Zeichnet ein Kaestchen n x n Pixel; haken=None ohne Haken. Ecken ausserhalb bleiben durchsichtig."""
    r = n * .18                                      # Eckenradius
    zeilen, durchsichtig = [], []
    for y in range(n):
        zeile = []
        for x in range(n):
            cx, cy = x + .5, y + .5
            # Abstand zum Rand des abgerundeten Rechtecks (negativ = innen)
            qx, qy = abs(cx - n / 2) - (n / 2 - r), abs(cy - n / 2) - (n / 2 - r)
            d = (max(qx, 0) ** 2 + max(qy, 0) ** 2) ** .5 + min(max(qx, qy), 0) - r
            if d > -.5 + .5:                         # ausserhalb
                durchsichtig.append((x, y))
                zeile.append(fuell)
                continue
            innen = max(0.0, min(1.0, -d - .6))      # 0 = Randlinie, 1 = Innenflaeche
            farbe = mischen(rand, fuell, innen)
            if haken:
                w = n * .13
                dd = min(_abstand_strecke(cx, cy, n * .24, n * .52, n * .42, n * .70),
                         _abstand_strecke(cx, cy, n * .42, n * .70, n * .77, n * .30))
                deckung = max(0.0, min(1.0, w / 2 + .5 - dd))
                if deckung:
                    farbe = mischen(farbe, haken, deckung)
            zeile.append(farbe)
        zeilen.append("{" + " ".join(zeile) + "}")
    bild.blank()
    bild.put(" ".join(zeilen))
    for x, y in durchsichtig:
        bild.tk.call(bild.name, "transparency", "set", x, y, 1)


def _kreis_zeichnen(bild, n, rand, fuell, punkt):
    """Rundes Auswahlfeld n x n; punkt=None ohne Punkt in der Mitte."""
    zeilen, durchsichtig = [], []
    r = n / 2 - .5
    for y in range(n):
        zeile = []
        for x in range(n):
            d = ((x + .5 - n / 2) ** 2 + (y + .5 - n / 2) ** 2) ** .5
            if d > r + .5:
                durchsichtig.append((x, y))
                zeile.append(fuell)
                continue
            farbe = mischen(rand, fuell, max(0.0, min(1.0, (r - d) - .6)))
            if punkt:
                farbe = mischen(farbe, punkt, max(0.0, min(1.0, n * .2 + .5 - d)))
            zeile.append(farbe)
        zeilen.append("{" + " ".join(zeile) + "}")
    bild.blank()
    bild.put(" ".join(zeilen))
    for x, y in durchsichtig:
        bild.tk.call(bild.name, "transparency", "set", x, y, 1)


def _haekchen(root, st, p):
    try:
        skala = float(root.tk.call("tk", "scaling"))
    except Exception:
        skala = 1.333
    n = max(13, round(10 * skala))
    neu = _HAKEN.get("_root") is not root           # neues Fenster/Interpreter: Bilder und Element neu anlegen
    if neu:
        _HAKEN.clear()
        _HAKEN["_root"] = root
        for k in ("aus", "an", "aus_hover", "an_hover", "aus_grau", "an_grau",
                  "r_aus", "r_an", "r_aus_hover", "r_an_hover"):
            _HAKEN[k] = tk.PhotoImage(master=root, width=n, height=n)
    rand = mischen(p.text2, p.feld, .25)
    hover = mischen(p.akzent, p.feld, .1)
    _kaestchen_zeichnen(_HAKEN["aus"], n, rand, p.feld, None)
    _kaestchen_zeichnen(_HAKEN["aus_hover"], n, p.akzent, p.feld, None)
    _kaestchen_zeichnen(_HAKEN["an"], n, p.akzent, p.akzent, p.akzent_text)
    _kaestchen_zeichnen(_HAKEN["an_hover"], n, hover, hover, p.akzent_text)
    grau = mischen(p.text2, p.bg, .5)
    _kaestchen_zeichnen(_HAKEN["aus_grau"], n, grau, p.bg, None)
    _kaestchen_zeichnen(_HAKEN["an_grau"], n, grau, grau, p.bg)
    _kreis_zeichnen(_HAKEN["r_aus"], n, rand, p.feld, None)
    _kreis_zeichnen(_HAKEN["r_aus_hover"], n, p.akzent, p.feld, None)
    _kreis_zeichnen(_HAKEN["r_an"], n, p.akzent, p.akzent, p.akzent_text)
    _kreis_zeichnen(_HAKEN["r_an_hover"], n, hover, hover, p.akzent_text)
    if neu:
        st.element_create("Kreis.indicator", "image", _HAKEN["r_aus"],
                          ("active", "selected", _HAKEN["r_an_hover"]), ("active", _HAKEN["r_aus_hover"]),
                          ("selected", _HAKEN["r_an"]), width=n + round(n * .5), sticky="w")
        st.element_create("Haken.indicator", "image", _HAKEN["aus"],
                          ("disabled", "selected", _HAKEN["an_grau"]), ("disabled", _HAKEN["aus_grau"]),
                          ("active", "selected", _HAKEN["an_hover"]), ("active", _HAKEN["aus_hover"]),
                          ("selected", _HAKEN["an"]), width=n + round(n * .5), sticky="w")
    st.layout("TRadiobutton", [("Radiobutton.padding", {"sticky": "nswe", "children": [
        ("Kreis.indicator", {"side": "left", "sticky": ""}),
        ("Radiobutton.focus", {"side": "left", "sticky": "w", "children": [
            ("Radiobutton.label", {"sticky": "nswe"})]})]})])
    st.layout("TCheckbutton", [("Checkbutton.padding", {"sticky": "nswe", "children": [
        ("Haken.indicator", {"side": "left", "sticky": ""}),
        ("Checkbutton.focus", {"side": "left", "sticky": "w", "children": [
            ("Checkbutton.label", {"sticky": "nswe"})]})]})])


def anwenden(root, p):
    """Setzt alle ttk-Stile und Standardfarben der tk-Bausteine."""
    st = ttk.Style(root)
    st.theme_use("clam")
    schrift = ("Segoe UI", 10)
    st.configure(".", background=p.bg, foreground=p.text, fieldbackground=p.feld, bordercolor=p.linie,
                 lightcolor=p.bg, darkcolor=p.bg, troughcolor=p.spur, focuscolor=p.akzent,
                 selectbackground=p.auswahl, selectforeground=p.text, insertcolor=p.text, font=schrift)
    st.map(".", foreground=[("disabled", p.text2)])
    st.configure("TFrame", background=p.bg)
    st.configure("Karte.TFrame", background=p.karte)
    st.configure("TLabel", background=p.bg, foreground=p.text)
    st.configure("Karte.TLabel", background=p.karte, foreground=p.text)
    st.configure("Titel.TLabel", font=("Segoe UI", 16, "bold"), foreground=p.text)
    st.configure("Unter.TLabel", font=("Segoe UI", 10, "italic"), foreground=p.text2)
    st.configure("Klein.TLabel", foreground=p.text2)
    st.configure("Fett.TLabel", font=("Segoe UI", 10, "bold"))
    st.configure("Akzent.TLabel", foreground=p.akzent)
    st.configure("TButton", background=p.knopf, foreground=p.text, bordercolor=p.linie, lightcolor=p.knopf,
                 darkcolor=p.knopf, padding=(10, 4), focusthickness=1)
    st.map("TButton", background=[("pressed", p.auswahl), ("active", p.knopf_hover), ("disabled", p.bg)],
           bordercolor=[("focus", p.akzent), ("active", p.akzent)])
    st.configure("Gross.TButton", font=("Segoe UI", 12, "bold"), padding=(18, 8), background=p.akzent,
                 foreground=p.akzent_text, lightcolor=p.akzent, darkcolor=p.akzent, bordercolor=p.akzent)
    st.map("Gross.TButton", background=[("active", mischen(p.akzent, p.karte, .15))])
    st.configure("TCheckbutton", background=p.bg, foreground=p.text, indicatorbackground=p.feld,
                 indicatorforeground=p.akzent, indicatorcolor=p.feld)
    st.map("TCheckbutton", indicatorcolor=[("selected", p.akzent)], background=[("active", p.bg)])
    try:
        _haekchen(root, st, p)
    except Exception:                                # im Zweifel bleibt die normale Darstellung
        log.warning("Eigene Haekchen nicht gezeichnet, Standarddarstellung", exc_info=True)
    st.configure("TRadiobutton", background=p.bg, foreground=p.text, indicatorcolor=p.feld)
    st.map("TRadiobutton", indicatorcolor=[("selected", p.akzent)], background=[("active", p.bg)])
    st.configure("TEntry", fieldbackground=p.feld, foreground=p.text, bordercolor=p.linie,
                 lightcolor=p.feld, darkcolor=p.feld)
    st.configure("TCombobox", fieldbackground=p.feld, background=p.knopf, foreground=p.text, arrowcolor=p.text,
                 bordercolor=p.linie, lightcolor=p.feld, darkcolor=p.feld)
    st.map("TCombobox", fieldbackground=[("readonly", p.feld)], foreground=[("readonly", p.text)],
           selectbackground=[("readonly", p.feld)], selectforeground=[("readonly", p.text)])
    st.configure("TNotebook", background=p.bg, bordercolor=p.linie, lightcolor=p.bg, darkcolor=p.bg,
                 tabmargins=(0, 4, 0, 0))
    st.configure("TNotebook.Tab", background=p.bg, foreground=p.text2, bordercolor=p.linie, lightcolor=p.bg,
                 darkcolor=p.bg, padding=(12, 5))
    st.map("TNotebook.Tab", background=[("selected", p.karte)], foreground=[("selected", p.akzent)],
           lightcolor=[("selected", p.akzent)], expand=[("selected", (0, 2, 0, 0))])
    st.configure("TLabelframe", background=p.bg, bordercolor=p.linie, lightcolor=p.bg, darkcolor=p.bg)
    st.configure("TLabelframe.Label", background=p.bg, foreground=p.akzent, font=("Segoe UI", 10, "bold"))
    st.configure("TSeparator", background=p.linie)
    st.configure("TProgressbar", background=p.akzent, troughcolor=p.spur, bordercolor=p.linie,
                 lightcolor=p.akzent, darkcolor=p.akzent)
    for o in ("Vertical", "Horizontal"):
        st.configure("%s.TScrollbar" % o, background=p.knopf, troughcolor=p.bg, bordercolor=p.bg,
                     arrowcolor=p.text2, lightcolor=p.knopf, darkcolor=p.knopf, gripcount=0)
        st.map("%s.TScrollbar" % o, background=[("active", p.knopf_hover)])
    st.configure("Treeview", background=p.karte, fieldbackground=p.karte, foreground=p.text, bordercolor=p.linie,
                 rowheight=24)
    st.map("Treeview", background=[("selected", p.auswahl)], foreground=[("selected", p.text)])
    root.configure(background=p.bg)
    for k, v in (("*Text.background", p.karte), ("*Text.foreground", p.text), ("*Text.insertBackground", p.text),
                 ("*Text.selectBackground", p.auswahl), ("*Listbox.background", p.feld),
                 ("*Listbox.foreground", p.text), ("*Listbox.selectBackground", p.auswahl),
                 ("*Listbox.selectForeground", p.text), ("*Canvas.background", p.bg),
                 ("*Toplevel.background", p.bg), ("*TCombobox*Listbox.background", p.feld),
                 ("*TCombobox*Listbox.foreground", p.text), ("*TCombobox*Listbox.selectBackground", p.auswahl),
                 ("*TCombobox*Listbox.selectForeground", p.text)):
        root.option_add(k, v)
    dunkle_titelleiste(root, p.dunkel)
