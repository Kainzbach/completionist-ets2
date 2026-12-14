# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Kartenübersicht (Index): aus Kartendateien und Definitionen bauen, speichern, laden, Namen, Sicht nach DLCs."""
import logging, collections, gzip, math, os, pickle, re, time

from system.pfade import atomar_schreiben
from spiel.defs import AGENTUR_PREFABS, HAENDLER_PREFABS, lies_defs_voll, lies_lokal
from spiel.dlc import WACHE, quelle_dlc
from spiel.karte import ENTDECKBARE_TYPEN, TYP_CUTSCENE, TYP_FIRMA, finde_versteckte_prefabs, lies_karte_land, name_zu_token, objekt_in_boxen

log = logging.getLogger("completionist")


INDEX_VERSION = 2


class _Anforderungen:
    """Welche DLCs ein Objekt braucht. Gleiche Anforderungen bekommen dieselbe Nummer (spart Platz im Index)."""

    def __init__(self, k):
        self.k = k
        self.tab, self.nr, self.req = [], {}, {}
        self.req_datei = {}            # nur die DLC-Kartendatei (ohne Kennzeichen) - fuers Aufdecken von Strassen

    def nummer(self, r):
        key = None if r is None else frozenset(r)
        if key not in self.nr:
            self.nr[key] = len(self.tab)
            self.tab.append(key)
        return self.nr[key]

    def von_objekt(self, o):
        """None = nie sichtbar, leere Menge = immer sichtbar."""
        g = self.k["dlc_wache"].get(o, 0)
        r = set()
        q = quelle_dlc(self.k["quelle"].get(o))
        if q:
            r.add(q)
        if g:
            w = WACHE.get(g, set())
            if w is None:
                return None
            r |= w
        return r

    def merken(self, o):
        r = self.von_objekt(o)
        if r is None or r:
            self.req[o] = self.nummer(r)
        q = quelle_dlc(self.k["quelle"].get(o))
        if q:
            self.req_datei[o] = self.nummer({q})


