# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Kartendateien (*.base) lesen: Objekte, Knoten, Stadtflächen, Firmen, versteckte Straßen."""
import collections, os, re, struct


SEKTOR_GROESSE = 4000.0


KNOTEN_LAENGE = 56


GUELTIGE_TYPEN = {1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 15, 16, 17, 18, 19, 21, 22, 23,
                  34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48}


ENTDECKBARE_TYPEN = {3, 4, 42}      # Strassen, Kreuzungen/Prefabs, Flaechen


TYP_STADTFLAECHE = 12


TYP_FIRMA = 6


TYP_CUTSCENE = 46


def name_zu_token(name):
    """Stadtname -> 64-Bit-Code, wie die Kartendaten ihn speichern (max. 12 Zeichen)."""
    if len(name) > 12:
        return None
    def idx(c):
        if c.isdigit():
            return ord(c) - ord("0") + 1
        if "a" <= c <= "z":
            return ord(c) - ord("a") + 11
        return 37
    return sum(idx(c) * (38 ** i) for i, c in enumerate(name))


def token_text(tok):
    """64-Bit-Code -> Text, auch mit Ziffern (z.B. '43'). None, wenn ungueltig."""
    if tok <= 0:
        return None
    z = []
    while tok > 0:
        d = tok % 38
        tok //= 38
        if d == 0:
            return None
        z.append(str(d - 1) if d <= 10 else chr(ord("a") + d - 11) if d <= 36 else "_")
    return "".join(z) if len(z) <= 12 else None


def sektor_grenzen(dateiname):
    m = re.match(r"sec([+-])(\d+)([+-])(\d+)\.base$", dateiname, re.I)
    if not m:
        return None
    sx = int(m.group(2)) * (1 if m.group(1) == "+" else -1)
    sz = int(m.group(4)) * (1 if m.group(3) == "+" else -1)
    return (sx * SEKTOR_GROESSE, (sx + 1) * SEKTOR_GROESSE,
            sz * SEKTOR_GROESSE, (sz + 1) * SEKTOR_GROESSE)


def knoten_plausibel(d, s, grenzen, tol=2000.0):
    n = len(d)
    if s < 8 or s + KNOTEN_LAENGE > n:
        return False
    xmin, xmax, zmin, zmax = grenzen
    x, y, z = struct.unpack_from("<iii", d, s + 8)
    X, Y, Z = x / 256.0, y / 256.0, z / 256.0
    if not (xmin - tol <= X <= xmax + tol and zmin - tol <= Z <= zmax + tol and -1000 < Y < 4000):
        return False
    q = struct.unpack_from("<4f", d, s + 20)
    if any(a != a or abs(a) > 1.01 for a in q):
        return False
    return 0.9 < sum(a * a for a in q) < 1.1


def finde_knotenblock(d, grenzen):
    """Knoten sind je 56 Byte lang und stehen am Ende der Datei, davor steht ihre Anzahl.
    Einzelne Knoten koennen ungewoehnliche Werte haben, deshalb wird das Zaehlfeld zur Pruefung benutzt."""
    n = len(d)
    for t in range(0, 30000):
        letzter = n - t - KNOTEN_LAENGE
        if letzter < 20:
            break
        if not knoten_plausibel(d, letzter, grenzen):
            continue
        ende_min = letzter + KNOTEN_LAENGE
        s = letzter
        luecke = 0
        bester = None
        while s >= 24 and luecke <= 6:
            if knoten_plausibel(d, s, grenzen):
                luecke = 0
            else:
                luecke += 1
            anzahl = struct.unpack_from("<I", d, s - 4)[0]
            if 0 < anzahl < 200000:
                ende = s + anzahl * KNOTEN_LAENGE
                if ende_min <= ende <= ende_min + 6 * KNOTEN_LAENGE and ende <= n:
                    bester = (s, anzahl)          # den frueheren Start (groesseren Block) bevorzugen
            s -= KNOTEN_LAENGE
        if bester:
            return bester
    return None


def sektor_ist_leer(d):
    """Leere Abschnitte (keine Objekte) sind kein Fehler."""
    return len(d) >= 20 and struct.unpack_from("<I", d, 16)[0] == 0


