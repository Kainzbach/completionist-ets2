# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Reiter Was fehlt."""
import logging, threading
from tkinter import ttk

from kern.kartenindex import name_trophaee, name_video
from texte import texte as tx
from texte.texte import tr

log = logging.getLogger("completionist")


class FehltTeil:
    """Reiter Was fehlt."""

    def fehlt_bauen(self):
        f = self.t_fehlt
        oben = ttk.Frame(f)
        oben.pack(fill="x")
        self.fehlt_info = ttk.Label(oben, text="", style="Klein.TLabel")
        self.fehlt_info.pack(side="left")
        ttk.Button(oben, text=tr("aktualisieren"), command=lambda: self.fehlt_laden(True)).pack(side="right")
        rahmen = ttk.Frame(f)
        rahmen.pack(fill="both", expand=True, pady=6)
        self.fehlt_baum = ttk.Treeview(rahmen, show="tree")
        sb = ttk.Scrollbar(rahmen, orient="vertical", command=self.fehlt_baum.yview)
        self.fehlt_baum.configure(yscrollcommand=sb.set)
        self.fehlt_baum.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

    def fehlt_laden(self, neu=False):
        p = self.platz
        if not p or not self.waechter:
            self.fehlt_zeigen()
            return
        if neu:
            self.fehlt_cache.pop(p, None)
        if p in self.fehlt_cache:
            self.fehlt_zeigen()
            return

        def arbeit():
            try:
                with self.sperre:
                    daten = self.waechter.was_fehlt(p)
            except Exception:
                log.exception("Was fehlt")
                daten = None
            self.q.put({"typ": "fehlt", "platz": p, "daten": daten})
        threading.Thread(target=arbeit, daemon=True).start()

    def fehlt_zeigen(self):
        b = self.fehlt_baum
        if not b.winfo_exists():
            return
        b.delete(*b.get_children())
        for k in ("stadt", "trophaee", "video", "frage", "versteckt", "garage"):
            b.tag_configure(k, foreground=self.farben[k], font=("Segoe UI", 10, "bold"))
        b.tag_configure("land", font=("Segoe UI", 10, "bold"))
        b.tag_configure("hinweis", foreground=self.p.text2)
        daten = self.fehlt_cache.get(self.platz)
        if daten is None:
            self.fehlt_info.configure(text=tr("fehlt_waehlen"))
            return
        offen = {l: d for l, d in daten.items() if any(k for k in d if not k.startswith("_"))}
        self.fehlt_info.configure(text=tr("fehlt_alles") if not offen else "")
        sp = tx.SPRACHE

        def gruppe(knoten, key, tag, eintraege):
            k = b.insert(knoten, "end", text="● %s (%d)" % (tr(key), len(eintraege)), tags=(tag,))
            for x in eintraege:
                b.insert(k, "end", text=x)
        for land in sorted(offen, key=tx.land_name):
            d = offen[land]
            knoten = b.insert("", "end", text=tx.land_name(land), open=len(offen) <= 3, tags=("land",))
            if d.get("staedte"):
                gruppe(knoten, "f_staedte", "stadt", sorted((self.stadt(s) for s in d["staedte"])))
            if d.get("album_fehlt"):
                b.insert(knoten, "end", text=tr("f_album"), tags=("hinweis",))
            if d.get("trophaeen_unbekannt"):
                b.insert(knoten, "end", text=tr("f_unbekannt"), tags=("hinweis",))
            if d.get("trophaeen"):
                gruppe(knoten, "f_trophaeen", "trophaee",
                       sorted(name_trophaee(self.index, x, sp) for x in d["trophaeen"]))
            if d.get("videos"):
                vst = d.get("_video_stadt", {})
                namen = []
                for o in d["videos"]:
                    n = name_video(self.index, o, sp)
                    namen.append(n if n != "?" else tr("aussicht_bei", self.stadt(vst.get(o)) or "?"))
                gruppe(knoten, "f_videos", "video", sorted(namen))
            fr = [tr("haendler_in", self.stadt(s)) for s in d.get("haendler", [])] + \
                 [tr("agentur_in", self.stadt(s)) for s in d.get("agenturen", [])]
            if fr:
                gruppe(knoten, "f_frage", "frage", sorted(fr))
            if d.get("versteckt"):
                vs = d["versteckt"]
                k = b.insert(knoten, "end", text="● %s (%d)" % (tr("f_versteckt"), sum(vs.values())),
                             tags=("versteckt",))
                for s, n in sorted(vs.items(), key=lambda x: self.stadt(x[0]) or ""):
                    b.insert(k, "end", text=tr("f_versteckt_stadt", self.stadt(s) if s != "?" else "?", n))
            if d.get("garage"):
                hs, stufe = d["garage"]
                b.insert(knoten, "end", text="● " + tr("f_garage", self.stadt(hs), tr("garage_%d" % min(stufe, 3))),
                         tags=("garage",))
