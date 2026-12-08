# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Vereinfachte Flaggen (nur Farbflaechen, keine Wappen) fuer den Farbverlauf in der Laender-Spalte."""

WEISS, SCHWARZ = (255, 255, 255), (0, 0, 0)

# Arten: "h" waagerechte Streifen (optional mit Anteilen), "v" senkrechte Streifen, "n" Kreuz (nordisch),
# "s" eine Farbe, "cz" Tschechien (Dreieck links)
FLAGGEN = {
    "albania": ("s", (228, 30, 32)),
    "austria": ("h", [(200, 16, 46), WEISS, (200, 16, 46)]),
    "belgium": ("v", [SCHWARZ, (253, 218, 36), (239, 51, 64)]),
    "bosnia": ("s", (0, 35, 149)),
    "bulgaria": ("h", [WEISS, (0, 150, 110), (214, 38, 18)]),
    "croatia": ("h", [(255, 0, 0), WEISS, (23, 23, 150)]),
    "czech": ("cz", WEISS, (215, 20, 26), (17, 69, 126)),
    "denmark": ("n", (200, 16, 46), WEISS, None, 0.37),
    "estonia": ("h", [(0, 114, 206), SCHWARZ, WEISS]),
    "finland": ("n", WEISS, (0, 47, 108), None, 0.37),
    "france": ("v", [(0, 35, 149), WEISS, (237, 41, 57)]),
    "germany": ("h", [SCHWARZ, (221, 0, 0), (255, 206, 0)]),
    "greece": ("h", [(13, 94, 175), WEISS] * 4 + [(13, 94, 175)]),
    "hungary": ("h", [(206, 41, 57), WEISS, (71, 112, 80)]),
    "iceland": ("n", (2, 82, 156), WEISS, (220, 30, 53), 0.37),
    "italy": ("v", [(0, 146, 70), WEISS, (206, 43, 55)]),
    "kosovo": ("s", (36, 74, 165)),
    "latvia": ("h", [(158, 48, 57), WEISS, (158, 48, 57)], [2, 1, 2]),
    "lithuania": ("h", [(253, 185, 19), (0, 106, 68), (193, 39, 45)]),
    "luxembourg": ("h", [(237, 41, 57), WEISS, (0, 161, 222)]),
    "macedonia": ("s", (210, 16, 52)),
    "montenegro": ("s", (197, 28, 36)),
    "netherlands": ("h", [(174, 28, 40), WEISS, (33, 70, 139)]),
    "norway": ("n", (186, 12, 47), WEISS, (0, 32, 91), 0.37),
    "poland": ("h", [WEISS, (220, 20, 60)]),
    "portugal": ("v", [(0, 102, 0), (255, 0, 0)], [2, 3]),
    "romania": ("v", [(0, 43, 127), (252, 209, 22), (206, 17, 38)]),
    "russia": ("h", [WEISS, (0, 57, 166), (213, 43, 30)]),
    "serbia": ("h", [(198, 54, 60), (12, 64, 118), WEISS]),
    "slovakia": ("h", [WEISS, (11, 78, 162), (238, 28, 37)]),
    "slovenia": ("h", [WEISS, (0, 93, 164), (237, 28, 36)]),
    "spain": ("h", [(170, 21, 27), (241, 191, 0), (170, 21, 27)], [1, 2, 1]),
    "sweden": ("n", (0, 106, 167), (254, 204, 0), None, 0.37),
    "switzerland": ("s", (218, 41, 28)),
    "turkey": ("s", (227, 10, 23)),
    "uk": ("n", (1, 33, 105), WEISS, (200, 16, 46), 0.5),
}


def _streifen(farben, anteile, wert):
    anteile = anteile or [1] * len(farben)
    summe, grenze = float(sum(anteile)), 0.0
    for f, a in zip(farben, anteile):
        grenze += a / summe
        if wert < grenze:
            return f
    return farben[-1]


def farbe(land, x, y, h):
    """RGB der Flagge an Stelle x, y (Pixel) bei Hoehe h; Flagge im Seitenverhaeltnis 3:2, links angeschlagen.
    None, wenn das Land unbekannt ist."""
    fl = FLAGGEN.get(land)
    if not fl:
        return None
    art, w = fl[0], h * 1.5
    if art == "s":
        return fl[1]
    if art == "h":
        return _streifen(fl[1], fl[2] if len(fl) > 2 else None, y / h)
    if art == "v":
        return _streifen(fl[1], fl[2] if len(fl) > 2 else None, min(x / w, 0.999))
    if art == "cz":
        oben, unten, dreieck = fl[1], fl[2], fl[3]
        if x < (w / 2) * (1 - abs(y - h / 2) / (h / 2)):
            return dreieck
        return oben if y < h / 2 else unten
    grund, kreuz, innen, lage = fl[1], fl[2], fl[3], fl[4]      # "n": Kreuz
    kx, kd, ky = w * lage, h * 0.26, h / 2
    if innen and (abs(x - kx) < kd / 4 or abs(y - ky) < kd / 4):
        return innen
    return kreuz if (abs(x - kx) < kd / 2 or abs(y - ky) < kd / 2) else grund


def verlauf(land, breite, hoehe, grund, auslauf=62, staerke=0.85):
    """Zeilen fuer tk.PhotoImage.put: Flagge links kraeftig, laeuft bis 'auslauf' Pixel in 'grund' aus."""
    gr = tuple(int(grund[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(grund, str) else grund
    zeilen = []
    for y in range(hoehe):
        z = []
        for x in range(breite):
            t = max(0.0, 1 - x / float(auslauf))
            a = staerke * t ** 1.3
            f = farbe(land, x, y, hoehe) if a > 0 else None
            c = gr if f is None else tuple(round(g + (v - g) * a) for g, v in zip(gr, f))
            z.append("#%02x%02x%02x" % c)
        zeilen.append("{" + " ".join(z) + "}")
    return " ".join(zeilen)