def finde_versteckte_prefabs(typen, pos, versteckt, streng=False):
    """Kreuzungen/Abzweige, an denen nur versteckte Strassen haengen, gelten auch als versteckt."""
    zelle = 8.0
    raster = collections.defaultdict(list)
    for o, t in typen.items():
        if t == 3 and o in pos:
            for (x, z) in pos[o]:
                raster[(int(x // zelle), int(z // zelle))].append(o)
    ergebnis = set()
    for o, t in typen.items():
        if t != 4 or o not in pos:
            continue
        nach = set()
        for (x, z) in pos[o]:
            cx, cz = int(x // zelle), int(z // zelle)
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for r in raster.get((cx + dx, cz + dz), ()):
                        if r in nach:
                            continue
                        if any(abs(a - x) < 4 and abs(c - z) < 4 and (a - x) ** 2 + (c - z) ** 2 < 16 for (a, c) in pos[r]):
                            nach.add(r)
        h = sum(1 for r in nach if r in versteckt)
        # versteckt, wenn mehr versteckte als normale Strassen daran haengen
        # (Kreuzung mitten im Feldweg); Kreuzungen auf normalen Strassen bleiben sichtbar
        # streng: auch bei Gleichstand (gleich viele versteckte wie normale Strassen) versteckt
        if nach and (h >= len(nach) - h if streng else h > len(nach) - h):
            ergebnis.add(o)
    return ergebnis


def strecke_trifft_box(p, q, b):
    """Liang-Barsky: schneidet die Strecke p-q das Rechteck b = (minx, minz, maxx, maxz)?"""
    x0, z0 = p
    dx, dz = q[0] - p[0], q[1] - p[1]
    t0, t1 = 0.0, 1.0
    for pk, qk in ((-dx, x0 - b[0]), (dx, b[2] - x0), (-dz, z0 - b[1]), (dz, b[3] - z0)):
        if pk == 0:
            if qk < 0:
                return False
        else:
            r = qk / pk
            if pk < 0:
                if r > t1:
                    return False
                t0 = max(t0, r)
            else:
                if r < t0:
                    return False
                t1 = min(t1, r)
    return True


def objekt_in_boxen(punkte, mitte_xz, boxen, modus):
    if modus == "mitte":
        x, z = mitte_xz
        return any(b[0] <= x <= b[2] and b[1] <= z <= b[3] for b in boxen)
    # "beruehrt": irgendein Knoten liegt innen, oder die Verbindung zweier Knoten quert die Flaeche
    for b in boxen:
        for (x, z) in punkte:
            if b[0] <= x <= b[2] and b[1] <= z <= b[3]:
                return True
        for i in range(len(punkte)):
            for j in range(i + 1, len(punkte)):
                if strecke_trifft_box(punkte[i], punkte[j], b):
                    return True
    return False


def _box_passt(d, q, punkte, tol=100.0):
    """Kopf eines echten Eintrags: nach der ID die Begrenzung (x/z min bei Float 0/2, max bei 5/7).
    Die Knoten des Objekts muessen darin liegen."""
    if q + 40 > len(d):
        return False
    f = struct.unpack_from("<10f", d, q + 8)
    if any(v != v or abs(v) > 1e7 for v in f):
        return False
    x0, z0, x1, z1 = f[0], f[2], f[5], f[7]
    if not (x0 <= x1 and z0 <= z1):
        return False
    return all(x0 - tol <= x <= x1 + tol and z0 - tol <= z <= z1 + tol for x, z in punkte)


def waehle_eintrag(d, o, punkte, ende):
    """(Stelle des Eintrags, erster Treffer mit gueltiger Typnummer) vor dem Knotenblock; (None, None), wenn keiner.
    Die ID kommt auch in anderen Eintraegen vor (Verweise); vor einem solchen Verweis kann zufaellig eine
    gueltige Typnummer stehen. Regel: Ist der erste Treffer eine Strasse/Kreuzung/Flaeche, gilt er (wie bisher).
    Sonst gewinnt ein spaeterer Treffer dieser Arten, dessen Begrenzung zu den Knoten passt. Sonst der erste."""
    p = struct.pack("<Q", o)
    erster = None
    q = d.find(p)
    while q != -1 and q < ende:
        if q >= 4:
            t = struct.unpack_from("<I", d, q - 4)[0]
            if t in GUELTIGE_TYPEN:
                if erster is None:
                    erster = q
                    if t in ENTDECKBARE_TYPEN:
                        return q, q
                elif t in ENTDECKBARE_TYPEN and _box_passt(d, q, punkte):
                    return q, erster
        q = d.find(p, q + 1)
    return erster, erster


def lies_karte_land(ordner, fortschritt=None):
    """Liest alle .base-Dateien der Weltkarte mit Knoten-Flags (fuer die Laender-ID).
    fortschritt(n, gesamt) wird regelmaessig aufgerufen, wenn angegeben."""
    dateien = []
    wurzel_abs = os.path.abspath(ordner)
    for wurzel, _, fs in os.walk(ordner):
        if os.path.basename(wurzel).lower() != "europe":
            continue
        dateien += [os.path.join(wurzel, f) for f in fs if f.lower().endswith(".base")]
    if not dateien:
        raise RuntimeError("Im Kartenordner wurden keine .base-Dateien gefunden.")
    typen, pos, land_knoten = {}, collections.defaultdict(list), collections.defaultdict(set)
    flaggen = []                       # (x, z, Laender) fuer Knoten mit Laender-ID
    stadtboxen = collections.defaultdict(list)
    stadt_sichtbar = set()
    prefab_name, cutscene_art, versteckt = {}, {}, set()
    cutscene_tags, dlc_wache, quelle = {}, {}, {}
    fehler = 0
    firmen = set()                     # (Firmen-ID, Stadtcode, ID des Firmengelaendes)
    kanten = set()                     # (Objekt, Objekt): teilen sich einen Knoten, sind also verbunden
    unlesbar = []                      # Diagnose: (Datei, Groesse, Objektzahl laut Kopf) ohne gefundenen Knotenblock
    verweise = {}                      # Diagnose: Objekt -> (Punkt, Datei) fuer Knotenverweise
    korrigiert = []                    # Diagnose: (Objekt, Typ beim ersten Treffer, gewaehlter Typ, Datei)
    for n, pfad in enumerate(sorted(dateien), 1):
        rel = os.path.relpath(os.path.abspath(pfad), wurzel_abs).replace("\\", "/").split("/")
        herkunft = rel[0].lower() if len(rel) > 1 else ""
        gr = sektor_grenzen(os.path.basename(pfad))
        if gr is None:
            continue
        with open(pfad, "rb") as fh:
            d = fh.read()
        if sektor_ist_leer(d):
            continue
        blk = finde_knotenblock(d, gr)
        if blk is None:
            fehler += 1
            unlesbar.append(("/".join(rel), len(d), struct.unpack_from("<I", d, 16)[0] if len(d) >= 20 else -1))
            continue
        start, anzahl = blk
        kp = collections.defaultdict(list)
        for i in range(anzahl):
            s = start + i * KNOTEN_LAENGE
            if not knoten_plausibel(d, s, gr):
                continue
            x, y, z = struct.unpack_from("<iii", d, s + 8)
            rueck, vor = struct.unpack_from("<QQ", d, s + 36)
            fl = struct.unpack_from("<I", d, s + 52)[0]
            la = {c for c in ((fl >> 8) & 0xFF, (fl >> 16) & 0xFF) if c}
            pt = (x / 256.0, z / 256.0)
            if la:
                flaggen.append((pt[0], pt[1], la))
            for o in (rueck, vor):
                if o:
                    kp[o].append(pt)
                    land_knoten[o] |= la
            if rueck and vor and rueck != vor:
                kanten.add((rueck, vor))
        for o, lst in kp.items():
            verweise.setdefault(o, (lst[0], "/".join(rel)))
            q, erster = waehle_eintrag(d, o, lst, start)
            if q is not None:
                t = struct.unpack_from("<I", d, q - 4)[0]
                if q != erster:
                    korrigiert.append((o, struct.unpack_from("<I", d, erster - 4)[0], t, "/".join(rel)))
                typen[o] = t
                pos[o].extend(lst)
                quelle[o] = herkunft
                if q + 50 <= len(d) and d[q + 49]:
                    dlc_wache[o] = d[q + 49]          # Flags Byte 1 = DLC-Kennzeichen
                if t == 3 and q + 51 <= len(d) and d[q + 50] & 1:
                    versteckt.add(o)
                elif t == 4 and q + 61 <= len(d):
                    prefab_name[o] = token_text(struct.unpack_from("<Q", d, q + 53)[0])
                elif t == TYP_CUTSCENE and q + 57 <= len(d):
                    cutscene_art[o] = struct.unpack_from("<I", d, q + 48)[0] & 0xF
                    nt = struct.unpack_from("<I", d, q + 53)[0]
                    if nt < 20 and q + 57 + 8 * nt <= len(d):
                        cutscene_tags[o] = [token_text(struct.unpack_from("<Q", d, q + 57 + 8 * i)[0]) or "?"
                                            for i in range(nt)]
                elif t == TYP_STADTFLAECHE and q + 61 <= len(d):
                    f = struct.unpack_from("<8f", d, q + 8)
                    if f[0] < f[5] and f[2] < f[7]:
                        name = token_text(struct.unpack_from("<Q", d, q + 53)[0])
                        stadtboxen[name].append((f[0], f[2], f[5], f[7]))
                        if not struct.unpack_from("<I", d, q + 48)[0] & 1:
                            stadt_sichtbar.add(name)       # Bit 0 = versteckte Flaeche (zaehlt nicht als Besuch)
        # Firmen (Typ 6): Stadt und Firmengelaende wie im Hauptteil
        muster = struct.pack("<I", TYP_FIRMA)
        p = d.find(muster)
        while p != -1:
            u = p + 4
            if u + 69 <= len(d):
                uid = struct.unpack_from("<Q", d, u)[0]
                if (1 << 54) < uid < (1 << 63):
                    gel = struct.unpack_from("<Q", d, u + 61)[0]
                    if gel > (1 << 40):
                        firmen.add((uid, struct.unpack_from("<Q", d, u + 53)[0], gel))
            p = d.find(muster, p + 1)
        if fortschritt is not None and (n % 10 == 0 or n == len(dateien)):
            fortschritt(n, len(dateien))
    return dict(typen=typen, pos=pos, land_knoten=land_knoten, flaggen=flaggen, stadtboxen=stadtboxen,
                stadt_sichtbar=stadt_sichtbar, prefab_name=prefab_name, cutscene_art=cutscene_art, versteckt=versteckt,
                cutscene_tags=cutscene_tags, dlc_wache=dlc_wache, quelle=quelle, fehler=fehler, firmen=firmen,
                kanten=kanten, unlesbar=unlesbar, korrigiert=korrigiert,
                ohne_typ={o: v for o, v in verweise.items() if o not in typen})
