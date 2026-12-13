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
    open(os.path.join(d, "country", "testland.sui"), "w").write(
        "country_data : country.data.testland\n{\n\tcountry_id: %d\n}\n" % LAND_ID)
    for s, n in (("alpha", "Alphastadt"), ("beta", "Betadorf"), ("gamma", "Gammaweiler")):
        open(os.path.join(d, "city", s + ".sui"), "w", encoding="utf-8").write(
            'city_data : city.%s\n{\n\tcity_name: "%s"\n\tcountry: testland\n}\n' % (s, n))
    open(os.path.join(d, "photo_album", "landmarks.sui"), "w").write(
        'photo_album_item : album.landmarks.turm\n{\n\tname: "@@landmark_turm@@"\n\tdlc_id: base\n}\n'
        'photo_album_group : album.landmarks.testland\n{\n\tname: "@@algr_testland@@"\n'
        '\titems[]: album.landmarks.turm\n}\n')
    loc = os.path.join(ordner, "spiel", "locale", "locale", "de_de")
    os.makedirs(loc)
    open(os.path.join(loc, "local.sii"), "w", encoding="utf-8").write(
        'SiiNunit\n{\nlocalization_db : .localization {\n key[]: "landmark_turm"\n val[]: "Großer Turm"\n}\n}\n')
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
        karte, defs = baue_testwelt(cls.tmp)
        cls.index = kartenindex.baue_index(karte, defs)
        cls.ans = kartenindex.sicht(cls.index, None)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_index(self):
        ld = self.index["laender"]["testland"]
        self.assertEqual(ld["staedte"], ["alpha", "beta"])  # gamma hat nur versteckte Flaechen
        self.assertEqual(self.index["nicht_besuchbar"], ["gamma"])
        self.assertEqual([s for s, _ in ld["haendler"]], ["alpha"])
        self.assertEqual(len(ld["videos"]), 1)
        self.assertEqual(ld["versteckt"], [U(5)])           # U(10) ohne Anschluss zaehlt nicht
        self.assertIn(U(10), ld["alle"])                     # wird beim kompletten Land aber aufgedeckt
        self.assertEqual(ld["versteckt_ohne"], [U(10)])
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
            open(os.path.join(o, "game.sii"), "w", newline="").write(spielstand(["alpha"]))
            open(os.path.join(o, "info.sii"), "w").write('SiiNunit\n{\nsave_container : _n {\n name: %s\n}\n}\n'
                                                         % (name if nr == "1" else '"%s"' % name))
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
            self.assertEqual(open(os.path.join(prof, "save", nr, "game.sii"), newline="").read(),
                             spielstand(["alpha"]))
        self.assertEqual([x for x in w.schritt() if x["typ"] == "gespeichert"], [])
        # Rueckgaengig
        key = [p[0] for p in plaetze if p[2] == "Completionist"][0]
        sich = w.sich.liste(key)
        self.assertEqual(len(sich), 1)
        self.assertTrue(w.zurueckholen(key, sich[0][1]))
        self.assertEqual(open(os.path.join(prof, "save", "1", "game.sii"), newline="").read(),
                         spielstand(["alpha"]))
        # Neustart des Programms: nichts doppelt, Zustand bleibt
        w2 = waechter.Waechter(lambda: [prof], self.index, lambda: e, daten)
        self.assertEqual([x for x in w2.schritt() if x["typ"] == "gespeichert" and x["geschrieben"]], [])

    def test_neustart_merkt_letzten_stand(self):
        """Was zwischen zwei Programmstarts passiert (z. B. Video vor einem Update), wird trotzdem als neu gemeldet."""
        prof = os.path.join(self.tmp, "profil_neustart")
        o = os.path.join(prof, "save", "1")
        os.makedirs(o, exist_ok=True)
        open(os.path.join(o, "info.sii"), "w").write('SiiNunit\n{\nsave_container : _n {\n name: Completionist\n}\n}\n')
        g = os.path.join(o, "game.sii")
        open(g, "w", newline="").write(spielstand(["alpha"]))
        daten = os.path.join(self.tmp, "daten_neustart")
        os.makedirs(daten, exist_ok=True)
        e = {"praefix": "Completionist"}
        w = waechter.Waechter(lambda: [prof], self.index, lambda: e, daten)
        w.schritt()
        self.assertTrue(os.path.exists(os.path.join(daten, "letzter_stand.json")))
        # Programm aus; im Spiel Video angesehen und gespeichert; Programm wieder an
        open(g, "w", newline="").write(spielstand(["alpha"], videos=[U(4)]))
        w2 = waechter.Waechter(lambda: [prof], self.index, lambda: e, daten)
        with self.assertLogs("completionist", "INFO") as protokoll:
            gesp = [x for x in w2.schritt() if x["typ"] == "gespeichert"]
        self.assertTrue(any("aktive Mods: keine" in z for z in protokoll.output))
        self.assertEqual(len(gesp), 1)
        self.assertEqual(gesp[0]["neu"], {"testland": {"videos": [U(4)]}})
        # kaputte Datei: kein Absturz, nur kein Vergleich
        open(os.path.join(daten, "letzter_stand.json"), "w").write("{kaputt")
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
        open(os.path.join(o, "local.sii"), "w", encoding="utf-8").write(text)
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
        open(os.path.join(o, "hu.sii"), "w", encoding="utf-8").write(
            "SiiNunit\n{\ncity_data : city.pecs {\n city_name: \"P\u00e9cs\"\n country: Hungary\n}\n"
            "city_data : city.szeged {\n city_name: \"Szeged\"\n country: hungary\n}\n"
            "country_data : country.data.Hungary {\n country_id: 13\n}\n}\n")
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
        open(os.path.join(o, "info.sii"), "w").write('SiiNunit\n{\nsave_container : _n {\n name: Completionist\n}\n}\n')
        g = os.path.join(o, "game.sii")
        halb = voll[: len(voll) // 2]
        open(g, "w", newline="").write(halb)
        daten = os.path.join(self.tmp, "daten_halb")
        os.makedirs(daten, exist_ok=True)
        w = waechter.Waechter(lambda: [prof], self.index, lambda: {"praefix": "Completionist"}, daten)
        self.assertEqual([e for e in w.schritt() if e["typ"] in ("gespeichert", "fehler")], [])
        self.assertEqual(open(g, newline="").read(), halb)          # unveraendert

    def test_update_sieht_beta(self):
        rel = [{"tag_name": "v1.1.0", "draft": False, "prerelease": True},
               {"tag_name": "v1.0.0", "draft": False, "prerelease": False},
               {"tag_name": "v1.2.0", "draft": True, "prerelease": False}]
        self.assertEqual(updates.neueste_version(rel)["tag_name"], "v1.1.0")
        self.assertIsNone(updates.neueste_version([]))

    def test_sicherungen_begrenzt(self):
        s = sicherungen.Sicherungen(os.path.join(self.tmp, "sich"), behalten=3)
        q = os.path.join(self.tmp, "q.sii")
        open(q, "w").write("x")
        for i in range(5):
            s.anlegen("p/1", q, {"staedte": [str(i)]})
        self.assertEqual(len(s.liste("p/1")), 3)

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
            self.skipTest("pycryptodome fehlt")
        text = spielstand(["alpha"])
        iv = bytes(range(16))
        daten = AES.new(sst.SII_KEY, AES.MODE_CBC, iv).encrypt(pad(zlib.compress(text.encode("utf-8")), 16))
        roh = b"ScsC" + bytes(32) + iv + struct.pack("<I", len(text)) + daten
        p = os.path.join(self.tmp, "verschluesselt.sii")
        open(p, "wb").write(roh)
        self.assertEqual(sst.lese_spielstand(p), text)
        for kopf, art in ((b"BSII" + bytes(20), "binaer"), (b"irgendwas", "unbekannt")):
            open(p, "wb").write(kopf)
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
        o = os.path.join(self.tmp, "sicherungen_test")
        g = os.path.join(self.tmp, "sich_game.sii")
        open(g, "w").write("SiiNunit\n{\n}\n")
        sich = sicherungen.Sicherungen(o, behalten=10)
        for i in range(13):
            sich.anlegen("profil/1", g, {"art": "test", "nr": i})
        liste = sich.liste("profil/1")
        self.assertEqual(len(liste), 10)
        self.assertEqual(liste[0][2]["nr"], 12)                      # neueste zuerst
        self.assertEqual(len([f for f in os.listdir(os.path.join(o, "profil__1")) if f.endswith(".json")]), 10)

    def test_aelteste_sicherung_zurueckholen(self):
        # Sind alle Plaetze voll, darf das Sichern vor dem Zurueckholen die gewaehlte (aelteste) nicht loeschen
        o = os.path.join(self.tmp, "sich_voll")
        g = os.path.join(self.tmp, "sich_voll_game.sii")
        sich = sicherungen.Sicherungen(o, behalten=20)
        for i in range(20):
            open(g, "w").write("stand %d" % i)
            sich.anlegen("p/1", g, {"art": "test", "nr": i})
        aelteste = sich.liste("p/1")[-1][1]
        self.assertEqual(open(aelteste).read(), "stand 0")
        open(g, "w").write("jetzt")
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
        open(stand, "w").write("SiiNunit")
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
                                              "versteckt": [], "versteckt_stadt": {}, "versteckt_ohne": [],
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
        open(exe, "w").close()
        self.assertTrue(pfade.ist_tragbar(exe))
        open(os.path.join(d, "unins000.exe"), "w").close()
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
        Completionist noch laeuft) – mit Setup-Log neben dem Installationsprogramm."""
        from system import pfade, updates
        aufrufe = []
        alt = pfade.subprocess.Popen
        pfade.subprocess.Popen = lambda befehl, **kw: aufrufe.append(befehl)
        try:
            updates.update_installieren(os.path.join("C:\\x", "updates", "Completionist-Setup-9.9.9.exe"))
        finally:
            pfade.subprocess.Popen = alt
        self.assertEqual(len(aufrufe), 1)
        b = aufrufe[0]
        self.assertTrue(b.startswith("cmd /c timeout /t 3 /nobreak >nul & start \"\" \""), b)
        for teil in ("Completionist-Setup-9.9.9.exe\"", "/SILENT", "/SUPPRESSMSGBOXES", "/CLOSEAPPLICATIONS",
                     "setup-log.txt\""):
            self.assertIn(teil, b)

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


if __name__ == "__main__":
    unittest.main()
