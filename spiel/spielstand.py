# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Spielstände lesen: entschlüsseln, Listen, Fotoalbum, Garagen, Speicherplatz-Infos, Firmen aufdecken."""
import logging, os, re, zlib

log = logging.getLogger("completionist")


# Schluessel zum Entschluesseln der ETS2-Spielstaende (oeffentlich bekannt,
# aus freien Modding-Werkzeugen). Wird nur zum Lesen deines eigenen Standes benutzt.
SII_KEY = bytes([0x2a, 0x5f, 0xcb, 0x17, 0x91, 0xd2, 0x2f, 0xb6, 0x02, 0x45, 0xb3, 0xd8,
                 0x36, 0x9e, 0xd0, 0xb2, 0xc2, 0x73, 0x71, 0x56, 0x3f, 0xbf, 0x1f, 0x3c,
                 0x9e, 0xdf, 0x6b, 0x11, 0x82, 0x5a, 0x5d, 0x0a])


class SpielstandFehler(Exception):
    """art: 'binaer' (binaeres Speicherformat), 'unbekannt', 'krypto' (pycryptodome fehlt)."""
    def __init__(self, art, text=""):
        super().__init__(text or art)
        self.art = art


# Obergrenze fuer entpackte Spielstaende (echte sind wenige bis einige zehn MB). Schutz gegen praeparierte Dateien.
ENTPACKT_MAX = 512 * 1024 * 1024


def _lies_bytes(pfad):
    with open(pfad, "rb") as fh:
        return fh.read()


def lese_spielstand(pfad):
    roh = _lies_bytes(pfad)
    if roh[:4] == b"ScsC":
        try:
            from Crypto.Cipher import AES
        except ImportError:
            raise SpielstandFehler("krypto", "Fuer verschluesselte Staende wird pycryptodome gebraucht.")
        iv = roh[36:52]
        daten = roh[56:]
        daten = daten[: len(daten) - len(daten) % 16]
        klar = AES.new(SII_KEY, AES.MODE_CBC, iv).decrypt(daten)
        z = zlib.decompressobj()
        roh = z.decompress(klar, ENTPACKT_MAX)
        if z.unconsumed_tail:
            raise SpielstandFehler("unbekannt", "Entpackter Spielstand ist unplausibel gross.")
    if roh[:4] == b"BSII":
        raise SpielstandFehler("binaer", "Binaeres Speicherformat wird nicht unterstuetzt.")
    if roh[:8] != b"SiiNunit":
        raise SpielstandFehler("unbekannt", "Unbekanntes Dateiformat.")
    return roh.decode("utf-8")


def entschluessele_3nk(roh):
    """Einfache Verschleierung mancher SCS-Textdateien ("3nK")."""
    if roh[:3] != b"3nK" or len(roh) < 6:
        return roh
    seed = roh[5]
    aus = bytearray()
    for b in roh[6:]:
        aus.append(b ^ ((((seed << 2) ^ (seed ^ 0xFF)) & 0xFF)))
        seed = (seed + 1) & 0xFF
    return bytes(aus)


def lies_textdatei(pfad):
    roh = _lies_bytes(pfad)
    if roh[:4] == b"ScsC":
        return lese_spielstand(pfad)
    return entschluessele_3nk(roh).decode("utf-8", "replace")


def liste(text, name):
    return [m.group(1) for m in re.finditer(r"^[ \t]*%s\[\d+\]:[ \t]*(.*?)[ \t]*\r?$" % re.escape(name), text, re.M)]


_ZEICHENKETTE = re.compile(r'"(?:[^"\\\n]|\\.)*"')


def spielstand_vollstaendig(text):
    """True, wenn der Spielstand-Text vollstaendig aussieht (beginnt mit SiiNunit, endet mit der schliessenden
    Klammer, Klammern gehen auf). Schutz gegen halb geschriebene Dateien, wenn das Spiel noch speichert.
    Klammern in Texten (z. B. ein Firmenname mit "{") zaehlen nicht mit."""
    s = text.rstrip()
    if not (s.startswith("SiiNunit") and s.endswith("}")):
        return False
    ohne = _ZEICHENKETTE.sub('""', s)
    return ohne.count("{") == ohne.count("}")


def lies_album(pfad):
    if pfad and os.path.exists(pfad):
        try:
            return set(re.findall(r"^[ \t]*landmark_id:[ \t]*(\S+)", lese_spielstand(pfad), re.M))
        except Exception:
            log.warning("Fotoalbum nicht lesbar: %s", pfad, exc_info=True)
            return None
    return None


def lies_garagen(text):
    """{Stadtcode: Stufe} aller Garagen im Spielstand."""
    return {m.group(1): int(m.group(2)) for m in re.finditer(
        r"^garage\s*:\s*garage\.(\w+)\s*\{[^}]*?^\s*status:\s*(\d+)", text, re.M | re.S)}


def firmen_aufdecken(text, staedte):
    """Setzt bei den Firmen der angegebenen Staedte 'discovered' auf true (wie beim Besuch der Stadt)."""
    staedte = set(staedte)
    anzahl = [0]

    def ersetze(m):
        stadt = m.group(2).rsplit(".", 1)[-1]
        if stadt not in staedte:
            return m.group(0)
        koerper, n = re.subn(r"(discovered:\s*)false", r"\1true", m.group(3), count=1)
        anzahl[0] += n
        return m.group(1) + koerper + m.group(4)

    neu_text = re.sub(r"(company : (company\.volatile\.[\w.]+)\s*\{)(.*?)(\r?\n\})", ersetze, text, flags=re.S)
    return neu_text, anzahl[0]


_info_cache = {}


def sii_text(s):
    """Das Spiel schreibt Sonderzeichen in Texten als UTF-8-Bytes in der Form \\xe2\\x80\\x94 (hier: „—“).
    Wandelt sie zurück; Text ohne solche Folgen bleibt unverändert."""
    if "\\x" not in s:
        return s
    try:
        roh = re.sub(rb"\\x([0-9a-fA-F]{2})", lambda m: bytes([int(m.group(1), 16)]), s.encode("utf-8"))
        return roh.decode("utf-8")
    except UnicodeDecodeError:
        return s


def lies_info(ordner):
    """(Name, dependencies) eines Speicherstands aus seiner info.sii (zwischengespeichert)."""
    info = os.path.join(ordner, "info.sii")
    try:
        st = os.stat(info)
    except OSError:
        return None, []
    key = (info, st.st_mtime, st.st_size)
    if key in _info_cache:
        return _info_cache[key]
    try:
        it = lese_spielstand(info)
        m = re.search(r'^[ \t]*name:[ \t]*(?:"(.*?)"|(\S.*?))[ \t]*\r?$', it, re.M)
        name = (m.group(1) if m.group(1) is not None else m.group(2)) if m else None
        erg = (sii_text(name) if name else name, [sii_text(x.strip('"')) for x in liste(it, "dependencies")])
    except Exception:
        erg = (None, [])
    if len(_info_cache) > 300:             # alte Eintraege (fruehere Speicherungen) nicht endlos sammeln
        _info_cache.clear()
    _info_cache[key] = erg
    return erg


def profil_anzeigename(ordner):
    n = os.path.basename(os.path.normpath(ordner))
    try:
        return bytes.fromhex(n).decode("utf-8")
    except ValueError:
        return n
