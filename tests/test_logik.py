# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Tests mit einer winzigen, selbst erzeugten Testkarte (keine Spieldaten von SCS).

Aufruf:  python -m unittest discover -s tests -v
"""
import json, os, shutil, struct, sys, tempfile, time, unittest

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HIER))
from kern import aufdecken, kartenindex, regeln, sicherungen, waechter  # noqa: E402
from spiel import defs, dlc, karte, spielstand as sst  # noqa: E402
from system import einzelstart, konfig, pfade, spielsuche, updates  # noqa: E402

U = lambda n: (1 << 62) + n


def _schreibe(inhalt, pfad, modus="w", **kw):
    with open(pfad, modus, **kw) as fh:
        fh.write(inhalt)


def _lies(pfad, modus="r", **kw):
    with open(pfad, modus, **kw) as fh:
        return fh.read()
LAND_ID = 26
FLAG = (LAND_ID << 8) | (LAND_ID << 16)


def item(typ, uid, flags=0, bbox=(0,) * 10, daten=b""):
    return struct.pack("<IQ", typ, uid) + struct.pack("<10f", *bbox) + struct.pack("<IB", flags, 0) + daten + b"\0" * 30


def knoten(uid, x, z, zurueck, vor, fl=0):
    return struct.pack("<Q3i4fQQI", uid, int(x * 256), 0, int(z * 256), 1, 0, 0, 0, zurueck, vor, fl)


def tok(s):
    return struct.pack("<Q", karte.name_zu_token(s))


def baue_testwelt(ordner):
    """Land 'testland' mit zwei Staedten (alpha mit Flaeche, beta mit Flaeche), Haendler, Video,
    versteckter Strasse und normalen Strassen."""
    karte = os.path.join(ordner, "spiel", "base_map", "map", "europe")
    os.makedirs(karte)
    items = [
        item(12, U(1), bbox=(100, 0, 100, 0, 0, 900, 0, 900, 0, 0), daten=tok("alpha")),
        item(12, U(2), bbox=(2000, 0, 2000, 0, 0, 2500, 0, 2500, 0, 0), daten=tok("beta")),
        item(4, U(3), daten=tok("dealer20")),                   # Haendler in alpha
        item(46, U(4), flags=0, daten=struct.pack("<I", 0)),    # Aussichtspunkt
        item(3, U(5), flags=(1 << 16)),                         # versteckte Strasse (ausserhalb)
        item(3, U(6)),                                          # Strasse in alpha
        item(3, U(7)),                                          # Strasse ausserhalb der Staedte
        item(3, U(8)),                                          # Strasse in beta
        item(3, U(9)),                                          # Anschluss der versteckten Strasse
        item(3, U(10), flags=(1 << 16)),                        # verstecktes Einzelstueck ohne Anschluss
        item(12, U(11), flags=3, bbox=(3000, 0, 3000, 0, 0, 3300, 0, 3300, 0, 0), daten=tok("gamma")),  # nur versteckt
    ]
    nodes = [
        knoten(U(100), 150, 150, 0, U(1), FLAG), knoten(U(101), 2100, 2100, 0, U(2), FLAG),
        knoten(U(102), 500, 500, 0, U(3), FLAG), knoten(U(103), 505, 505, U(3), 0, FLAG),
        knoten(U(104), 700, 700, 0, U(4), FLAG),
        knoten(U(105), 1500, 1500, 0, U(5), FLAG), knoten(U(106), 1550, 1520, U(5), U(9), FLAG),
        knoten(U(113), 1600, 1540, U(9), 0, FLAG),
        knoten(U(114), 1700, 1300, 0, U(10), FLAG), knoten(U(115), 1730, 1320, U(10), 0, FLAG),
        knoten(U(116), 3100, 3100, 0, U(11), FLAG),
        knoten(U(107), 300, 300, 0, U(6), FLAG), knoten(U(108), 350, 300, U(6), 0, FLAG),
        knoten(U(109), 1200, 1200, 0, U(7), FLAG), knoten(U(110), 1250, 1250, U(7), 0, FLAG),
        knoten(U(111), 2200, 2200, 0, U(8), FLAG), knoten(U(112), 2250, 2250, U(8), 0, FLAG),
    ]
    with open(os.path.join(karte, "sec+0000+0000.base"), "wb") as fh:
        fh.write(struct.pack("<IIIII", 900, 0, 0, 0, len(items)) + b"".join(items) +
                 struct.pack("<I", len(nodes)) + b"".join(nodes))
    d = os.path.join(ordner, "spiel", "def", "def")
    for u in ("country", "city", "photo_album", "world"):
        os.makedirs(os.path.join(d, u))
    _schreibe(
        "country_data : country.data.testland\n{\n\tcountry_id: %d\n}\n" % LAND_ID, os.path.join(d, "country", "testland.sui"), "w")
    for s, n in (("alpha", "Alphastadt"), ("beta", "Betadorf"), ("gamma", "Gammaweiler")):
        _schreibe(
            'city_data : city.%s\n{\n\tcity_name: "%s"\n\tcountry: testland\n}\n' % (s, n), os.path.join(d, "city", s + ".sui"), "w", encoding="utf-8")
    _schreibe(
        'photo_album_item : album.landmarks.turm\n{\n\tname: "@@landmark_turm@@"\n\tdlc_id: base\n}\n'
        'photo_album_group : album.landmarks.testland\n{\n\tname: "@@algr_testland@@"\n'
        '\titems[]: album.landmarks.turm\n}\n', os.path.join(d, "photo_album", "landmarks.sui"), "w")
    loc = os.path.join(ordner, "spiel", "locale", "locale", "de_de")
    os.makedirs(loc)
    _schreibe(
        'SiiNunit\n{\nlocalization_db : .localization {\n key[]: "landmark_turm"\n val[]: "Großer Turm"\n}\n}\n', os.path.join(loc, "local.sii"), "w", encoding="utf-8")
    return os.path.join(ordner, "spiel"), [os.path.join(ordner, "spiel", x) for x in ("def", "locale")]


def spielstand(besucht, entdeckt=(), videos=(), haendler=(), name="Completionist", garagen=None):
    zeilen = ["SiiNunit", "{", "economy : _nameless.1 {", " discovered_items: %d" % len(entdeckt)]
    zeilen += [" discovered_items[%d]: %d" % (i, o) for i, o in enumerate(entdeckt)]
    zeilen += [" visited_cities: %d" % len(besucht)] + [" visited_cities[%d]: %s" % (i, s)
                                                         for i, s in enumerate(besucht)]
    zeilen += [" discovered_cutscene_items: %d" % len(videos)] + [
        " discovered_cutscene_items[%d]: %d" % (i, o) for i, o in enumerate(videos)]
    zeilen += [" unlocked_dealers: %d" % len(haendler)] + [" unlocked_dealers[%d]: %s" % (i, s)
                                                            for i, s in enumerate(haendler)]
    zeilen += [" unlocked_recruitments: 0", "}"]
    for stadt, stufe in (garagen or {}).items():
        zeilen += ["", "garage : garage.%s {" % stadt, " vehicles: 0", " drivers: 0", " trailers: 0",
                   " status: %d" % stufe, " profit_log: _nameless.1", " productivity: 0", "}"]
    zeilen += ["}", ""]
    return "\r\n".join(zeilen)


class Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="completionist_test_")
        # Datenordner der Tests im Temp-Ordner (nie im echten Benutzerordner)
        cls._localappdata = os.environ.get("LOCALAPPDATA")
        os.environ["LOCALAPPDATA"] = os.path.join(cls.tmp, "localappdata")
        karte, defs = baue_testwelt(cls.tmp)
        cls.index = kartenindex.baue_index(karte, defs)
        cls.ans = kartenindex.sicht(cls.index, None)

    @classmethod
    def tearDownClass(cls):
        if cls._localappdata is None:
            os.environ.pop("LOCALAPPDATA", None)
        else:
            os.environ["LOCALAPPDATA"] = cls._localappdata
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def neuer_ordner(self, name):
        """Eigener, leerer Ordner je Test (Tests beeinflussen sich nicht ueber gemeinsame Dateien)."""
        p = os.path.join(self.tmp, "%s_%s" % (self._testMethodName, name))
        shutil.rmtree(p, ignore_errors=True)
        os.makedirs(p)
        return p

    def test_index(self):
        ld = self.index["laender"]["testland"]
        self.assertEqual(ld["staedte"], ["alpha", "beta"])  # gamma hat nur versteckte Flaechen
        self.assertEqual(self.index["nicht_besuchbar"], ["gamma"])
        self.assertEqual([s for s, _ in ld["haendler"]], ["alpha"])
        self.assertEqual(len(ld["videos"]), 1)
        self.assertEqual(ld["versteckt"], [U(5)])           # U(10) ohne Anschluss zaehlt nicht
        self.assertIn(U(10), ld["alle"])                     # wird beim kompletten Land aber aufgedeckt
        self.assertIn(U(10), ld["alle"])                       # Einzelstueck: aufdecken ja, Bedingung nein
        self.assertNotIn(U(10), ld["versteckt"])
        self.assertIn(U(6), self.index["staedte"]["alpha"])
        self.assertNotIn(U(7), self.index["staedte"]["alpha"])
        self.assertEqual(kartenindex.name_stadt(self.index, "alpha"), "Alphastadt")
        self.assertEqual(kartenindex.name_trophaee(self.index, "turm", "de"), "Großer Turm")

    def test_stadt_aufdecken(self):
        text = spielstand(["alpha"])
        neu, st, la, _ = aufdecken.bearbeite(text, self.ans, set(), regeln.STANDARD_REGELN)
        f = regeln.Fortschritt(neu, set())
        self.assertEqual(st, ["alpha"])
        self.assertEqual(la, [])
        self.assertIn(U(6), f.entdeckt)
        self.assertNotIn(U(7), f.entdeckt)
        self.assertNotIn(U(5), f.entdeckt)
        self.assertIn("\r\n", neu)                      # Zeilenenden bleiben erhalten
        self.assertEqual(aufdecken.bearbeite(neu, self.ans, set(), regeln.STANDARD_REGELN)[0], None)

    def test_land_braucht_alles(self):
        alles = dict(besucht=["alpha", "beta"], videos=[U(4)], haendler=["alpha"])
        for weglassen in ("besucht", "videos", "haendler", "album"):
            kw = dict(alles)
            album = {"turm"}
            if weglassen == "album":
                album = set()
            else:
                kw[weglassen] = kw[weglassen][:-1]
            neu, st, la, _ = aufdecken.bearbeite(spielstand(entdeckt=[U(5)], **kw), self.ans, album,
                                             regeln.STANDARD_REGELN)
            self.assertEqual(la, [], weglassen)

    def test_versteckt_modi(self):
        kw = dict(besucht=["alpha", "beta"], videos=[U(4)], haendler=["alpha"])
        r = lambda an: {"bedingungen": dict(regeln.STANDARD_REGELN["bedingungen"], versteckt=an)}
        # Haken an: versteckte Strasse U(5) muss gefahren sein
        neu, _, la, _ = aufdecken.bearbeite(spielstand(**kw), self.ans, {"turm"}, r(True))
        self.assertEqual(la, [])
        neu, _, la, _ = aufdecken.bearbeite(spielstand(entdeckt=[U(5)], **kw), self.ans, {"turm"}, r(True))
        self.assertEqual(la, ["testland"])                    # U(10) muss dafuer nicht gefahren sein
        self.assertIn(U(10), regeln.Fortschritt(neu, set()).entdeckt)
        # Haken aus (Standard): zaehlt nicht, beim kompletten Land wird alles aufgedeckt
        self.assertFalse(regeln.STANDARD_REGELN["bedingungen"]["versteckt"])
        neu, _, la, _ = aufdecken.bearbeite(spielstand(**kw), self.ans, {"turm"}, regeln.STANDARD_REGELN)
        f = regeln.Fortschritt(neu, set())
        self.assertEqual(la, ["testland"])
        for o in (U(5), U(7), U(10)):
            self.assertIn(o, f.entdeckt)

    def test_regeln_aus_einstellungen(self):
        """Fehlende Bedingungen = Standard, unbekannte werden ignoriert."""
        self.assertFalse(regeln.regeln_aus({})["bedingungen"]["versteckt"])
        neu = regeln.regeln_aus({"bedingungen": {"versteckt": True, "garage": False, "gibtsnicht": True}})
        self.assertTrue(neu["bedingungen"]["versteckt"])
        self.assertFalse(neu["bedingungen"]["garage"])
        self.assertTrue(neu["bedingungen"]["staedte"])
        self.assertNotIn("gibtsnicht", neu["bedingungen"])

    def test_garage_hauptstadt(self):
        alles = dict(besucht=["alpha", "beta"], videos=[U(4)], haendler=["alpha"], entdeckt=[U(5)])
        r = regeln.STANDARD_REGELN
        # alpha ist keine Hauptstadt: Garage entfaellt
        _, _, la, _ = aufdecken.bearbeite(spielstand(**alles), self.ans, {"turm"}, r)
        self.assertEqual(la, ["testland"])
        regeln.HAUPTSTAEDTE.add("alpha")
        try:
            for stufe, erwartet in ((0, []), (1, []), (2, []), (3, ["testland"])):
                _, _, la, _ = aufdecken.bearbeite(spielstand(garagen={"alpha": stufe}, **alles), self.ans, {"turm"}, r)
                self.assertEqual(la, erwartet, stufe)
            f = regeln.Fortschritt(spielstand(garagen={"alpha": 2}, **alles), {"turm"})
            fehlt = regeln.land_fehlt(self.ans["laender"]["testland"], f, r)
            self.assertEqual(fehlt, {"garage": ("alpha", 2)})
            aus = {"bedingungen": dict(r["bedingungen"], garage=False)}
            self.assertEqual(regeln.land_fehlt(self.ans["laender"]["testland"], f, aus), {})
            alt = regeln.stand(f, self.ans, r)
            neu = regeln.stand(regeln.Fortschritt(spielstand(garagen={"alpha": 3}, **alles), {"turm"}), self.ans, r)
            self.assertEqual(regeln.neu_seit(alt, neu)["testland"]["garage"], "alpha")
            self.assertTrue(neu["testland"]["erledigt"])
        finally:
            regeln.HAUPTSTAEDTE.discard("alpha")

    def test_bedingungen_abschaltbar(self):
        r = {"bedingungen": {"staedte": True, "trophaeen": False, "videos": False, "fragezeichen": False}}
        _, _, la, _ = aufdecken.bearbeite(spielstand(["alpha", "beta"]), self.ans, set(), r)
        self.assertEqual(la, ["testland"])
        r["bedingungen"]["staedte"] = False
        _, _, la, _ = aufdecken.bearbeite(spielstand([]), self.ans, set(), r)
        self.assertEqual(la, [], "ohne besuchte Stadt nie ein Land")

    def test_waechter_nur_completionist(self):
        prof = os.path.join(self.tmp, "profil")
        for nr, name in (("1", "Completionist"), ("2", "Meine Tour"), ("3", "Completionist B"),
                         ("autosave", "Autosave")):
            o = os.path.join(prof, "save", nr)
            os.makedirs(o, exist_ok=True)
            _schreibe(spielstand(["alpha"]), os.path.join(o, "game.sii"), "w", newline="")
            _schreibe('SiiNunit\n{\nsave_container : _n {\n name: %s\n}\n}\n'
                                                         % (name if nr == "1" else '"%s"' % name), os.path.join(o, "info.sii"), "w")
        daten = os.path.join(self.tmp, "daten")
        os.makedirs(daten, exist_ok=True)
        e = {"praefix": "Completionist"}
        w = waechter.Waechter(lambda: [prof], self.index, lambda: e, daten)
        evs = w.schritt()
        plaetze = [x for x in evs if x["typ"] == "plaetze"][0]["plaetze"]
        self.assertEqual(sorted(p[2] for p in plaetze), ["Completionist", "Completionist B"])
        gesp = [x for x in evs if x["typ"] == "gespeichert"]
        self.assertEqual(len(gesp), 2)
        self.assertTrue(all(x["erstes_mal"] and x["geschrieben"] for x in gesp))
        for nr in ("2", "autosave"):
            self.assertEqual(_lies(os.path.join(prof, "save", nr, "game.sii"), newline=""),
                             spielstand(["alpha"]))
        self.assertEqual([x for x in w.schritt() if x["typ"] == "gespeichert"], [])
        # Rueckgaengig
        key = [p[0] for p in plaetze if p[2] == "Completionist"][0]
        sich = w.sich.liste(key)
        self.assertEqual(len(sich), 1)
        self.assertTrue(w.zurueckholen(key, sich[0][1]))
        self.assertEqual(_lies(os.path.join(prof, "save", "1", "game.sii"), newline=""),
                         spielstand(["alpha"]))
        # Neustart des Programms: nichts doppelt, Zustand bleibt
        w2 = waechter.Waechter(lambda: [prof], self.index, lambda: e, daten)
        self.assertEqual([x for x in w2.schritt() if x["typ"] == "gespeichert" and x["geschrieben"]], [])

    def test_neustart_merkt_letzten_stand(self):
        """Was zwischen zwei Programmstarts passiert (z. B. Video vor einem Update), wird trotzdem als neu gemeldet."""
        prof = os.path.join(self.tmp, "profil_neustart")
        o = os.path.join(prof, "save", "1")
        os.makedirs(o, exist_ok=True)
        _schreibe('SiiNunit\n{\nsave_container : _n {\n name: Completionist\n}\n}\n', os.path.join(o, "info.sii"), "w")
        g = os.path.join(o, "game.sii")
        _schreibe(spielstand(["alpha"]), g, "w", newline="")
        daten = os.path.join(self.tmp, "daten_neustart")
        os.makedirs(daten, exist_ok=True)
        e = {"praefix": "Completionist"}
        w = waechter.Waechter(lambda: [prof], self.index, lambda: e, daten)
        w.schritt()
        self.assertTrue(os.path.exists(os.path.join(daten, "letzter_stand.json")))
        # Programm aus; im Spiel Video angesehen und gespeichert; Programm wieder an
        _schreibe(spielstand(["alpha"], videos=[U(4)]), g, "w", newline="")
        w2 = waechter.Waechter(lambda: [prof], self.index, lambda: e, daten)
        with self.assertLogs("completionist", "INFO") as protokoll:
            gesp = [x for x in w2.schritt() if x["typ"] == "gespeichert"]
        self.assertTrue(any("aktive Mods: keine" in z for z in protokoll.output))
        self.assertEqual(len(gesp), 1)
        self.assertEqual(gesp[0]["neu"], {"testland": {"videos": [U(4)]}})
        # kaputte Datei: kein Absturz, nur kein Vergleich
        _schreibe("{kaputt", os.path.join(daten, "letzter_stand.json"), "w")
        waechter.Waechter(lambda: [prof], self.index, lambda: e, daten).schritt()

    def test_sprachdatei_paare(self):
        """Eine ungewoehnliche Zeile darf die folgenden Namen nicht verschieben."""
        text = "\n".join([
            "SiiNunit", "{", "localization_db : .localization {",
            ' key[]: "landmark_brancaccio"', ' val[]: "Burg Brancaccio"',
            ' key[]: "landmark_ohne_text"',                       # Schluessel ohne Text
            ' key[]: landmark_etna', ' val[]: \u00c4tna',              # ohne Anfuehrungszeichen
            ' key[]: "landmark_zitat"', ' val[]: "Der \\"gro\u00dfe\\" Turm"',
            ' key[]: "landmark_favazzina"', ' val[]: "Favazzina-Br\u00fccke"',
            "}", "}"])
        paare = dict(defs.lokal_paare(text))
        self.assertEqual(paare["landmark_brancaccio"], "Burg Brancaccio")
        self.assertEqual(paare["landmark_etna"], "\u00c4tna")
        self.assertEqual(paare["landmark_zitat"], 'Der "gro\u00dfe" Turm')
        self.assertEqual(paare["landmark_favazzina"], "Favazzina-Br\u00fccke")
        self.assertNotIn("landmark_ohne_text", paare)
        o = os.path.join(self.tmp, "lok", "locale", "de_de")
        os.makedirs(o, exist_ok=True)
        _schreibe(text, os.path.join(o, "local.sii"), "w", encoding="utf-8")
        lok = defs.lies_lokal([os.path.join(self.tmp, "lok")], {"landmark_etna", "landmark_favazzina"})
        self.assertEqual(lok["de"], {"landmark_etna": "\u00c4tna", "landmark_favazzina": "Favazzina-Br\u00fccke"})

    def test_mod_warnungen(self):
        mw = dlc.mod_warnungen
        self.assertEqual(mw([]), [])
        self.assertEqual(mw(["Country Name Map", "Sound Fixes Pack"]),
                         [("kartenmod_vielleicht", "Country Name Map")])
        self.assertEqual(mw(["ProMods Europe", "Country Name Map"]),
                         [("kartenmod", "ProMods Europe"), ("kartenmod_vielleicht", "Country Name Map")])
        self.assertEqual(mw(["RusMap", "Road Connection"]), [("kartenmod", "RusMap, Road Connection")])
        self.assertEqual(mw(["Real Fuel Prices"]), [("mods", "Real Fuel Prices")])
        # schon gemeldet: weiche Hinweise nicht noch einmal, bekannte Kartenmods immer
        self.assertEqual(mw(["Country Name Map", "Real Fuel Prices"], {"Country Name Map", "Real Fuel Prices"}), [])
        self.assertEqual(mw(["Country Name Map", "Neue Mod"], {"Country Name Map"}), [("mods", "Neue Mod")])
        self.assertEqual(mw(["ProMods Europe"], {"ProMods Europe"}), [("kartenmod", "ProMods Europe")])

    def test_neuere_version_uebernimmt(self):
        """Laeuft eine aeltere Version, beendet sie sich und die neue startet; gleiche Version -> nach vorn holen."""
        import socket
        import time as zeit
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        alt_port, alt_version = einzelstart.INSTANZ_PORT, einzelstart.VERSION
        einzelstart.INSTANZ_PORT = port
        try:
            ereignis = []
            einzelstart.VERSION = "1.0.0"
            alt = einzelstart.EineInstanz(lambda: ereignis.append("zeigen"), lambda: ereignis.append("beendet"))
            self.assertTrue(alt.bin_erste())
            self.assertFalse(einzelstart.EineInstanz(lambda: None, lambda: None).bin_erste())     # gleiche Version
            einzelstart.VERSION = "0.9.9"
            self.assertFalse(einzelstart.EineInstanz(lambda: None, lambda: None).bin_erste())     # aeltere Version
            zeit.sleep(.3)
            self.assertEqual(ereignis, ["zeigen", "zeigen"])
            einzelstart.VERSION = "1.0.1"
            neu = einzelstart.EineInstanz(lambda: None, lambda: None)
            t0 = zeit.time()
            self.assertTrue(neu.bin_erste())
            self.assertLess(zeit.time() - t0, 10)
            zeit.sleep(.3)
            self.assertIn("beendet", ereignis)
            self.assertIsNotNone(neu.sock)                                                  # neue hat den Port
            neu.schliessen()
            alt.schliessen()
        finally:
            einzelstart.INSTANZ_PORT, einzelstart.VERSION = alt_port, alt_version

    def test_landname_gross_geschrieben(self):
        """In den Spieldaten steht bei Pecs 'Hungary' statt 'hungary'; Pecs muss trotzdem zu Ungarn zaehlen."""
        o = os.path.join(self.tmp, "defs_gross", "def", "city")
        os.makedirs(o, exist_ok=True)
        _schreibe(
            "SiiNunit\n{\ncity_data : city.pecs {\n city_name: \"P\u00e9cs\"\n country: Hungary\n}\n"
            "city_data : city.szeged {\n city_name: \"Szeged\"\n country: hungary\n}\n"
            "country_data : country.data.Hungary {\n country_id: 13\n}\n}\n", os.path.join(o, "hu.sii"), "w", encoding="utf-8")
        d = defs.lies_defs_voll([os.path.join(self.tmp, "defs_gross")])
        self.assertEqual(d["staedte"], {"pecs": "hungary", "szeged": "hungary"})
        self.assertEqual(d["laender"], {"hungary": 13})

    def test_unvollstaendiger_spielstand(self):
        """Halb geschriebene Datei wird nicht bearbeitet; Ergebnis darf nie kuerzer als das Gelesene sein."""
        voll = spielstand(["alpha"])
        self.assertTrue(sst.spielstand_vollstaendig(voll))
        self.assertFalse(sst.spielstand_vollstaendig(voll[: len(voll) // 2]))
        self.assertFalse(sst.spielstand_vollstaendig(voll.rstrip()[:-1]))
        prof = os.path.join(self.tmp, "profil_halb")
        o = os.path.join(prof, "save", "1")
        os.makedirs(o, exist_ok=True)
        _schreibe('SiiNunit\n{\nsave_container : _n {\n name: Completionist\n}\n}\n', os.path.join(o, "info.sii"), "w")
        g = os.path.join(o, "game.sii")
        halb = voll[: len(voll) // 2]
        _schreibe(halb, g, "w", newline="")
        daten = os.path.join(self.tmp, "daten_halb")
        os.makedirs(daten, exist_ok=True)
        w = waechter.Waechter(lambda: [prof], self.index, lambda: {"praefix": "Completionist"}, daten)
        evs = [e for e in w.schritt() if e["typ"] in ("gespeichert", "fehler")]
        self.assertEqual([(e["typ"], e["art"]) for e in evs], [("fehler", "unvollstaendig")])   # einmal gemeldet
        self.assertEqual(w.schritt(), [])                            # nicht alle paar Sekunden erneut
        self.assertEqual(_lies(g, newline=""), halb)          # unveraendert

    def test_klammer_in_namen(self):
        """Eine geschweifte Klammer in einem Text (z. B. Firmenname) darf den Stand nicht unvollstaendig machen."""
        voll = spielstand(["alpha"]).replace("economy : _nameless.1 {",
                                             'economy : _nameless.1 {\r\n name: "Fa{rm \\" {"')
        self.assertTrue(sst.spielstand_vollstaendig(voll))
        self.assertFalse(sst.spielstand_vollstaendig(voll.rstrip()[:-1]))

    def test_update_ohne_vorabversionen(self):
        """Pre-releases (z. B. ein Pruef-Build) und Entwuerfe werden nie als Update angeboten."""
        rel = [{"tag_name": "v1.1.0", "draft": False, "prerelease": True},
               {"tag_name": "v1.0.0", "draft": False, "prerelease": False},
               {"tag_name": "v1.2.0", "draft": True, "prerelease": False}]
        self.assertEqual(updates.neueste_version(rel)["tag_name"], "v1.0.0")
        self.assertIsNone(updates.neueste_version([]))

    def test_versionsvergleich(self):
        from system.version import version_tupel as v
        self.assertLess(v("0.3.0-rc1"), v("0.3.0"))             # wer die rc hat, bekommt die fertige angeboten
        self.assertLess(v("0.3.0-rc1"), v("0.3.0-rc2"))
        self.assertLess(v("v0.2.1"), v("0.3.0-beta"))
        self.assertEqual(v("1.0"), v("1.0.0"))
        self.assertEqual(v("v0.3.0"), v("0.3.0"))
        self.assertFalse(v("kein-tag"))

    def test_download_nur_von_github(self):
        from system import netz
        self.assertTrue(netz.adresse_erlaubt("https://api.github.com/repos/x/y/releases"))
        self.assertTrue(netz.adresse_erlaubt("https://github.com/x/y/releases/download/v1/a.exe"))
        self.assertTrue(netz.adresse_erlaubt("https://release-assets.githubusercontent.com/a"))
        for url in ("http://github.com/x", "https://github.com.boese.de/x", "https://boese.de/github.com",
                    "file:///C:/x.exe", "", None):
            self.assertFalse(netz.adresse_erlaubt(url), url)
        with self.assertRaises(RuntimeError):
            netz._hole("https://boese.de/setup.exe", 10)

    def test_sicherungen_begrenzt_erste_bleibt(self):
        o = self.neuer_ordner("sich")
        s = sicherungen.Sicherungen(o, behalten=3)
        q = os.path.join(o, "q.sii")
        for i in range(5):
            _schreibe("stand %d" % i, q, "w")
            s.anlegen("p/1", q, {"staedte": [str(i)]})
        liste = s.liste("p/1")
        self.assertEqual(len(liste), 4)                               # 3 rotierende + die allererste
        self.assertEqual(_lies(liste[-1][1]), "stand 0")
        self.assertTrue(liste[-1][2].get("erste"))

    def test_gleiche_sicherung_nicht_doppelt(self):
        """Ist der Stand unveraendert (z. B. wiederholter Fehlversuch), entsteht keine weitere Kopie."""
        o = self.neuer_ordner("sich")
        s = sicherungen.Sicherungen(o, behalten=3)
        q = os.path.join(o, "q.sii")
        _schreibe("gleich", q, "w")
        pfade_neu = [s.anlegen("p/1", q, {"nr": i}) for i in range(5)]
        self.assertEqual(len(s.liste("p/1")), 1)
        self.assertEqual([neu for _, neu in pfade_neu], [True, False, False, False, False])

    def test_sicherungen_uhr_springt_zurueck(self):
        """A1: Springt die Uhr zurueck (Ende der Sommerzeit), bleibt die neuere Sicherung vorn, es entsteht keine
        doppelte Kopie, und die Rotation loescht die aeltesten. Alte Sicherungen ohne Nummer bleiben dahinter."""
        o = self.neuer_ordner("sich")
        s = sicherungen.Sicherungen(o, behalten=2)
        q = os.path.join(o, "q.sii")
        echt = time.strftime
        uhr = ["2026-10-25 02:50:00"]

        def falsche_uhr(fmt, t=None):
            if t is not None:
                return echt(fmt, t)
            st = time.strptime(uhr[0], "%Y-%m-%d %H:%M:%S")
            return echt(fmt, st)
        # eine Sicherung aus 0.3.0 (ohne laufende Nummer), zeitlich "spaeter" als alles Folgende
        d = s._dir("p/1")
        _schreibe("alt", os.path.join(d, "20261025-025900.sii"), "w")
        _schreibe('{"zeit": "2026-10-25 02:59:00", "erste": true}', os.path.join(d, "20261025-025900.json"), "w")
        sicherungen.time.strftime = falsche_uhr
        try:
            for stand, zeit in (("A", "2026-10-25 02:50:00"), ("B", "2026-10-25 02:10:00"),
                                ("C", "2026-10-25 02:05:00")):
                uhr[0] = zeit
                _schreibe(stand, q, "w")
                self.assertTrue(s.anlegen("p/1", q, {})[1])
            liste = s.liste("p/1")
            self.assertEqual([_lies(e[1]) for e in liste], ["C", "B", "alt"])   # A rotiert weg, nicht B
            self.assertFalse(s.anlegen("p/1", q, {})[1])                         # C ist die neueste: keine Kopie
        finally:
            sicherungen.time.strftime = echt

    def test_schreibfehler_verdraengt_keine_sicherungen(self):
        """Gesperrte game.sii (Virenscanner, Cloud): keine Sicherungsflut, Fehler nur einmal, Spielstand bleibt."""
        prof = self.neuer_ordner("profil")
        o = os.path.join(prof, "save", "1")
        os.makedirs(o)
        _schreibe('SiiNunit\n{\nsave_container : _n {\n name: Completionist\n}\n}\n', os.path.join(o, "info.sii"), "w")
        g = os.path.join(o, "game.sii")
        daten = self.neuer_ordner("daten")
        w = waechter.Waechter(lambda: [prof], self.index, lambda: {"praefix": "Completionist"}, daten)
        key = "%s/1" % os.path.basename(prof)
        # drei echte Sicherungen aus frueheren Staenden
        for i in range(3):
            _schreibe(spielstand(["alpha"]) + " " * i, g, "w", newline="")
            w.sich.anlegen(key, g, {"art": "frueher", "nr": i})
        vorher = sorted(p for _, p, _ in w.sich.liste(key))
        _schreibe(spielstand(["alpha"]), g, "w", newline="")
        inhalt = _lies(g, newline="")
        alt = waechter.atomar_schreiben

        def gesperrt(*a, **kw):
            raise PermissionError(13, "gesperrt")
        waechter.atomar_schreiben = gesperrt
        try:
            evs = []
            for _ in range(25):
                evs += [e for e in w.schritt() if e["typ"] == "fehler"]
        finally:
            waechter.atomar_schreiben = alt
        self.assertEqual([e["art"] for e in evs], ["schreiben"])        # einmal gemeldet, nicht 25-mal
        self.assertEqual(sorted(p for _, p, _ in w.sich.liste(key)), vorher)   # alte Sicherungen alle da
        self.assertEqual(_lies(g, newline=""), inhalt)           # Spielstand unveraendert
        self.assertFalse(os.path.exists(g + ".neu"))
        # beim naechsten Speichern klappt es
        _schreibe(" ", g, "a", newline="")
        self.assertTrue(any(e["typ"] == "gespeichert" and e["geschrieben"] for e in w.schritt()))

    def test_spiel_speichert_waehrend_bearbeitung(self):
        """Speichert das Spiel zwischen Lesen und Schreiben neu, wird der neuere Stand nicht ueberschrieben."""
        prof = self.neuer_ordner("profil")
        o = os.path.join(prof, "save", "1")
        os.makedirs(o)
        _schreibe('SiiNunit\n{\nsave_container : _n {\n name: Completionist\n}\n}\n', os.path.join(o, "info.sii"), "w")
        g = os.path.join(o, "game.sii")
        _schreibe(spielstand(["alpha"]), g, "w", newline="")
        w = waechter.Waechter(lambda: [prof], self.index, lambda: {"praefix": "Completionist"}, self.neuer_ordner("d"))
        neuer = spielstand(["alpha", "beta"], name="neu").replace("unlocked_recruitments: 0",
                                                                  "unlocked_recruitments: 0\r\n money_account: 4242")
        alt = waechter.bearbeite

        def bearbeite_und_spiel_speichert(*a, **kw):
            erg = alt(*a, **kw)
            _schreibe(neuer, g, "w", newline="")
            os.utime(g, (time.time() + 5, time.time() + 5))
            return erg
        waechter.bearbeite = bearbeite_und_spiel_speichert
        try:
            w.schritt()
        finally:
            waechter.bearbeite = alt
        self.assertEqual(_lies(g, newline=""), neuer)          # der neuere Stand ist noch da
        self.assertEqual(w.sich.liste("%s/1" % os.path.basename(prof)), [])
        evs = w.schritt()                                              # naechster Durchlauf bearbeitet ihn
        self.assertTrue(any(e["typ"] == "gespeichert" for e in evs))
        self.assertIn("money_account: 4242", _lies(g, newline=""))

    def test_zurueckholen_ohne_platz(self):
        w = waechter.Waechter(lambda: [], self.index, lambda: {"praefix": "Completionist"}, self.neuer_ordner("d"))
        self.assertFalse(w.zurueckholen("weg/1", os.path.join(self.tmp, "gibt_es_nicht.sii")))

    def test_neu_text_protokoll(self):
        z = regeln.neu_text({"spain": {"trophaeen": ["landmarks.madrid"], "staedte": ["madrid"]},
                            "iceland": {"versteckt": 3, "garage": "reykjavik"}})
        self.assertIn("spain: Staedte=[madrid] Trophaeen=[landmarks.madrid]", z)
        self.assertIn("iceland: Versteckte Strassen=3 Garage gross=reykjavik", z)
        # Videos stehen als Zahlen im Spielstand
        self.assertIn("Videos=[123, 456]", regeln.neu_text({"spain": {"videos": [123, 456]}}))

    def test_verschluesselter_spielstand(self):
        """ScsC (AES + zlib) wird gelesen; BSII und Unbekanntes geben einen klaren Fehler."""
        import zlib
        try:
            from Crypto.Cipher import AES
            from Crypto.Util.Padding import pad
        except ImportError:
            if os.environ.get("COMPLETIONIST_CI"):                     # im Bau muss der Test laufen
                raise
            self.skipTest("pycryptodome fehlt")
        text = spielstand(["alpha"])
        iv = bytes(range(16))
        daten = AES.new(sst.SII_KEY, AES.MODE_CBC, iv).encrypt(pad(zlib.compress(text.encode("utf-8")), 16))
        roh = b"ScsC" + bytes(32) + iv + struct.pack("<I", len(text)) + daten
        p = os.path.join(self.tmp, "verschluesselt.sii")
        _schreibe(roh, p, "wb")
        self.assertEqual(sst.lese_spielstand(p), text)
        for kopf, art in ((b"BSII" + bytes(20), "binaer"), (b"irgendwas", "unbekannt")):
            _schreibe(kopf, p, "wb")
            with self.assertRaises(sst.SpielstandFehler) as f:
                sst.lese_spielstand(p)
            self.assertEqual(f.exception.art, art)

    def test_garagen_und_firmen(self):
        text = spielstand(["alpha"], garagen={"alpha": 3, "beta": 1})
        self.assertEqual(sst.lies_garagen(text), {"alpha": 3, "beta": 1})
        firmen = ("SiiNunit\n{\ncompany : company.volatile.aaa.alpha {\n discovered: false\n}\n"
                  "company : company.volatile.bbb.beta {\n discovered: false\n}\n"
                  "company : company.volatile.ccc.alpha {\n discovered: true\n}\n}\n")
        neu, n = sst.firmen_aufdecken(firmen, ["alpha"])
        self.assertEqual(n, 1)
        self.assertIn("aaa.alpha {\n discovered: true", neu)
        self.assertIn("bbb.beta {\n discovered: false", neu)        # andere Stadt bleibt
        self.assertEqual(len(neu), len(firmen) - 1)                 # nur false -> true

    def test_sicherungen_behalten(self):
        o = self.neuer_ordner("sicherungen")
        g = os.path.join(o, "sich_game.sii")
        sich = sicherungen.Sicherungen(o, behalten=10)
        for i in range(13):
            _schreibe("SiiNunit\n{\n%d\n}\n" % i, g, "w")
            sich.anlegen("profil/1", g, {"art": "test", "nr": i})
        liste = sich.liste("profil/1")
        self.assertEqual(len(liste), 11)                             # 10 + die allererste
        self.assertEqual(liste[0][2]["nr"], 12)                      # neueste zuerst
        self.assertEqual(liste[-1][2]["nr"], 0)
        self.assertEqual(len([f for f in os.listdir(os.path.join(o, "profil__1")) if f.endswith(".json")]), 11)

    def test_aelteste_sicherung_zurueckholen(self):
        # Sind alle Plaetze voll, darf das Sichern vor dem Zurueckholen die gewaehlte (aelteste) nicht loeschen
        o = os.path.join(self.tmp, "sich_voll")
        g = os.path.join(self.tmp, "sich_voll_game.sii")
        sich = sicherungen.Sicherungen(o, behalten=20)
        for i in range(20):
            _schreibe("stand %d" % i, g, "w")
            sich.anlegen("p/1", g, {"art": "test", "nr": i})
        aelteste = sich.liste("p/1")[-1][1]
        self.assertEqual(_lies(aelteste), "stand 0")
        _schreibe("jetzt", g, "w")
        sich.anlegen("p/1", g, {"art": "vor_zurueckholen"}, schonen=aelteste)
        self.assertTrue(os.path.isfile(aelteste))
        self.assertEqual(sicherungen.Sicherungen(o).behalten, 20)

    def test_eintrag_ueber_begrenzung(self):
        # Ein Verweis auf die ID mit zufaellig gueltiger Typnummer davor darf den echten Eintrag nicht verdecken
        uid = U(42)
        verweis = struct.pack("<IQ", 6, uid) + struct.pack("<10f", *([5.0e6] * 10)) + b"\0" * 20
        echt = item(3, uid, bbox=(90, 0, 190, 0, 0, 110, 0, 210, 0, 0))
        d = b"\0" * 20 + verweis + echt
        q, erster = karte.waehle_eintrag(d, uid, [(100.0, 200.0)], len(d))
        self.assertEqual(struct.unpack_from("<I", d, q - 4)[0], 3)
        self.assertEqual(struct.unpack_from("<I", d, erster - 4)[0], 6)
        # ist der erste Treffer schon eine Strasse, bleibt er, auch wenn spaeter etwas anderes passt
        garage = struct.pack("<IQ", 22, uid) + struct.pack("<10f", 90, 0, 190, 0, 0, 110, 0, 210, 0, 0) + b"\0" * 20
        d3 = b"\0" * 20 + item(3, uid) + garage
        q3, _ = karte.waehle_eintrag(d3, uid, [(100.0, 200.0)], len(d3))
        self.assertEqual(struct.unpack_from("<I", d3, q3 - 4)[0], 3)
        # passt keine Begrenzung, bleibt es beim ersten Treffer
        q2, _ = karte.waehle_eintrag(d, uid, [(9000.0, 9000.0)], len(d))
        self.assertEqual(q2, erster)

    def test_kennzeichen_nur_fuer_bedingungen(self):
        # Stueck 1: Grundkarte mit Kennzeichen "krone" -> wird trotzdem aufgedeckt
        # Stueck 2: aus der DLC-Kartendatei eut2_fr -> ohne das DLC nicht; Video 3 mit Kennzeichen -> keine Bedingung
        idx = {"req_tab": [frozenset({"krone"}), frozenset({"eut2_fr"})], "req": {1: 0, 2: 1, 3: 0},
               "req_datei": {2: 1}, "trophaeen_dlc": {}, "stadt_req": {}, "staedte": {"a": [1, 2]},
               "laender": {"x": {"id": 1, "staedte": ["a"], "trophaeen": None, "videos": [3], "video_stadt": {},
                                 "haendler": [], "agenturen": [], "versteckt": [], "versteckt_stadt": {},
                                 "alle": [1, 2], "saum": [], "verdacht": []}}}
        a = kartenindex.sicht(idx, set())
        self.assertEqual(a["laender"]["x"]["alle"], [1])
        self.assertEqual(a["laender"]["x"]["videos"], [])
        self.assertEqual(a["staedte"]["a"], [1])
        b = kartenindex.sicht(idx, {"eut2_fr", "krone"})
        self.assertEqual(b["laender"]["x"]["alle"], [1, 2])
        self.assertEqual(b["laender"]["x"]["videos"], [3])

    def test_meldung_kennung_und_bericht(self):
        from system import bericht
        import random, zipfile
        k = bericht.neue_kennung("F", jetzt=time.mktime((2026, 12, 12, 14, 0, 0, 0, 0, -1)), zufall=random.Random(1))
        self.assertRegex(k, r"^F261212-[ACDEFHJKMNPRTUVWXY]{6}$")
        self.assertEqual(bericht.betreff(k), "Completionist – %s; v%s" % (k, bericht.VERSION))
        self.assertIn("completionist%40kainzbach.com", bericht.mail_url("a b", "c").replace("@", "%40"))
        stand = os.path.join(self.tmp, "stand_game.sii")
        _schreibe("SiiNunit", stand, "w")
        p = bericht.problembericht(os.path.join(self.tmp, "berichte"), "Text", k, (stand, [stand]))
        self.assertTrue(p.endswith("Completionist_%s.zip" % k))
        namen = zipfile.ZipFile(p).namelist()
        self.assertIn("spielstand/aktuell_game.sii", namen)
        self.assertIn("system.txt", namen)

    def test_verdaechtige(self):
        # 2 = 'Gebaeude' teilt einen Knoten mit Strasse 1 -> verdaechtig; Schild 3 haengt an nichts -> nicht
        k = {"typen": {1: 3, 2: 2, 3: 36, 4: 2}, "pos": {1: [(0, 0)], 2: [(1, 1)], 3: [(2, 2)], 4: [(3, 3)]},
             "kanten": {(1, 2), (4, 3)}}
        self.assertEqual(kartenindex._verdaechtige(k), {2})

    def test_karten_diagnose(self):
        karte, defs = baue_testwelt(os.path.join(self.tmp, "diag"))
        zeilen = []
        kartenindex.baue_index(karte, defs, diagnose=zeilen)
        text = "\n".join(zeilen)
        self.assertIn("== Objektarten ==", text)
        self.assertIn("== Objekte je Land ==", text)
        self.assertNotIn("Diagnose fehlgeschlagen", text)

    def test_grenzsaum(self):
        # A1-A2 gehoeren zu Land 1, B1..B5 zu Land 2 als Kette: Saum = 3 Schritte hinter der Grenze
        nachbarn = {"A1": {"A2"}, "A2": {"A1", "B1"}, "B1": {"A2", "B2"}, "B2": {"B1", "B3"},
                    "B3": {"B2", "B4"}, "B4": {"B3", "B5"}, "B5": {"B4"}}
        land_von = {"A1": {1}, "A2": {1}, "B1": {2}, "B2": {2}, "B3": {2}, "B4": {2}, "B5": {2}}
        self.assertEqual(kartenindex._grenzsaum(["A1", "A2"], nachbarn, land_von, 1), {"B1", "B2", "B3"})
        self.assertEqual(kartenindex._grenzsaum(["B1", "B2", "B3", "B4", "B5"], nachbarn, land_von, 2),
                         {"A2", "A1"})

    def test_saum_wird_mit_aufgedeckt(self):
        ans = {"staedte": {}, "laender": {"x": {"staedte": ["alpha"], "alle": [U(6)], "saum": [U(7)], "verdacht": [U(77)],
                                              "trophaeen": None, "videos": [], "haendler": [], "agenturen": [],
                                              "versteckt": [], "versteckt_stadt": {},
                                              "video_stadt": {}, "id": LAND_ID}}}
        r = {"bedingungen": {k: False for k in regeln.STANDARD_REGELN["bedingungen"]}}
        neu, _, la, _ = aufdecken.bearbeite(spielstand(["alpha"]), ans, set(), r)
        f = regeln.Fortschritt(neu, set())
        self.assertEqual(la, ["x"])
        self.assertIn(U(7), f.entdeckt)
        self.assertIn(U(77), f.entdeckt)

    def test_ton_einstellung(self):
        """Ton ist an/aus; Stufen-Werte und die frühere Benachrichtigungs-Einstellung werden aufgeräumt."""
        alt = os.environ.get("LOCALAPPDATA")
        os.environ["LOCALAPPDATA"] = os.path.join(self.tmp, "einst_test")
        try:
            os.makedirs(konfig.daten_ordner(), exist_ok=True)
            pfad = os.path.join(konfig.daten_ordner(), "einstellungen.json")
            for gespeichert, erwartet in ((True, True), (False, False), ("alles", True), ("laender", True),
                                          ("nie", False)):
                with open(pfad, "w", encoding="utf-8") as fh:
                    json.dump({"ton": gespeichert, "benachrichtigung": True}, fh)
                e = konfig.einstellungen_laden()
                self.assertIs(e["ton"], erwartet)
                self.assertNotIn("benachrichtigung", e)
        finally:
            if alt is None:
                os.environ.pop("LOCALAPPDATA", None)
            else:
                os.environ["LOCALAPPDATA"] = alt

    def test_sonderzeichen_in_mod_namen(self):
        self.assertEqual(sst.sii_text(r"Real Icons \xe2\x80\x94 Trucks"), "Real Icons \u2014 Trucks")
        self.assertEqual(sst.sii_text(r"M\xc3\xbcnchen"), "M\u00fcnchen")
        self.assertEqual(sst.sii_text("ohne"), "ohne")
        self.assertEqual(sst.sii_text(r"kaputt \xff"), r"kaputt \xff")    # kein gültiges UTF-8: unverändert

    def test_zip_fassung_erkennen(self):
        """Ohne Deinstallationsprogramm neben der exe = ZIP-Fassung."""
        d = os.path.join(self.tmp, "tragbar")
        os.makedirs(d, exist_ok=True)
        exe = os.path.join(d, "Completionist.exe")
        _schreibe("", exe, "w")
        self.assertTrue(pfade.ist_tragbar(exe))
        _schreibe("", os.path.join(d, "unins000.exe"), "w")
        self.assertFalse(pfade.ist_tragbar(exe))
        self.assertFalse(pfade.ist_tragbar())          # aus dem Quellcode gestartet

    def test_cloud_profile_finden(self):
        """Cloud-Profile über den lokalen Teil in steam_profiles; nach dem Umstellen (auch unter profiles) nicht mehr."""
        alt = spielsuche.dokumente_ordner
        spielsuche.dokumente_ordner = lambda: os.path.join(self.tmp, "heim", "Documents")
        try:
            basis = os.path.join(spielsuche.dokumente_ordner(), "Euro Truck Simulator 2")
            os.makedirs(os.path.join(basis, "steam_profiles", "416e6e61"))           # "Anna"
            os.makedirs(os.path.join(basis, "steam_profiles", "426f62"))             # "Bob"
            os.makedirs(os.path.join(basis, "profiles", "426f62", "save"))
            self.assertEqual(spielsuche.finde_cloud_profile(), [("Anna", "416e6e61")])
        finally:
            spielsuche.dokumente_ordner = alt

    def test_texte_vollstaendig(self):
        from texte import texte
        for k, v in texte.T.items():
            self.assertEqual(len(v), 2, k)
        for k in texte.FARB_TEXT:
            self.assertIn(k, texte.FARBEN_STANDARD)
            self.assertIn(texte.FARB_TEXT[k], texte.T)
        for k in ("k_staedte", "danach_nichts", "b_versteckt", "b_versteckt_i", "b_alle_aus", "neu_titel"):
            self.assertIn(k, texte.T)

    def test_nach_beenden_starten(self):
        """Setup/Deinstallation starten erst nach einer Pause (sonst bricht das unsichtbare Setup ab, weil
        Completionist noch laeuft) – mit Setup-Log neben dem Installationsprogramm. Pfad und Argumente stehen nicht
        in der Befehlszeile, sondern in Umgebungsvariablen (% und & im Pfad duerfen nichts kaputt machen)."""
        from system import pfade, updates
        ordner = os.path.join(self.neuer_ordner("Max & 100%"), "updates")
        os.makedirs(ordner)
        setup = os.path.join(ordner, "Completionist-Setup-9.9.9.exe")
        _schreibe("", setup)
        aufrufe = []
        alt = pfade.subprocess.Popen
        pfade.subprocess.Popen = lambda befehl, **kw: aufrufe.append((befehl, kw))
        try:
            updates.update_installieren(setup)
            with self.assertRaises(FileNotFoundError):            # fehlt die Datei, gibt es einen Fehler
                pfade.nach_beenden_starten(os.path.join(ordner, "fehlt.exe"))
        finally:
            pfade.subprocess.Popen = alt
        self.assertEqual(len(aufrufe), 1)
        befehl, kw = aufrufe[0]
        self.assertNotIn("shell", kw)
        self.assertTrue(befehl.endswith('cmd.exe" /d /v:on /c timeout /t 3 /nobreak >nul & start "" '
                                        '"!COMPLETIONIST_START!" !COMPLETIONIST_ARGS!'), befehl)
        self.assertNotIn(ordner, befehl)                             # Pfad nie in der Befehlszeile
        self.assertEqual(kw["env"]["COMPLETIONIST_START"], setup)
        for teil in ("/SILENT", "/SUPPRESSMSGBOXES", "/CLOSEAPPLICATIONS", "/NORESTART",
                     '/LOG="%s"' % os.path.join(ordner, "setup-log.txt")):
            self.assertIn(teil, kw["env"]["COMPLETIONIST_ARGS"])

    @unittest.skipUnless(os.name == "nt", "nur unter Windows (laeuft im GitHub-Bau)")
    def test_nach_beenden_starten_echt(self):
        """Unter Windows wirklich starten: ein Programm in einem Ordner mit & und % im Namen (Kopie von cmd.exe)
        bekommt seine Argumente unversehrt und legt eine Datei an."""
        from system import pfade
        ordner = self.neuer_ordner("Ich & 100% sicher")
        exe = os.path.join(ordner, "probe.exe")
        shutil.copy(pfade.windows_programm("System32", "cmd.exe"), exe)
        ziel = os.path.join(self.neuer_ordner("ergebnis"), "da.txt")
        pfade.nach_beenden_starten(exe, "/c", 'echo ok>"%s"' % ziel, sekunden=1)
        for _ in range(80):
            if os.path.isfile(ziel):
                break
            time.sleep(0.25)
        self.assertTrue(os.path.isfile(ziel))

    def test_alle_benutzten_texte_da(self):
        """Jeder feste Schlüssel in tr("...") muss in der Textliste stehen (0.1.0/0.2.0: "upd_da" fehlte)."""
        import glob, re
        from texte import texte
        basis = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        fehlt = set()
        for p in glob.glob(os.path.join(basis, "**", "*.py"), recursive=True):
            if os.sep + "tests" + os.sep in p:
                continue
            with open(p, encoding="utf-8") as fh:
                for k in re.findall(r'\btr\(\s*"([^"%]+)"', fh.read()):
                    if not k.endswith("_") and k not in texte.T:
                        fehlt.add("%s: %s" % (os.path.basename(p), k))
        self.assertEqual(sorted(fehlt), [])
        self.assertTrue(texte.tr("upd_da", "v9.9.9").endswith("v9.9.9") or "v9.9.9" in texte.tr("upd_da", "v9.9.9"))
        self.assertEqual(texte.tr("gibt_es_nicht"), "gibt_es_nicht")

    def test_kaputte_einstellungen(self):
        """Eine von Hand kaputt gemachte einstellungen.json darf den Start nie verhindern."""
        pfad = os.path.join(konfig.daten_ordner(), "einstellungen.json")
        for inhalt in ([1, 2], "text", {"farben": "rot", "einst_offen": "e_spiel", "bedingungen": ["x"],
                                        "praefix": 5, "tabelle_sort": None, "beta": "ja"}):
            with open(pfad, "w", encoding="utf-8") as fh:
                json.dump(inhalt, fh)
            e = konfig.einstellungen_laden()
            self.assertIsInstance(e["farben"], dict)
            self.assertIsInstance(e["einst_offen"], list)
            self.assertIsInstance(e["bedingungen"], dict)
            self.assertEqual(e["praefix"], regeln.STANDARD_PRAEFIX)
            self.assertNotIn("beta", e)                                # alte Testeinstellung entfernt
        _schreibe("{kaputt", pfad)
        self.assertEqual(konfig.einstellungen_laden()["praefix"], regeln.STANDARD_PRAEFIX)
        os.remove(pfad)

    def test_bedingung_als_text(self):
        """ "false" als Text (von Hand eingetragen) schaltet eine Bedingung nicht ein."""
        r = regeln.regeln_aus({"bedingungen": {"trophaeen": "false", "videos": False}})
        self.assertEqual(r["bedingungen"]["trophaeen"], regeln.STANDARD_REGELN["bedingungen"]["trophaeen"])
        self.assertIs(r["bedingungen"]["videos"], False)
        self.assertEqual(regeln.regeln_aus({"bedingungen": ["x"]}), regeln.regeln_aus({}))

    def test_ats_ordner_abgelehnt(self):
        ats = os.path.join(self.neuer_ordner("x"), "Spiele", "Anderes Spiel")
        os.makedirs(os.path.join(ats, "bin", "win_x64"))
        for f in ("def.scs", "base.scs", os.path.join("bin", "win_x64", "amtrucks.exe")):
            _schreibe("", os.path.join(ats, f))
        self.assertEqual(spielsuche.pruefe_spielordner(ats), "ats")
        ets = os.path.join(self.neuer_ordner("y"), "Euro Truck Simulator 2")
        os.makedirs(ets)
        _schreibe("", os.path.join(ets, "def.scs"))
        self.assertIsNone(spielsuche.pruefe_spielordner(ets))

    def test_neue_dlc_dateien(self):
        """Gemeldet werden nur DLC-Dateien, die seit dem Einlesen dazugekommen sind und kein bekannter Karten-DLC
        sind – nie die vielen Lackierungs-, Bus- oder Anhaenger-DLCs, die schon beim Einlesen da waren."""
        o = self.neuer_ordner("spiel")
        alt = ["dlc_bus.scs", "dlc_christmas.scs", "dlc_flags_at.scs", "dlc_east.scs", "base.scs"]
        for name in alt:
            _schreibe("", os.path.join(o, name))
        beim_einlesen = spielsuche.dlc_dateien(o)
        self.assertNotIn("base.scs", beim_einlesen)
        self.assertEqual(spielsuche.neue_dlc_dateien(o, beim_einlesen), [])
        for name in ("dlc_neues_land.scs", "dlc_iberia.scs"):          # neu: unbekannt bzw. bekannter Karten-DLC
            _schreibe("", os.path.join(o, name))
        self.assertEqual(spielsuche.neue_dlc_dateien(o, beim_einlesen), ["dlc_neues_land.scs"])
        self.assertEqual(spielsuche.neue_dlc_dateien(o, None), [])     # alte Kartenuebersicht ohne Liste
        self.assertEqual(spielsuche.neue_dlc_dateien(os.path.join(o, "fehlt"), []), [])

    def test_hinweise_nur_einmal(self):
        """Mod- und DLC-Hinweise erscheinen pro Spielstand einmal, nicht bei jedem Speichern."""
        spiel_o = self.neuer_ordner("spiel")
        _schreibe("", os.path.join(spiel_o, "dlc_bus.scs"))
        prof = self.neuer_ordner("profil")
        o = os.path.join(prof, "save", "1")
        os.makedirs(o)
        _schreibe('SiiNunit\n{\nsave_container : _n {\n name: Completionist\n dependencies: 1\n'
                  ' dependencies[0]: "mod|cnm|Country Name Map"\n}\n}\n', os.path.join(o, "info.sii"))
        g = os.path.join(o, "game.sii")
        index = dict(self.index, dlc_dateien=spielsuche.dlc_dateien(spiel_o))
        w = waechter.Waechter(lambda: [prof], index, lambda: {"praefix": "Completionist", "spielordner": spiel_o},
                              self.neuer_ordner("d"))

        def speichern(besucht):
            _schreibe(spielstand(besucht), g, newline="")
            os.utime(g, (time.time() + len(besucht), time.time() + len(besucht)))
            return [x[0] for e in w.schritt() if e["typ"] == "gespeichert" for x in e["warnungen"]]
        self.assertEqual(speichern(["alpha"]), ["kartenmod_vielleicht"])            # erstes Mal: Hinweis
        self.assertEqual(speichern(["alpha", "beta"]), [])                          # danach Ruhe
        _schreibe("", os.path.join(spiel_o, "dlc_neues_land.scs"))                  # neuer DLC seit dem Einlesen
        self.assertEqual(speichern(["alpha", "beta", "gamma"]), ["dlc_unbekannt"])
        self.assertEqual(speichern(["beta"]), [])

    def _falscher_extractor(self):
        """Extractor-Ersatz: ein "Archiv" ist JSON {"dateien": {pfad: inhalt}, "code": n}. Entpackt die Dateien
        unter --partial nach --dest, beachtet --filter=*.base und endet mit dem Code aus dem Archiv."""
        exe = os.path.join(self.neuer_ordner("werkzeug"), "extractor.py")
        _schreibe(
            "import json, os, sys\n"
            "a = [x for x in sys.argv[1:] if not x.startswith('--')]\n"
            "opt = dict(x[2:].split('=', 1) for x in sys.argv[1:] if x.startswith('--') and '=' in x)\n"
            "d = json.load(open(a[0]))\n"
            "teile = opt.get('partial', '').split(',')\n"
            "for p, inhalt in d.get('dateien', {}).items():\n"
            "    if not any(p.startswith(t) for t in teile):\n"
            "        continue\n"
            "    if opt.get('filter') == '*.base' and not p.endswith('.base'):\n"
            "        continue\n"
            "    z = os.path.join(opt['dest'], *p.strip('/').split('/'))\n"
            "    os.makedirs(os.path.dirname(z), exist_ok=True)\n"
            "    open(z, 'w').write(inhalt)\n"
            "sys.exit(d.get('code', 0))\n", exe)
        return exe

    def test_unbekannte_karten_dlcs_beim_einlesen(self):
        """D1: Ein unbekanntes DLC mit Kartendaten wird schon beim Einlesen erkannt; Lackierungen und bekannte
        DLCs nicht. Der Hinweis erscheint je Spielstand einmal."""
        from system import extractor
        exe = self._falscher_extractor()
        spiel_o = self.neuer_ordner("spiel")
        karte = {"dateien": {"/map/europe/sec+0000+0000.base": "x"}}
        for name, inhalt in (("dlc_ireland.scs", karte), ("dlc_east.scs", karte),
                             ("dlc_paint_xmas.scs", {"dateien": {"/def/vehicle/paint.sii": "x"}}),
                             ("dlc_kaputt.scs", {"code": 3})):
            _schreibe(json.dumps(inhalt), os.path.join(spiel_o, name))
        probe = os.path.join(self.neuer_ordner("tmp"), "probe")
        schritte = []
        for filtern in (True, False):
            self.assertEqual(extractor.unbekannte_karten_dlcs(exe, spiel_o, probe, filtern,
                                                              lambda n, g: schritte.append((n, g))),
                             ["dlc_ireland.scs"])
        self.assertEqual(schritte[:3], [(1, 3), (2, 3), (3, 3)])
        self.assertFalse(os.path.exists(probe))
        # Hinweis in der Pruefung: einmal je Spielstand
        prof = self.neuer_ordner("profil")
        o = os.path.join(prof, "save", "1")
        os.makedirs(o)
        _schreibe('SiiNunit\n{\nsave_container : _n {\n name: Completionist\n}\n}\n', os.path.join(o, "info.sii"))
        g = os.path.join(o, "game.sii")
        index = dict(self.index, dlc_dateien=spielsuche.dlc_dateien(spiel_o), dlc_karte_unbekannt=["dlc_ireland.scs"],
                     entpack_fehler=["def.scs"])
        w = waechter.Waechter(lambda: [prof], index, lambda: {"praefix": "Completionist", "spielordner": spiel_o},
                              self.neuer_ordner("d"))

        def speichern(besucht):
            _schreibe(spielstand(besucht), g, newline="")
            os.utime(g, (time.time() + len(besucht), time.time() + len(besucht)))
            return [x[0] for e in w.schritt() if e["typ"] == "gespeichert" for x in e["warnungen"]]
        self.assertEqual(sorted(speichern(["alpha"])), ["dlc_karte_unbekannt", "entpack_fehler"])
        self.assertEqual(speichern(["alpha", "beta"]), [])

    def test_entpack_fehler_wird_erkannt(self):
        """D2: Meldet der Extractor einen Fehler beim Entpacken, liefert archiv_entpacken ok=False."""
        from system import extractor
        exe = self._falscher_extractor()
        o = self.neuer_ordner("arch")
        gut = os.path.join(o, "def.scs")
        _schreibe(json.dumps({"dateien": {"/def/city/a.sii": "x"}}), gut)
        schlecht = os.path.join(o, "locale.scs")
        _schreibe(json.dumps({"dateien": {"/locale/de_de/x.sii": "x"}, "code": 2}), schlecht)
        for filtern in (True, False):
            self.assertEqual(extractor.archiv_entpacken(exe, "def.scs", gut, os.path.join(o, "z1"), filtern),
                             (True, filtern))
            self.assertEqual(extractor.archiv_entpacken(exe, "locale.scs", schlecht, os.path.join(o, "z2"),
                                                        filtern), (False, filtern))

    def test_alles_loeschen_wartet_im_hintergrund(self):
        """A6: "Alles loeschen" wartet auf einen laufenden Durchlauf, ohne das Fenster zu blockieren, und bricht
        nach Ablauf der Wartezeit ab, statt trotzdem zu loeschen."""
        import threading
        import types
        try:
            import tkinter as tk
            from oberflaeche import app as app_modul
            root = tk.Tk()
        except Exception:
            if os.environ.get("COMPLETIONIST_CI"):
                raise
            self.skipTest("kein Fenster moeglich")
        root.withdraw()
        try:
            for warten, halten, erwartet in ((5, 0.6, ["geloescht"]), (0.4, 1.5, ["abgebrochen"])):
                ablauf = []
                d = types.SimpleNamespace(root=root, lauf_sperre=threading.Lock(), loeschen_laeuft=False,
                                          LOESCHEN_WARTEN=warten, loeschen_ablauf=lambda: "daten",
                                          _alles_loeschen_ausfuehren=lambda was: ablauf.append("geloescht"))
                d.lauf_sperre.acquire()                                # ein Durchlauf laeuft gerade
                threading.Timer(halten, d.lauf_sperre.release).start()
                alt_fehler = app_modul.messagebox.showerror
                app_modul.messagebox.showerror = lambda *a, **k: ablauf.append("abgebrochen")
                try:
                    takte = [0]

                    def takt():                                    # laeuft nur, solange das Fenster reagiert
                        takte[0] += 1
                        if not ablauf:
                            root.after(50, takt)
                    root.after(50, takt)
                    app_modul.App.alles_loeschen(d)
                    self.assertEqual(ablauf, [])                   # kehrt sofort zurueck
                    ende = time.time() + 10
                    while not ablauf and time.time() < ende:
                        root.update()
                        time.sleep(0.02)
                finally:
                    app_modul.messagebox.showerror = alt_fehler
                self.assertEqual(ablauf, erwartet)
                self.assertGreater(takte[0], 3)                    # das Fenster hat derweil weiter reagiert
                self.assertEqual(d.loeschen_laeuft, erwartet == ["geloescht"])
                time.sleep(max(0, halten - warten) + 0.2)
        finally:
            root.destroy()

    def test_anonym_nur_ganze_woerter(self):
        from system import bericht
        alt = bericht.finde_profile
        bericht.finde_profile = lambda: [("/x/4d6178", "Max", "4d6178")]
        try:
            t = bericht._anonym("Profil Max: Maximum speed, MAX. 4d6178")
        finally:
            bericht.finde_profile = alt
        self.assertEqual(t, "Profil <Profil>: Maximum speed, <Profil>. <Profil>")

    def test_lange_meldung_nicht_im_link(self):
        from system import bericht
        kurz = bericht.mail_url("B", "kurzer Text", "ERSATZ")
        self.assertIn("kurzer%20Text", kurz)
        lang = bericht.mail_url("B", "x" * 5000, "ERSATZ")
        self.assertIn("ERSATZ", lang)
        self.assertLess(len(lang), 2000)
        self.assertIn("ERSATZ", bericht.issues_url("T", "ä" * 3000, "ERSATZ"))

    def test_index_laedt_keinen_code(self):
        """Eine untergeschobene Kartenuebersicht kann beim Laden keinen Code ausfuehren."""
        import gzip, pickle
        p = os.path.join(self.neuer_ordner("idx"), "karten_index.gz")
        kartenindex.speichere_index(self.index, p)
        self.assertEqual(kartenindex.lade_index(p)["laender"].keys(), self.index["laender"].keys())

        class Boese:
            def __reduce__(self):
                return (os.system, ("echo boese",))
        with gzip.open(p, "wb") as fh:
            pickle.dump({"version": kartenindex.INDEX_VERSION, "x": Boese()}, fh)
        with self.assertRaises(pickle.UnpicklingError):
            kartenindex.lade_index(p)

    def test_farben_aus_einstellungen(self):
        from texte import texte
        self.assertTrue(texte.ist_farbe("#a1B2c3"))
        for f in ("rot", "#12345", None, 5, "#1234567"):
            self.assertFalse(texte.ist_farbe(f), f)

    def test_protokoll_fasst_wiederholungen_zusammen(self):
        import logging
        from system import protokoll
        ordner = protokoll.protokoll_starten()
        log = logging.getLogger("completionist")
        for _ in range(50):
            log.warning("immer gleich")
        log.info("danach")
        text = protokoll.protokoll_lesen(time.strftime("%Y-%m-%d"))
        self.assertEqual(text.count("immer gleich"), 1)
        self.assertIn("noch 49x wiederholt", text)
        self.assertIn("danach", text)
        self.assertTrue(ordner)

    def test_geladener_extractor_nur_mit_pruefsumme(self):
        """B8: Die heruntergeladene extractor.exe wird nur benutzt, wenn sie noch die feste Pruefsumme hat."""
        from system import extractor
        exe = os.path.join(extractor.werkzeug_ordner(), "extractor.exe")
        _schreibe("echt", exe)
        alt = extractor.EXTRACTOR_EXE_SHA256
        try:
            extractor.EXTRACTOR_EXE_SHA256 = pfade.sha256_datei(exe)
            self.assertEqual(extractor.finde_extractor({}), exe)
            _schreibe("ausgetauscht", exe)
            self.assertIsNone(extractor.finde_extractor({}))
        finally:
            extractor.EXTRACTOR_EXE_SHA256 = alt
            os.remove(exe)

    def test_umleitung_vorher_geprueft_und_groesse(self):
        """B5/B6: Eine fremde Weiterleitung wird gar nicht erst aufgerufen; zu grosse Antworten brechen ab."""
        import http.server
        import threading
        from system import netz
        aufrufe = []

        class Server(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                aufrufe.append(self.path)
                if self.path == "/um":
                    self.send_response(302)
                    self.send_header("Location", "http://127.0.0.1:%d/fremd" % self.server.server_port)
                    self.end_headers()
                    return
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b"x" * 100)

            def log_message(self, *a):
                pass
        srv = http.server.HTTPServer(("127.0.0.1", 0), Server)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        basis = "http://127.0.0.1:%d" % srv.server_port
        alt = netz.adresse_erlaubt
        netz.adresse_erlaubt = lambda url: not url.endswith("/fremd")
        try:
            self.assertEqual(len(netz._hole(basis + "/ok", 100)), 100)
            with self.assertRaises(RuntimeError):
                netz._hole(basis + "/ok", 99)
            with self.assertRaises(RuntimeError):
                netz._hole(basis + "/um", 1000)
            self.assertNotIn("/fremd", aufrufe)
        finally:
            netz.adresse_erlaubt = alt
            srv.shutdown()
            srv.server_close()

    def test_kaputter_ausweis_verhindert_start_nicht(self):
        with open(einzelstart._ausweis_pfad(), "wb") as fh:
            fh.write(b"\xff\xfe\x80")
        self.assertEqual(einzelstart._ausweis_lesen(), "")
        os.remove(einzelstart._ausweis_pfad())

    def test_hinweise_nach_zurueckholen_nicht_noch_einmal(self):
        prof = self.neuer_ordner("profil")
        o = os.path.join(prof, "save", "1")
        os.makedirs(o)
        _schreibe('SiiNunit\n{\nsave_container : _n {\n name: Completionist\n dependencies: 1\n'
                  ' dependencies[0]: "mod|x|Testmod"\n}\n}\n', os.path.join(o, "info.sii"))
        g = os.path.join(o, "game.sii")
        w = waechter.Waechter(lambda: [prof], self.index, lambda: {"praefix": "Completionist"}, self.neuer_ordner("d"))

        def speichern(besucht):
            _schreibe(spielstand(besucht), g, newline="")
            os.utime(g, (time.time() + 50 * len(besucht), time.time() + 50 * len(besucht)))
            return [e for e in w.schritt() if e["typ"] == "gespeichert"][0]
        erst = speichern(["alpha"])
        self.assertTrue(erst["warnungen"])
        self.assertTrue(w.zurueckholen(erst["platz"], erst["sicherung"]))
        self.assertEqual(speichern(["alpha", "beta"])["warnungen"], [])

    def _fenster(self):
        """Echtes Tk-Fenster; im Bau Pflicht, sonst wird der Test ohne Bildschirm uebersprungen."""
        try:
            import tkinter as tk
            root = tk.Tk()
        except Exception:
            if os.environ.get("COMPLETIONIST_CI"):
                raise
            self.skipTest("kein Fenster moeglich")
        self.addCleanup(root.destroy)
        return root

    def test_laender_tabelle(self):
        """Die Tabelle besteht aus wenigen Fensterteilen, sortiert richtig und fuellt die Fensterbreite."""
        import types
        root = self._fenster()
        from oberflaeche import aussehen
        from oberflaeche.helfer import Zeichentabelle
        from oberflaeche.uebersicht import UebersichtTeil
        from texte import texte

        def land(n, erledigt=False):
            leer = (set(), 0)
            return {"staedte": (set(range(n)), 10), "trophaeen": (None, None), "videos": leer, "fragezeichen": leer,
                    "versteckt": leer, "garage": (None, None), "erledigt": erledigt}
        u = UebersichtTeil()
        u.root, u.p, u.platz = root, aussehen.Palette("dunkel"), "p"
        u.farben = dict(texte.FARBEN_STANDARD)
        u.stadt = lambda s: s
        u.speichern = lambda still=False: None
        u.e = {"flaggen": True, "tabelle_sort": {"spalte": "land", "ab": False}}
        st = {"germany": land(3), "austria": land(10, True), "spain": land(7)}
        u.waechter = types.SimpleNamespace(stand_von=lambda p: st)
        u.tabelle = Zeichentabelle(root, hintergrund=u.p.bg)
        u.tabelle.pack(fill="both", expand=True)
        reihe = lambda: [z[0] for z in u._tabelle_werte(st, {})]
        texte.setze_sprache("de")
        self.assertEqual(reihe(), ["germany", "austria", "spain"])            # Deutschland, Österreich, Spanien
        for breite in (1700, 500, 1500):
            root.geometry("%dx400" % breite)
            root.update()
            u.tabelle_zeigen()
            root.update()
            x1 = float(str(u.tabelle.c.cget("scrollregion")).split()[2])
            self.assertGreaterEqual(x1, u.tabelle.c.winfo_width())
            self.assertAlmostEqual(max(u.tabelle.c.coords(o)[2] for o in u.tabelle.c.find_withtag("breit")), x1 - 1)
        self.assertLessEqual(len(u.tabelle.c.winfo_children()), 8)            # nur die Ueberschriften
        u._sortieren("staedte")
        self.assertEqual(reihe(), ["austria", "spain", "germany"])            # groesste zuerst
        u._sortieren("staedte")
        self.assertEqual(reihe(), ["germany", "spain", "austria"])
        st = {}
        u.tabelle_zeigen()                                                    # ohne Laender kein Absturz
        root.update()

    def test_einlesen_uebernimmt_ueberall(self):
        """Assistent und Einstellungen: nach dem Einlesen gilt die neue Karte sofort, alte Ergebnisse sind weg."""
        import queue
        import types
        try:
            from oberflaeche import app as app_modul
        except ImportError:
            if os.environ.get("COMPLETIONIST_CI"):
                raise
            self.skipTest("tkinter fehlt")
        for klappt in (True, False):
            geprueft, ende = [], []
            d = types.SimpleNamespace(
                e={"spielordner": "x"}, q=queue.Queue(), index="alt", fehlt_cache={"a": 1}, einlesen_laeuft=False,
                waechter=types.SimpleNamespace(index="alt", alles_neu_pruefen=lambda: geprueft.append(1)),
                fortschritt_gedrosselt=lambda a: True, status_anzeige=lambda: None)

            def einrichten(ordner, fs, exe):
                fs(0.5, ("dlc", 1, 2))
                if not klappt:
                    raise RuntimeError("kaputt")
                return "neu"
            alt, app_modul.einrichten = app_modul.einrichten, einrichten
            try:
                app_modul.App.einlesen_starten(d, "exe", lambda a, i: ende.append(a), lambda: ende.append("ok"),
                                               ende.append)
                self.assertTrue(d.einlesen_laeuft)
                for _ in range(2):
                    d.q.get(timeout=5)["f"]()
            finally:
                app_modul.einrichten = alt
            self.assertFalse(d.einlesen_laeuft)
            self.assertEqual(ende, [0.5, "ok" if klappt else "kaputt"])
            self.assertEqual((d.index, d.waechter.index, d.fehlt_cache, geprueft),
                             ("neu", "neu", {}, [1]) if klappt else ("alt", "alt", {"a": 1}, []))

    def test_eigener_extractor_nur_unveraendert(self):
        from system import extractor
        exe = os.path.join(self.neuer_ordner("w"), "extractor.exe")
        _schreibe("eins", exe)
        e = {"extractor_eigen": exe, "extractor_eigen_sha256": pfade.sha256_datei(exe)}
        self.assertEqual(extractor.finde_extractor(e), exe)
        _schreibe("veraendert", exe)
        self.assertNotEqual(extractor.finde_extractor(e), exe)

    def test_entpacken_begrenzt(self):
        """Ein praeparierter Spielstand, der sich riesig entpackt, wird abgelehnt statt den Speicher zu fuellen."""
        import zlib
        try:
            from Crypto.Cipher import AES
            from Crypto.Util.Padding import pad
        except ImportError:
            if os.environ.get("COMPLETIONIST_CI"):
                raise
            self.skipTest("pycryptodome fehlt")
        alt = sst.ENTPACKT_MAX
        sst.ENTPACKT_MAX = 1000
        try:
            iv = bytes(16)
            daten = AES.new(sst.SII_KEY, AES.MODE_CBC, iv).encrypt(pad(zlib.compress(b"SiiNunit" + b" " * 5000), 16))
            p = os.path.join(self.neuer_ordner("b"), "bombe.sii")
            _schreibe(b"ScsC" + bytes(32) + iv + struct.pack("<I", 5008) + daten, p, "wb")
            with self.assertRaises(sst.SpielstandFehler):
                sst.lese_spielstand(p)
        finally:
            sst.ENTPACKT_MAX = alt

    def test_zusammengesetzte_textschluessel(self):
        """Schluessel, die im Code zusammengesetzt werden (z. B. "m_art_" + Art), muessen alle da sein."""
        import ast
        from system import bericht
        from texte import texte
        # MODI und AKZENTE aus aussehen.py lesen, ohne tkinter zu laden (fehlt auf manchen Testrechnern)
        with open(os.path.join(os.path.dirname(HIER), "oberflaeche", "aussehen.py"), encoding="utf-8") as fh:
            baum = ast.parse(fh.read())
        werte = {z.targets[0].id: ast.literal_eval(z.value) for z in baum.body
                 if isinstance(z, ast.Assign) and getattr(z.targets[0], "id", "") in ("MODI", "AKZENTE")}
        aussehen = type("A", (), werte)
        keys = ["m_art_" + a for a in bericht.ARTEN] + ["m_info_" + a for a in bericht.ARTEN] + \
               ["m_frage_" + a for a in bericht.ARTEN] + ["m_fertig_mail", "m_fertig_github"] + \
               ["garage_%d" % i for i in range(4)] + ["modus_" + m for m in aussehen.MODI] + \
               ["akzent_" + a for a in aussehen.AKZENTE] + ["balken_kategorie", "balken_fortschritt"] + \
               ["ordner_" + g for g in ("leer", "fehlt", "profilordner", "falsch", "ats", "unterordner", "ok")] + \
               ["e_" + k for k in ("autostart", "updates", "ton", "unterstuetzen")] + \
               ["b_" + k for k in regeln.STANDARD_REGELN["bedingungen"]] + \
               ["b_garage_i", "b_versteckt_i"] + \
               ["u_sp_" + k for k in ("zeit", "stand", "danach")] + \
               ["w_binaer", "w_lesen", "w_schreiben", "w_unvollstaendig", "w_dlc_unbekannt", "w_veraltet",
                "w_dlc_karte_unbekannt", "w_entpack_fehler", "l_beschaeftigt"]
        self.assertEqual([k for k in keys if k not in texte.T], [])

    def test_instanz_fremde_verbindung(self):
        """Eine stumme Verbindung blockiert die laufende Instanz nicht, und ohne Ausweis laesst sie sich nicht
        beenden (nur nach vorn holen)."""
        import socket
        import time as zeit
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        alt_port, alt_version = einzelstart.INSTANZ_PORT, einzelstart.VERSION
        einzelstart.INSTANZ_PORT = port
        try:
            ereignis = []
            einzelstart.VERSION = "1.0.0"
            laufend = einzelstart.EineInstanz(lambda: ereignis.append("zeigen"), lambda: ereignis.append("beendet"))
            self.assertTrue(laufend.bin_erste())
            stumm = socket.create_connection(("127.0.0.1", port))      # verbindet sich und schweigt
            zeit.sleep(2.5)
            with socket.create_connection(("127.0.0.1", port), timeout=3) as c:   # fremd, ohne Ausweis
                c.sendall(b"completionist:zeigen 999.0.0\n")
                self.assertTrue(c.recv(64).startswith(b"ok"))
            zeit.sleep(.3)
            self.assertEqual(ereignis, ["zeigen"])
            stumm.close()
            laufend.schliessen()
        finally:
            einzelstart.INSTANZ_PORT, einzelstart.VERSION = alt_port, alt_version

    def test_instanz_ueberlebt_fremde_zeichen(self):
        """B1: Ein Ausweis mit Nicht-ASCII-Zeichen oder Muell darf das Lauschen nicht beenden; danach wird ein
        zweiter Start weiter erkannt."""
        import socket
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        alt_port, alt_version = einzelstart.INSTANZ_PORT, einzelstart.VERSION
        einzelstart.INSTANZ_PORT = port
        try:
            ereignis = []
            einzelstart.VERSION = "1.0.0"
            laufend = einzelstart.EineInstanz(lambda: ereignis.append("zeigen"), lambda: ereignis.append("beendet"))
            self.assertTrue(laufend.bin_erste())
            for paket in ("completionist:zeigen 9.9.9 ä\n".encode("utf-8"), b"completionist:zeigen \xff\xfe \x80\n",
                          b"completionist:zeigen\n", b"\x00\x01\x02"):
                with socket.create_connection(("127.0.0.1", port), timeout=3) as c:
                    c.sendall(paket)
                    try:
                        c.recv(64)
                    except OSError:
                        pass
            time.sleep(.3)
            self.assertFalse(einzelstart.EineInstanz(lambda: None, lambda: None).bin_erste())   # noch erkannt
            time.sleep(.3)
            self.assertNotIn("beendet", ereignis)
            self.assertGreaterEqual(ereignis.count("zeigen"), 1)
            laufend.schliessen()
        finally:
            einzelstart.INSTANZ_PORT, einzelstart.VERSION = alt_port, alt_version

    def test_neuere_version_wartet_wenn_beschaeftigt(self):
        """Liest die laufende Version gerade die Karte ein, bleibt sie offen; der neue Start endet."""
        import socket
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        alt_port, alt_version = einzelstart.INSTANZ_PORT, einzelstart.VERSION
        einzelstart.INSTANZ_PORT = port
        try:
            ereignis = []
            einzelstart.VERSION = "1.0.0"
            alt = einzelstart.EineInstanz(lambda: ereignis.append("zeigen"), lambda: ereignis.append("beendet"),
                                          lambda: False)
            self.assertTrue(alt.bin_erste())
            einzelstart.VERSION = "1.0.1"
            self.assertFalse(einzelstart.EineInstanz(lambda: None, lambda: None).bin_erste())
            time.sleep(.3)
            self.assertEqual(ereignis, ["zeigen"])
            alt.schliessen()
        finally:
            einzelstart.INSTANZ_PORT, einzelstart.VERSION = alt_port, alt_version

    def test_mindestversion(self):
        """<!-- mindestversion: x --> im Release-Text: aeltere Versionen schreiben keine Spielstaende mehr."""
        rel = [{"tag_name": "v0.4.0", "draft": False, "body": "Text\n<!-- mindestversion: 0.3.2 -->"},
               {"tag_name": "v0.3.5", "draft": False, "body": "<!-- Mindestversion: v0.3.1 -->"},
               {"tag_name": "v0.5.0", "draft": True, "body": "<!-- mindestversion: 0.5.0 -->"},
               {"tag_name": "v0.3.0", "draft": False, "body": None}]
        self.assertEqual(updates.mindestversion(rel), "0.3.2")              # Entwurf zaehlt nicht
        self.assertIsNone(updates.mindestversion([{"tag_name": "v1", "body": "ohne"}]))
        # Tippfehler: Mindestversion, die es (noch) nicht gibt -> sperrt niemanden
        self.assertIsNone(updates.mindestversion([{"tag_name": "v0.3.4", "draft": False,
                                                   "body": "<!-- mindestversion: 0.4.0 -->"}]))
        # nur als Pre-release vorhanden -> zaehlt nicht (wird nie als Update angeboten)
        self.assertIsNone(updates.mindestversion([{"tag_name": "v0.4.0-rc1", "prerelease": True,
                                                   "body": "<!-- mindestversion: 0.4.0-rc1 -->"},
                                                  {"tag_name": "v0.3.4", "body": ""}]))
        self.assertEqual(updates.mindestversion([{"tag_name": "v0.4.0", "body": "<!-- mindestversion: 0.4.0 -->"}]),
                         "0.4.0")
        self.assertTrue(updates.unter_mindestversion("0.3.2", "0.3.1"))
        self.assertFalse(updates.unter_mindestversion("0.3.2", "0.3.2"))
        self.assertFalse(updates.unter_mindestversion(None, "0.1.0"))      # keine Angabe / offline: nie sperren
        # Waechter: gesperrt -> nichts schreiben, Meldung; Sperre weg -> wird aufgedeckt
        prof = self.neuer_ordner("profil")
        o = os.path.join(prof, "save", "1")
        os.makedirs(o)
        _schreibe('SiiNunit\n{\nsave_container : _n {\n name: Completionist\n}\n}\n', os.path.join(o, "info.sii"))
        g = os.path.join(o, "game.sii")
        _schreibe(spielstand(["alpha"]), g, newline="")
        inhalt = _lies(g, newline="")
        w = waechter.Waechter(lambda: [prof], self.index, lambda: {"praefix": "Completionist"}, self.neuer_ordner("d"))
        w.schreibsperre = "0.3.2"
        evs = [e for e in w.schritt() if e["typ"] in ("gespeichert", "fehler")]
        self.assertEqual([e.get("art") for e in evs], ["veraltet"])
        self.assertEqual(_lies(g, newline=""), inhalt)
        self.assertEqual(w.sich.liste("%s/1" % os.path.basename(prof)), [])
        w.schreibsperre = None
        _schreibe(" ", g, "a", newline="")
        self.assertTrue(any(e["typ"] == "gespeichert" and e["geschrieben"] for e in w.schritt()))


if __name__ == "__main__":
    unittest.main()
