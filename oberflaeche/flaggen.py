# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Vereinfachte Flaggen fuer den Farbverlauf in der Laender-Spalte.
Ziel: in Zeilenhoehe erkennbar und nicht verwechselbar. Wappen sind deshalb stark vereinfacht
(Schachbrett, Schild, Halbmond, Sonne ...), nur dort, wo sie zwei sonst gleiche Flaggen unterscheiden."""

WEISS, SCHWARZ = (255, 255, 255), (0, 0, 0)

# Arten: "h" waagerechte Streifen (optional mit Anteilen), "v" senkrechte Streifen, "n" Kreuz (nordisch),
# "s" eine Farbe, "cz" Tschechien (Dreieck links), "uk" Union Jack, "ch" Schweiz (Kreuz), "ba" Bosnien
FLAGGEN = {
    "albania": ("s", (228, 30, 32)),            # + schwarzer Doppeladler (EMBLEME)
    "austria": ("h", [(200, 16, 46), WEISS, (200, 16, 46)]),
    "belgium": ("v", [SCHWARZ, (253, 218, 36), (239, 51, 64)]),
    "bosnia": ("ba", (0, 35, 149), (254, 203, 0)),
    "bulgaria": ("h", [WEISS, (0, 150, 110), (214, 38, 18)]),
    "croatia": ("h", [(255, 0, 0), WEISS, (23, 23, 150)]),          # + Schachbrett
    "czech": ("cz", WEISS, (215, 20, 26), (17, 69, 126)),
    "denmark": ("n", (200, 16, 46), WEISS, None, 0.37),
    "estonia": ("h", [(0, 114, 206), SCHWARZ, WEISS]),
    "finland": ("n", WEISS, (0, 47, 108), None, 0.37),
    "france": ("v", [(0, 35, 149), WEISS, (237, 41, 57)]),
    "germany": ("h", [SCHWARZ, (221, 0, 0), (255, 206, 0)]),
    "greece": ("h", [(13, 94, 175), WEISS] * 4 + [(13, 94, 175)]),  # + Feld mit Kreuz oben links
    "hungary": ("h", [(206, 41, 57), WEISS, (71, 112, 80)]),
    "iceland": ("n", (2, 82, 156), WEISS, (220, 30, 53), 0.37),
    "italy": ("v", [(0, 146, 70), WEISS, (206, 43, 55)]),
    "kosovo": ("s", (36, 74, 165)),             # + Landkarte und Sterne
    "latvia": ("h", [(158, 48, 57), WEISS, (158, 48, 57)], [2, 1, 2]),
    "lithuania": ("h", [(253, 185, 19), (0, 106, 68), (193, 39, 45)]),
    "luxembourg": ("h", [(237, 41, 57), WEISS, (0, 161, 222)]),     # Blau heller als Niederlande
    "macedonia": ("s", (210, 16, 52)),          # + gelbe Sonne
    "montenegro": ("s", (197, 28, 36)),         # + goldener Rand und Wappen
    "netherlands": ("h", [(174, 28, 40), WEISS, (33, 70, 139)]),
    "norway": ("n", (186, 12, 47), WEISS, (0, 32, 91), 0.37),
    "poland": ("h", [WEISS, (220, 20, 60)]),
    "portugal": ("v", [(0, 102, 0), (255, 0, 0)], [2, 3]),          # + Wappen auf der Grenze
    "romania": ("v", [(0, 43, 127), (252, 209, 22), (206, 17, 38)]),
    "russia": ("h", [WEISS, (0, 57, 166), (213, 43, 30)]),
    "serbia": ("h", [(198, 54, 60), (12, 64, 118), WEISS]),         # + rotes Schild
    "slovakia": ("h", [WEISS, (11, 78, 162), (238, 28, 37)]),       # + Schild mit Doppelkreuz
    "slovenia": ("h", [WEISS, (0, 93, 164), (237, 28, 36)]),        # + blaues Schild oben links
    "spain": ("h", [(170, 21, 27), (241, 191, 0), (170, 21, 27)], [1, 2, 1]),
    "sweden": ("n", (0, 106, 167), (254, 204, 0), None, 0.37),
    "switzerland": ("ch", (218, 41, 28), WEISS),
    "turkey": ("s", (227, 10, 23)),             # + Halbmond und Stern
    "uk": ("uk", (1, 33, 105), WEISS, (200, 16, 46)),
}


def _streifen(farben, anteile, wert):
    anteile = anteile or [1] * len(farben)
    summe, grenze = float(sum(anteile)), 0.0
    for f, a in zip(farben, anteile):
        grenze += a / summe
        if wert < grenze:
            return f
    return farben[-1]


def farbe(land, x, y, h, w=None):
    """RGB der Flagge an Stelle x, y (Pixel) bei Hoehe h und Breite w (Standard 3:2), links angeschlagen.
    None, wenn das Land unbekannt ist."""
    fl = FLAGGEN.get(land)
    if not fl:
        return None
    w = w or h * 1.5
    e = EMBLEME.get(land)
    if e:
        c = e(x, y, w, h)
        if c is not None:
            return c
    return _grund(fl, x, y, w, h)


def _grund(fl, x, y, w, h):
    art = fl[0]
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
    if art == "uk":
        return _union_jack(fl[1], fl[2], fl[3], x, y, w, h)
    if art == "ch":                                             # quadratische Flagge: Kreuz in der Mitte
        rot, weiss = fl[1], fl[2]
        mx, my, a, d = w / 2, h / 2, h * 0.31, h * 0.1
        if (abs(x - mx) < d and abs(y - my) < a) or (abs(y - my) < d and abs(x - mx) < a):
            return weiss
        return rot
    if art == "ba":   # gelbes Dreieck, Sterne an der langen Seite: vereinfacht 7 ganze (echt: 7 ganze + 2 angeschnittene)
        blau, gelb = fl[1], fl[2]
        rechts = w * 0.73
        links = w * 0.27 + (y / h) * (rechts - w * 0.27)
        if links <= x <= rechts:
            return gelb
        for i in range(7):
            t = (i + 0.5) / 7
            sx, sy = w * 0.27 + t * (rechts - w * 0.27) - h * 0.13, t * h
            if abs(x - sx) + abs(y - sy) < h * 0.055:
                return WEISS
        return blau
    grund, kreuz, innen, lage = fl[1], fl[2], fl[3], fl[4]      # "n": Kreuz
    kx, kd, ky = w * lage, h * 0.26, h / 2
    if innen and (abs(x - kx) < kd / 4 or abs(y - ky) < kd / 4):
        return innen
    return kreuz if (abs(x - kx) < kd / 2 or abs(y - ky) < kd / 2) else grund


def _in_schild(x, y, cx, top, sw, sh):
    """Schildform: oben gerade, unten rund zugespitzt. cx Mitte, top oberer Rand, sw Breite, sh Hoehe."""
    if y < top or y > top + sh or abs(x - cx) > sw / 2:
        return False
    unten = top + sh * 0.55
    if y <= unten:
        return True
    # untere Haelfte: Halbellipse bis zur Spitze
    r = (y - unten) / (sh * 0.45)
    return abs(x - cx) <= (sw / 2) * (1 - r * r) ** 0.5


def _kroatien(x, y, w, h):
    cx, top, sw, sh = w / 2, h * 0.2, h * 0.5, h * 0.62
    if not _in_schild(x, y, cx, top - 1, sw + 2, sh + 2):
        return None
    if not _in_schild(x, y, cx, top, sw, sh):
        return WEISS                                            # weisser Rand, hebt das Schild vom Rot ab
    n = 4                                                       # 4x4 Felder, im Schild rot-weiss
    i = int((x - (cx - sw / 2)) / (sw / n))
    j = int((y - top) / (sw / n))
    return (255, 0, 0) if (i + j) % 2 == 0 else WEISS


def _slowakei(x, y, w, h):
    cx, top, sw, sh = w * 0.36, h * 0.18, h * 0.5, h * 0.66
    if not _in_schild(x, y, cx, top, sw + 2, sh + 2) :
        return None
    if not _in_schild(x, y, cx, top + 1, sw, sh):
        return WEISS                                            # weisser Rand
    if y > top + sh * 0.68:
        return (11, 78, 162)                                    # blaue Berge unten
    rx, ry = abs(x - cx), y - top
    if rx < sw * 0.08 and sh * 0.1 < ry < sh * 0.68:            # senkrechter Balken
        return WEISS
    if rx < sw * 0.32 and (abs(ry - sh * 0.24) < sh * 0.05 or abs(ry - sh * 0.42) < sh * 0.05):
        return WEISS                                            # zwei Querbalken
    return (238, 28, 37)


def _slowenien(x, y, w, h):
    cx, top, sw, sh = w * 0.32, h * 0.1, h * 0.34, h * 0.42
    if not _in_schild(x, y, cx, top, sw + 2, sh + 2):
        return None
    if not _in_schild(x, y, cx, top + 1, sw, sh):
        return (237, 28, 36)                                    # roter Rand
    ry = (y - top) / sh
    if ry > 0.4 and abs(x - cx) < (ry - 0.4) * sw * 0.9:        # weisser Berg
        return WEISS
    return (0, 93, 164)


def _serbien(x, y, w, h):
    """Rotes Schild mit weissem Doppeladler, goldene Krone und goldener Rand (hebt es vom roten Streifen ab)."""
    cx, top, sw, sh = w * 0.33, h * 0.2, h * 0.5, h * 0.66
    gold = (212, 175, 55)
    if abs(x - cx) < sw * 0.32 and top - h * 0.1 < y < top:      # Krone
        return gold
    if not _in_schild(x, y, cx, top - 1, sw + 2, sh + 2):
        return None
    if not _in_schild(x, y, cx, top, sw, sh):
        return gold
    adler = _adler(x - (cx - w / 2), y - (top + sh * 0.45 - h * 0.5), w, h, WEISS, 0.55)
    return adler if adler else (198, 54, 60)


def _tuerkei(x, y, w, h):
    mx, my, r = w * 0.38, h / 2, h * 0.27
    d1 = ((x - mx) ** 2 + (y - my) ** 2) ** 0.5
    d2 = ((x - (mx + r * 0.27)) ** 2 + (y - my) ** 2) ** 0.5
    if d1 < r and d2 > r * 0.8:                                 # Halbmond
        return WEISS
    sx, sy, sr = mx + r * 1.15, my, h * 0.1                     # Stern als kleine Raute
    if abs(x - sx) + abs(y - sy) < sr:
        return WEISS
    return None


def _mazedonien(x, y, w, h):
    import math
    mx, my = w / 2, h / 2
    dx, dy = x - mx, y - my
    d = (dx * dx + dy * dy) ** 0.5
    if d < h * 0.16:
        return (255, 230, 0)
    a = math.atan2(dy, dx)
    if d < h * 0.8 and math.cos(8 * a) > 0.75:                  # 8 Strahlen
        return (255, 230, 0)
    return None


def _adler(x, y, w, h, farbe, groesse=1.0):
    """Doppeladler als einfacher Umriss (Albanien schwarz, Montenegro gold)."""
    s = h / 37.0 * groesse
    dx, dy = abs(x - w / 2), (y - h * 0.5) / s
    dx /= s
    if dx < 2.6 and -7 < dy < 8:                                # Koerper
        return farbe
    if 1.5 < dx < 12.5 and -6 - dx * 0.45 < dy < 4 - dx * 0.2:  # Fluegel, nach aussen ansteigend
        if not (dx > 5 and int(dx) % 2 == 0 and dy > 1 - dx * 0.2):     # Federn am unteren Rand
            return farbe
    if (dx - 3.2) ** 2 + (dy + 9.5) ** 2 < 2.4 ** 2:            # zwei Koepfe
        return farbe
    if 4.5 < dx < 7 and -10.5 < dy < -9:                        # Schnaebel nach aussen
        return farbe
    if dx < 1.5 + (dy - 8) * 0.5 and 8 <= dy < 12:              # Schwanz
        return farbe
    if 2.5 < dx < 5 and 7 < dy < 11 and dx - 2.5 < (dy - 7) * 0.8:   # Beine
        return farbe
    return None


def _albanien(x, y, w, h):
    return _adler(x, y, w, h, SCHWARZ)


def _montenegro(x, y, w, h):
    rand = max(1.5, h * 0.06)
    gold = (212, 175, 55)
    if x < rand or y < rand or y > h - rand or x > w - rand:
        return gold
    return _adler(x, y, w, h, gold, 0.75)


def _kosovo(x, y, w, h):
    gelb = (208, 168, 72)
    mx, my = w / 2, h * 0.6
    # grobe Landkarte: verzogenes Achteck
    dx, dy = (x - mx) / (h * 0.26), (y - my) / (h * 0.22)
    if abs(dx) + abs(dy) * 0.8 < 1 and abs(dx) < 0.85 and abs(dy) < 0.95:
        return gelb
    for i in range(6):                                          # 6 Sterne im Bogen darueber
        sx = mx + (i - 2.5) * h * 0.13
        sy = h * 0.22 - (1 - ((i - 2.5) / 2.5) ** 2) * h * 0.06
        if abs(x - sx) + abs(y - sy) < h * 0.045:
            return WEISS
    return None


def _spanien(x, y, w, h):
    """Wappen stark vereinfacht: Krone, darunter Schild in vier Feldern (rot, hell, gold-rot gestreift, rot)."""
    cx, top, sw, sh = w * 0.33, h * 0.3, h * 0.28, h * 0.38
    gold, rot, hell = (200, 150, 0), (170, 21, 27), (235, 225, 200)
    if abs(x - cx) < sw * 0.45 and top - h * 0.08 < y < top:    # Krone
        return gold
    if not _in_schild(x, y, cx, top, sw, sh):
        return None
    oben, links = y < top + sh * 0.45, x < cx
    if oben:
        return rot if links else hell
    if links:
        return gold if int((x - (cx - sw / 2)) / max(1.0, sw / 8)) % 2 == 0 else rot
    return rot


def _griechenland(x, y, w, h):
    feld = h * 5 / 9                                            # Feld oben links, 5 Streifen hoch
    if x < feld and y < feld:
        d = feld / 5
        if abs(x - feld / 2) < d / 2 or abs(y - feld / 2) < d / 2:
            return WEISS
        return (13, 94, 175)
    return None


def _portugal(x, y, w, h):
    mx, my = w * 0.4, h / 2
    d = ((x - mx) ** 2 + (y - my) ** 2) ** 0.5
    if h * 0.17 < d < h * 0.26:
        return (255, 230, 0)                                    # gelbe Armillarsphaere als Ring
    if _in_schild(x, y, mx, my - h * 0.14, h * 0.22, h * 0.28):
        return WEISS if abs(x - mx) < h * 0.07 and abs(y - my) < h * 0.08 else (255, 0, 0)
    return None


EMBLEME = {
    "croatia": _kroatien, "slovakia": _slowakei, "slovenia": _slowenien, "serbia": _serbien,
    "turkey": _tuerkei, "macedonia": _mazedonien, "albania": _albanien, "montenegro": _montenegro,
    "kosovo": _kosovo, "greece": _griechenland, "portugal": _portugal, "spain": _spanien,
}


def _union_jack(blau, weiss, rot, x, y, w, h):
    """Vereinfachter Union Jack: Diagonalen weiß mit Rot darin, Kreuz weiß mit Rot darin."""
    mx, my = w / 2, h / 2
    if abs(x - mx) < h * 0.1 or abs(y - my) < h * 0.1:
        return rot
    if abs(x - mx) < h * 0.17 or abs(y - my) < h * 0.17:
        return weiss
    # Abstand zu den beiden Diagonalen (in Pixeln, senkrecht zur Linie)
    k = h / w
    n = (1 + k * k) ** 0.5
    d1 = abs(y - k * x) / n
    d2 = abs(y - (h - k * x)) / n
    d = min(d1, d2)
    if d < h * 0.045:
        return rot
    if d < h * 0.1:
        return weiss
    return blau


def flaggen_breite(hoehe):
    """Flagge in echter Groesse: volle Zeilenhoehe, Seitenverhaeltnis 3:2."""
    return int(round(hoehe * 1.5))


def deckkraft(x, w, staerke=0.9, ende=0.3, blass_ab=0.77):
    """Bis 77 % der Breite volle Staerke, dann bis zum Rand auf 30 % davon; rechts der Flagge nichts."""
    if x >= w:
        return 0.0
    start = w * blass_ab
    if x <= start:
        return staerke
    return staerke * (1 - (1 - ende) * (x - start) / (w - start))


def verlauf(land, hoehe, grund, rand=1, staerke=0.9):
    """Zeilen fuer tk.PhotoImage.put: Flagge in echter Groesse (3:2) mit 'rand' Pixeln Luft oben und unten,
    rechter Teil weich in 'grund'. Breite des Bildes = flaggen_breite(hoehe - 2 * rand)."""
    gr = tuple(int(grund[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(grund, str) else grund
    fh = hoehe - 2 * rand
    w = flaggen_breite(fh)
    leer = "{" + " ".join(["#%02x%02x%02x" % gr] * w) + "}"
    zeilen = [leer] * rand
    for y in range(fh):
        z = []
        for x in range(w):
            a = deckkraft(x, w, staerke)
            f = farbe(land, x, y, fh, w) or gr          # Land ohne Flagge: neutrale Flaeche
            c = tuple(round(g + (v - g) * a) for g, v in zip(gr, f))
            z.append("#%02x%02x%02x" % c)
        zeilen.append("{" + " ".join(z) + "}")
    return " ".join(zeilen + [leer] * rand)