class _Lage:
    """Wo liegt ein Objekt: Mittelpunkt, nächstes Land (über Landesflaggen der Knoten), nächste Stadt."""
    ZELLE = 1000.0

    def __init__(self, k, boxen=None, stadt_land=None):
        self.pos = k["pos"]
        self.raster = collections.defaultdict(list)
        for x, z, la in k["flaggen"]:
            self.raster[(int(x // self.ZELLE), int(z // self.ZELLE))].append((x, z, la))
        self.boxen, self.stadt_land = boxen or {}, stadt_land or {}

    def mitte(self, o):
        ps = self.pos[o]
        return (sum(p[0] for p in ps) / len(ps), sum(p[1] for p in ps) / len(ps))

    def naechstes_land(self, pt, max_ringe=10):
        cx, cz = int(pt[0] // self.ZELLE), int(pt[1] // self.ZELLE)
        best = None
        for r in range(max_ringe + 1):
            for dx in range(-r, r + 1):
                for dz in range(-r, r + 1):
                    if max(abs(dx), abs(dz)) != r:
                        continue
                    for x, z, la in self.raster.get((cx + dx, cz + dz), ()):
                        dd = (x - pt[0]) ** 2 + (z - pt[1]) ** 2
                        if best is None or dd < best[0]:
                            best = (dd, la)
            if best is not None and r >= 1:
                break
        return best[1] if best else set()

    def naechste_stadt(self, pt, land):
        best = (None, None)
        for s, bs in self.boxen.items():
            if self.stadt_land[s] != land:
                continue
            for b in bs:
                dd = math.hypot(max(b[0] - pt[0], 0, pt[0] - b[2]), max(b[1] - pt[1], 0, pt[1] - b[3]))
                if best[1] is None or dd < best[1]:
                    best = (s, dd)
        return best[0]


def baue_index(karte, def_ordner, fortschritt=None, quellen=None, diagnose=None):
    """Liest Definitionen und Karte und stellt die Kartenübersicht zusammen.
    fortschritt(anteil 0..1, text) optional. quellen: Fingerabdruck der Spieldateien."""
    melde = fortschritt or (lambda anteil, text: None)
    defs = _definitionen(def_ordner)
    k = _karte(karte, fortschritt)
    melde(0.72, ("schritt", "laender"))
    anf = _Anforderungen(k)
    lage = _Lage(k)
    relevant, land_von = _relevante_objekte(k, defs, lage, anf)
    verdacht = _verdaechtige(k)
    for o in verdacht:
        anf.merken(o)
    lage.boxen, sichtbar = _stadtflaechen(k, defs)
    lage.stadt_land = defs["staedte"]
    melde(0.78, ("schritt", "uebergaenge"))
    vp = finde_versteckte_prefabs(k["typen"], k["pos"], k["versteckt"], True)
    melde(0.85, ("schritt", "staedte"))
    staedte = _staedte_zuordnen(k, lage, vp, anf)
    _firmen_zuordnen(k, defs, staedte, vp)
    einzelstuecke = _einzelstuecke(k)
    melde(0.93, ("schritt", "zusammenstellen"))
    stadt_req = {s: anf.nummer({quelle_dlc(q)}) for s, q in defs["stadt_quelle"].items() if quelle_dlc(q)}
    land_daten, video_schluessel, video_tag = _laender(k, defs, lage, relevant, land_von, sichtbar, einzelstuecke)
    if diagnose is not None:
        try:
            diagnose.extend(_diagnose(k, defs, lage, relevant, land_von, land_daten))
        except Exception as e:                  # Diagnose darf das Einlesen nie stoppen
            diagnose.append("Diagnose fehlgeschlagen: %r" % (e,))
    index_dlcs = {quelle_dlc(q) for q in set(k["quelle"].values())} | \
                 {quelle_dlc(q) for q in defs["stadt_quelle"].values()}
    index_dlcs.discard(None)
    schluessel = set(defs["trophaeen_schluessel"].values()) | set(video_schluessel.values())
    lokal = lies_lokal(def_ordner, schluessel)
    melde(1.0, ("schritt", "fertig"))
    stadt_land, boxen = defs["staedte"], lage.boxen
    return {"version": INDEX_VERSION, "erstellt": time.strftime("%Y-%m-%d %H:%M"),
            "quellen": quellen or {}, "index_dlcs": sorted(index_dlcs),
            "req_tab": anf.tab, "req": anf.req, "req_datei": anf.req_datei, "stadt_req": stadt_req, "trophaeen_dlc": defs["trophaeen_dlc"],
            "trophaeen_schluessel": defs["trophaeen_schluessel"], "video_schluessel": video_schluessel,
            "video_tag": video_tag, "lokal": lokal,
            "stadt_namen": defs["stadt_namen"], "stadt_land": stadt_land,
            "staedte": {s: sorted(v) for s, v in staedte.items()},
            "laender": land_daten, "ohne_flaeche": sorted(s for s in stadt_land if s not in boxen),
            "nicht_besuchbar": sorted(set(boxen) - sichtbar),
            "anzahl_objekte": len(k["typen"]), "fehler_dateien": k.get("fehler", 0)}


def _definitionen(def_ordner):
    """Länder, Städte, Trophäen und die Bauplan-Namen von Händlern und Agenturen."""
    defs = lies_defs_voll(def_ordner)
    if not defs["laender"]:
        raise RuntimeError("In den Definitionen wurden keine Laender gefunden.")
    defs["h_tok"] = set(HAENDLER_PREFABS) | defs["haendler"]
    defs["a_tok"] = set(AGENTUR_PREFABS) | defs["agenturen"]
    log.info("def: %d Laender, %d Staedte, %d Haendler- und %d Agentur-Bauplaene",
             len(defs["laender"]), len(defs["staedte"]), len(defs["h_tok"]), len(defs["a_tok"]))
    return defs


def _karte(karte, fortschritt):
    """Alle Kartendateien lesen (das dauert am längsten: 0..70 % der Anzeige)."""
    def fs(n, g):
        fortschritt(0.7 * n / g, ("karte", n, g))
    k = lies_karte_land(karte, fs if fortschritt else (lambda n, g: None))
    log.info("Objekte: %d, versteckte Strassen: %d, unlesbare Dateien: %d",
             len(k["typen"]), len(k["versteckt"]), k["fehler"])
    return k


def _relevante_objekte(k, defs, lage, anf):
    """Objekte, die fürs Aufdecken zählen (Straßen, Kreuzungen, Flächen, Aussichtspunkte, Händler, Agenturen),
    und in welchem Land sie liegen."""
    typen, pos = k["typen"], k["pos"]
    bauplaene = defs["h_tok"] | defs["a_tok"]
    relevant = [o for o, ty in typen.items() if pos.get(o) and
                (ty in ENTDECKBARE_TYPEN or (ty == TYP_CUTSCENE and k["cutscene_art"].get(o) == 0) or
                 (ty == 4 and k["prefab_name"].get(o) in bauplaene))]
    land_von = {}
    for o in relevant:
        land_von[o] = k["land_knoten"].get(o) or lage.naechstes_land(lage.mitte(o))
        anf.merken(o)
    return relevant, land_von


def _stadtflaechen(k, defs):
    """Stadtflächen der bekannten Städte. Orte, deren Flächen alle als versteckt markiert sind,
    kann man nicht "besuchen" (z. B. Vik in Island)."""
    stadt_land = defs["staedte"]
    boxen = {s: bs for s, bs in k["stadtboxen"].items() if s in stadt_land}
    sichtbar = {s for s in boxen if s in k.get("stadt_sichtbar", boxen)}
    for s in sorted(set(boxen) - sichtbar):
        log.info("%s (%s): nur versteckte Stadtflaechen, zaehlt nicht als Stadt", s, stadt_land.get(s))
    return boxen, sichtbar


def _staedte_zuordnen(k, lage, vp, anf):
    """Welche Straßen und Kreuzungen liegen in welcher Stadt (berühren eine ihrer Flächen)."""
    typen, pos, versteckt = k["typen"], k["pos"], k["versteckt"]
    bz = 2000.0
    box_raster = collections.defaultdict(list)
    for s, bs in lage.boxen.items():
        for b in bs:
            for cx in range(int(b[0] // bz), int(b[2] // bz) + 1):
                for cz in range(int(b[1] // bz), int(b[3] // bz) + 1):
                    box_raster[(cx, cz)].append((s, b))
    staedte = collections.defaultdict(set)
    for o, ty in typen.items():
        if ty not in ENTDECKBARE_TYPEN or not pos.get(o) or o in versteckt or o in vp:
            continue
        ps = pos[o]
        hb = (min(p[0] for p in ps), min(p[1] for p in ps), max(p[0] for p in ps), max(p[1] for p in ps))
        kand = set()
        for cx in range(int(hb[0] // bz), int(hb[2] // bz) + 1):
            for cz in range(int(hb[1] // bz), int(hb[3] // bz) + 1):
                kand.update(box_raster.get((cx, cz), ()))
        for s, b in kand:
            if o in staedte[s]:
                continue
            if hb[0] <= b[2] and hb[2] >= b[0] and hb[1] <= b[3] and hb[3] >= b[1] and \
                    objekt_in_boxen(ps, lage.mitte(o), [b], "beruehrt"):
                staedte[s].add(o)
                if o not in anf.req:
                    anf.merken(o)
    return staedte


def _firmen_zuordnen(k, defs, staedte, vp):
    """Firmengelände gehören zur Stadt im Firmennamen. Firmen werden per Byte-Muster gesucht; Fehltreffer
    dürfen nichts Verstecktes und keine Straße (Typ != Firma) in die Stadt bringen
    (sonst würden winzige versteckte Einzelstücke mit aufgedeckt)."""
    typen, versteckt = k["typen"], k["versteckt"]
    tok_stadt = {name_zu_token(s): s for s in defs["staedte"]}
    for uid, ftok, gel in k["firmen"]:
        s = tok_stadt.get(ftok)
        if not s or typen.get(gel) != 4 or gel in versteckt or gel in vp:
            continue
        if uid in versteckt or (uid in typen and typen[uid] != TYP_FIRMA):
            continue                                  # Fehltreffer: ganz auslassen
        staedte[s].update((uid, gel))


def _einzelstuecke(k):
    """Versteckte Straßenstücke ohne jeden Anschluss (an keinem Ende eine andere Straße oder Kreuzung).
    Sie sind nicht befahrbar und zählen nicht als Bedingung (werden beim kompletten Land trotzdem aufgedeckt)."""
    typen, pos = k["typen"], k["pos"]
    knoten_raster = collections.defaultdict(list)
    for o, ty in typen.items():
        if ty in (3, 4) and pos.get(o):
            for p in pos[o]:
                knoten_raster[(int(p[0] // 2), int(p[1] // 2))].append((p, o))

    def angeschlossen(o):
        ps = pos.get(o) or []
        for e in (ps[:1] + ps[-1:]):
            cx, cz = int(e[0] // 2), int(e[1] // 2)
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for p, q in knoten_raster.get((cx + dx, cz + dz), ()):
                        if q != o and abs(p[0] - e[0]) <= 1.0 and abs(p[1] - e[1]) <= 1.0:
                            return True
        return False
    return {o for o in k["versteckt"] if typen.get(o) == 3 and not angeschlossen(o)}


def _laender(k, defs, lage, relevant, land_von, sichtbar, einzelstuecke):
    """Je Land: Städte, Trophäen, Aussichtspunkte (Videos), Händler, Agenturen, versteckte Straßen."""
    typen, versteckt = k["typen"], k["versteckt"]
    # Verdaechtige (siehe _verdaechtige): Land ueber die Knoten bzw. den Ort; beim kompletten Land mit aufdecken.
    verdacht_land = {o: (k["land_knoten"].get(o) or lage.naechstes_land(lage.mitte(o)))
                     for o in k.get("verdacht", ())}
    h_tok, a_tok = defs["h_tok"], defs["a_tok"]
    video_schluessel, video_tag, land_daten = {}, {}, {}
    entdeckbar = {o for o in relevant if typen[o] in ENTDECKBARE_TYPEN}
    nachbarn = collections.defaultdict(set)
    for a, b in k.get("kanten", ()):
        if a in entdeckbar and b in entdeckbar:
            nachbarn[a].add(b)
            nachbarn[b].add(a)
    for land, lid in defs["laender"].items():
        im = lambda o: lid in land_von.get(o, ())
        ls = sorted(s for s, l in defs["staedte"].items() if l == land and s in lage.boxen and s in sichtbar)
        alle = [o for o in relevant if typen[o] in ENTDECKBARE_TYPEN and im(o)]
        if not alle and not ls:
            continue
        haendler, agenturen = [], []
        for o in relevant:
            nm = k["prefab_name"].get(o)
            if typen[o] == 4 and nm in (h_tok | a_tok) and im(o):
                st = lage.naechste_stadt(lage.mitte(o), land)
                if st:
                    (haendler if nm in h_tok else agenturen).append((st, o))
        videos = [o for o in relevant if typen[o] == TYP_CUTSCENE and im(o)]
        video_stadt = {}
        for o in videos:
            tags = [x for x in k["cutscene_tags"].get(o, []) if x and x != "?"]
            tag = tags[0] if tags else ""
            video_tag[o] = re.sub(r"^[a-z]{2}_", "", tag).replace("_", " ").title() if tag else "?"
            sch = defs["aussicht_schluessel"].get("uid:%d" % o) or defs["aussicht_schluessel"].get("id:" + tag)
            if sch:
                video_schluessel[o] = sch
            video_stadt[o] = lage.naechste_stadt(lage.mitte(o), land)
        vs = [o for o in alle if o in versteckt and o not in einzelstuecke]
        ohne = [o for o in alle if o in einzelstuecke]
        if ohne:
            log.info("%s: %d versteckte Einzelstuecke ohne Anschluss zaehlen nicht", land, len(ohne))
        land_daten[land] = {
            "saum": sorted(_grenzsaum(alle, nachbarn, land_von, lid)),
            "verdacht": sorted(o for o, ls in verdacht_land.items() if lid in ls),
            "id": lid, "staedte": ls, "trophaeen": defs["gruppen"].get(land), "videos": videos,
            "video_stadt": video_stadt, "haendler": haendler, "agenturen": agenturen, "versteckt": vs,
            "versteckt_stadt": {o: lage.naechste_stadt(lage.mitte(o), land) for o in vs}, "alle": alle,
            "versteckt_ohne": ohne,
        }
    return land_daten, video_schluessel, video_tag


SAUM_TIEFE = 3


def _verdaechtige(k):
    """Objekte, die nicht als Strasse/Kreuzung/Flaeche erkannt wurden, sich aber einen Knoten mit einer Strasse
    teilen. Gebaeude, Schilder, Firmen usw. haengen nicht ueber Knoten an Strassen; meist ist das eine falsch
    eingeordnete Strasse (Beispiel: Faehranleger Seydisfjoerdur). Ergebnis steht auch in k["verdacht"]."""
    typen, pos = k["typen"], k["pos"]
    v = set()
    for a, b in k.get("kanten", ()):
        for o, n in ((a, b), (b, a)):
            if typen.get(n) in ENTDECKBARE_TYPEN and o in typen and typen[o] not in ENTDECKBARE_TYPEN and pos.get(o):
                v.add(o)
    k["verdacht"] = v
    return v

TYP_NAMEN = {1: "Gelaende", 2: "Gebaeude", 3: "Strasse", 4: "Kreuzung/Prefab", 5: "Modell", 6: "Firma",
             7: "Service", 8: "Schnitt", 9: "Beweger", 11: "Wetter", 12: "Stadtflaeche", 13: "Gelenk",
             18: "Karten-Overlay", 19: "Faehre", 21: "Ton", 22: "Garage", 23: "Kamerapunkt", 34: "Ausloeser",
             35: "Tanksaeule", 36: "Schild", 37: "Bushaltestelle", 38: "Verkehrsregel", 39: "Flaeche (Bezier)",
             40: "Verbund", 41: "Fahrspur", 42: "Kartenflaeche", 43: "Fernmodell", 44: "Kurve",
             45: "Kamerapfad", 46: "Cutscene", 47: "Anschluss", 48: "Sichtbereich"}


def _diagnose(k, defs, lage, relevant, land_von, land_daten):
    """Textzeilen für diagnose_karte.txt: was beim Einlesen übersprungen oder anders zugeordnet wurde."""
    lname = {lid: n for n, lid in defs["laender"].items()}
    def laender(ids):
        return ",".join(sorted(lname.get(i, str(i)) for i in ids)) or "-"
    def ort(pt):
        return "x=%.0f z=%.0f" % pt
    def stadt(pt, ids):
        for lid in ids:
            st = lage.naechste_stadt(pt, lname.get(lid))
            if st:
                return st
        return "-"
    typen, pos = k["typen"], k["pos"]
    z = ["Completionist Karten-Diagnose", "Objekte: %d, relevant: %d" % (len(typen), len(relevant)), ""]
    z.append("== Objektarten ==")
    for t, n in sorted(collections.Counter(typen.values()).items()):
        z.append("%3d %-18s %d" % (t, TYP_NAMEN.get(t, "?"), n))
    kor = k.get("korrigiert", [])
    z += ["", "== Objektart ueber die Begrenzung bestimmt (erster Treffer war ein Verweis): %d ==" % len(kor)]
    for o, alt, neu, datei in kor:
        z.append("%016x  vorher %s, jetzt %s  %s" % (o, TYP_NAMEN.get(alt, alt), TYP_NAMEN.get(neu, neu), datei))
    z += ["", "== Unlesbare Kartendateien (kein Knotenblock gefunden) ==" ]
    for datei, groesse, n in k.get("unlesbar", []):
        z.append("%s  %d Byte  Objekte laut Kopf: %d" % (datei, groesse, n))
    ohne = k.get("ohne_typ", {})
    je_land = collections.Counter(laender(lage.naechstes_land(pt)) for pt, _d in ohne.values())
    z += ["", "== Knoten verweisen auf Objekte ohne Eintrag (meist nicht befahrbar): %d ==" % len(ohne),
          ", ".join("%s %d" % e for e in sorted(je_land.items()))]
    vd = k.get("verdacht", set())
    z += ["", "== Verdaechtige: keine Strasse, aber Knoten mit einer Strasse geteilt: %d ==" % len(vd),
          "nach Art: " + ", ".join("%s %d" % (TYP_NAMEN.get(t, t), n) for t, n in
                                   collections.Counter(typen[o] for o in vd).most_common())]
    for o in sorted(vd, key=lambda o: lage.mitte(o)):
        pt = lage.mitte(o)
        ls = k["land_knoten"].get(o) or lage.naechstes_land(pt)
        z.append("%016x  %-15s %s  Land %s  bei %s" % (o, TYP_NAMEN.get(typen[o], typen[o]), ort(pt), laender(ls),
                                                      stadt(pt, ls)))
    z += ["", "== Entdeckbare Objekte ohne Position (werden ausgelassen) =="]
    for o, t in sorted(typen.items()):
        if t in ENTDECKBARE_TYPEN and not pos.get(o):
            z.append("%016x  %s  %s" % (o, TYP_NAMEN.get(t, t), k["quelle"].get(o, "")))
    z += ["", "== Entdeckbare Objekte, deren Knoten-Land nicht das Land am Ort ist =="]
    n_aus = 0
    for o in relevant:
        if typen[o] not in ENTDECKBARE_TYPEN:
            continue
        kn = k["land_knoten"].get(o)
        if not kn:
            n_aus += 1
            continue
        pt = lage.mitte(o)
        geo = lage.naechstes_land(pt)
        if geo and not (geo & kn):
            z.append("%016x  %-15s %s  Knoten: %s  am Ort: %s  bei %s" % (
                o, TYP_NAMEN.get(typen[o], typen[o]), ort(pt), laender(kn), laender(geo), stadt(pt, geo)))
    z.append("(Objekte ohne Laender-ID an den Knoten, ueber den Ort zugeordnet: %d)" % n_aus)
    kein_land = [o for o in relevant if not land_von.get(o)]
    z += ["", "== Relevante Objekte ohne Land (kein Land-Kennzeichen in 10 Rasterfeldern Umkreis): %d ==" % len(kein_land)]
    for o in sorted(kein_land, key=lambda o: lage.mitte(o))[:200]:
        z.append("%016x  %-15s %s  %s" % (o, TYP_NAMEN.get(typen[o], typen[o]), ort(lage.mitte(o)),
                                          k["quelle"].get(o, "")))
    z += ["", "== Objekte je Land =="]
    for land, ld in sorted(land_daten.items()):
        z.append("%-16s alle: %6d  Saum: %4d  Verdacht: %4d" % (
            land, len(ld["alle"]), len(ld.get("saum", [])), len(ld.get("verdacht", []))))
    return z


def _grenzsaum(alle, nachbarn, land_von, lid, tiefe=SAUM_TIEFE):
    """Straßenstücke anderer Länder, die höchstens `tiefe` Schritte an dieses Land anschließen.
    Das Spiel rechnet manche Stücke an Grenzübergängen anders zu als Completionist. Ohne diesen Saum
    bliebe ein komplettes Land in der Spielstatistik knapp unter 100 %."""
    saum, rand = set(), set(alle)
    gesehen = set(alle)
    for _ in range(tiefe):
        weiter = set()
        for o in rand:
            for n in nachbarn.get(o, ()):
                if n not in gesehen:
                    gesehen.add(n)
                    if lid not in land_von.get(n, ()):
                        saum.add(n)
                        weiter.add(n)
        rand = weiter
        if not rand:
            break
    return saum


def speichere_index(index, pfad):
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    atomar_schreiben(pfad, gzip.compress(pickle.dumps(index, protocol=4)))


class _NurDaten(pickle.Unpickler):
    """Laedt nur einfache Daten (Zahlen, Texte, Listen, Mengen, Woerterbuecher). Eine untergeschobene Datei kann
    so keinen Code ausfuehren."""
    ERLAUBT = {("builtins", n) for n in ("set", "frozenset", "dict", "list", "tuple", "int", "str", "bytes",
                                         "float", "bool")}

    def find_class(self, modul, name):
        if (modul, name) in self.ERLAUBT:
            return super().find_class(modul, name)
        raise pickle.UnpicklingError("Unerlaubter Inhalt in der Kartenuebersicht: %s.%s" % (modul, name))


def lade_index(pfad):
    with gzip.open(pfad, "rb") as fh:
        index = _NurDaten(fh).load()
    if not isinstance(index, dict) or index.get("version") != INDEX_VERSION:
        raise ValueError("Index hat eine andere Version")
    return index


def name_stadt(index, s):
    return index.get("stadt_namen", {}).get(s, s) if s else s


def name_trophaee(index, tid, sprache):
    k = index.get("trophaeen_schluessel", {}).get(tid)
    lok = index.get("lokal", {})
    if k:
        return lok.get(sprache, {}).get(k) or lok.get("en", {}).get(k) or lok.get("de", {}).get(k) or \
            tid.replace("_", " ").title()
    return tid.replace("_", " ").title()


def name_video(index, uid, sprache):
    k = index.get("video_schluessel", {}).get(uid)
    lok = index.get("lokal", {})
    if k:
        n = lok.get(sprache, {}).get(k) or lok.get("en", {}).get(k)
        if n:
            return n
    return index.get("video_tag", {}).get(uid, "?")


_sicht_cache = {}


def sicht_cache_leeren():
    """Nach einem neuen Einlesen: zwischengespeicherte Sichten des alten Index verwerfen."""
    _sicht_cache.clear()


def sicht(index, aktiv):
    key = (id(index), None if aktiv is None else frozenset(aktiv))
    if key in _sicht_cache:
        return _sicht_cache[key]
    tab, req = index["req_tab"], index["req"]

    def ok_req(rid):
        if rid is None:
            return True
        r = tab[rid]
        if r is None:
            return False
        return aktiv is None or r <= aktiv

    ok = lambda o: ok_req(req.get(o))
    # Strassen aufdecken: nur die DLC-Kartendatei zaehlt, nicht die Kennzeichen an Stuecken der Grundkarte.
    # Deren Bedeutung ist unsicher (z. B. galten tausende Balkan-Stuecke als "Krone"); ein aufgedecktes Stueck,
    # das jemand ohne das DLC nicht sieht, ignoriert das Spiel. Bedingungen (Videos, Haendler ...) pruefen weiter alles.
    req_datei = index.get("req_datei", {})
    ok_s = lambda o: ok_req(req_datei.get(o))

    def tr_ok(name):
        d = index["trophaeen_dlc"].get(name, "base")
        return aktiv is None or d == "base" or d in aktiv
    st_ok = lambda s: ok_req(index["stadt_req"].get(s))
    laender = {}
    for land, ld in index["laender"].items():
        ls = [s for s in ld["staedte"] if st_ok(s)]
        alle = [o for o in ld["alle"] if ok_s(o)]
        if not ls and not alle:
            continue
        laender[land] = {
            "id": ld["id"], "staedte": ls,
            "trophaeen": None if ld["trophaeen"] is None else [x for x in ld["trophaeen"] if tr_ok(x)],
            "videos": [o for o in ld["videos"] if ok(o)], "video_stadt": ld["video_stadt"],
            "haendler": sorted({s for s, o in ld["haendler"] if ok(o)}),
            "agenturen": sorted({s for s, o in ld["agenturen"] if ok(o)}),
            "versteckt": [o for o in ld["versteckt"] if ok(o)], "versteckt_stadt": ld["versteckt_stadt"],
            "versteckt_ohne": [o for o in ld.get("versteckt_ohne", []) if ok(o)],
            "alle": alle, "saum": [o for o in ld.get("saum", []) if ok_s(o)],
            "verdacht": [o for o in ld.get("verdacht", []) if ok_s(o)],
        }
    erg = {"laender": laender, "staedte": {s: [o for o in v if ok_s(o)] for s, v in index["staedte"].items()
                                           if st_ok(s)}}
    if len(_sicht_cache) > 8:
        _sicht_cache.clear()
    _sicht_cache[key] = erg
    return erg
