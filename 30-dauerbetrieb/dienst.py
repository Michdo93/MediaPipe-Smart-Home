"""Gestenschalter als Dienst für den Dauerbetrieb (Kapitel 30).

  python3 30-dauerbetrieb/dienst.py            # Einstellungen aus config/config.yaml

Gegenüber Kapitel 24 kommen hinzu: Privatsphäre-Schalter über den Eventstream, eine
feste Bildrate, Status und Bildrate als Items, Neustart der Kamera nach Ausfällen und
ein sauberes Ende bei SIGTERM (systemctl stop).
"""
import asyncio
import logging
import signal
import sys
import time
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mpsmarthome import aufgaben, bewegung, cli, config, quellen  # noqa: E402
from mpsmarthome.entprellen import Bestaetigung  # noqa: E402
from mpsmarthome.rest import OpenHAB  # noqa: E402
from mpsmarthome.schalter import ausfuehren, offen  # noqa: E402

log = logging.getLogger("dienst")


class Dienst:
    def __init__(self, cfg, args):
        self.cfg, self.args = cfg, args
        self.items = cfg["items"]
        self.privat = False
        self.ende = asyncio.Event()
        self.status = None
        d = cfg.get("dienst", {})
        self.fps = float(d.get("fps", 10))
        self.neustart_s = float(d.get("neustart_s", 5))
        profil = Path(d.get("profil", "24-gestenschalter/wohnzimmer.yaml"))
        self.profil = yaml.safe_load(profil.read_text(encoding="utf-8"))

    async def melden(self, oh, status: str) -> None:
        if status != self.status:
            self.status = status
            log.info("Status: %s", status)
            await oh.setzen(self.items["status"], status)

    async def rueckkanal(self, oh) -> None:
        """Privatsphäre-Schalter lesen und über den Eventstream verfolgen (Kapitel 23)."""
        self.privat = await oh.zustand(self.items["privat"]) == "ON"
        async for _, wert in oh.beobachten([self.items["privat"]]):
            self.privat = wert == "ON"
            log.info("Privatsphäre: %s", wert)

    async def kamera(self, oh) -> None:
        """Äußere Schleife: Quelle öffnen, auswerten, bei Ausfall neu versuchen."""
        while not self.ende.is_set():
            try:
                quelle = quellen.oeffnen(self.cfg["kamera"]["quelle"],
                                         self.cfg["kamera"]["breite"],
                                         self.cfg["kamera"]["hoehe"])
                with quelle, aufgaben.gesten("video", anzahl=1) as erkenner:
                    await self.auswerten(oh, quelle, erkenner)
                if self.ende.is_set():
                    break
                log.warning("Quelle beendet")
            except RuntimeError as fehler:
                log.error("Kamera: %s", fehler)
            await self.melden(oh, "Kamera fehlt")
            try:
                await asyncio.wait_for(self.ende.wait(), self.neustart_s)
            except asyncio.TimeoutError:
                log.info("neuer Versuch")

    async def auswerten(self, oh, quelle, erkenner) -> None:
        formen = {k: v for k, v in self.profil["handformen"].items() if isinstance(v, dict)}
        # "bestaetigen" im Profil gilt für 25 Bilder/s; bei weniger Bildern entsprechend
        # weniger, damit die Haltezeit gleich bleibt
        n = self.profil["handformen"].get("bestaetigen", 8)
        bestaetigt = Bestaetigung(max(2, round(n * self.fps / 25)))
        spur, abstand_ms = bewegung.Spur(), 1000.0 / self.fps
        naechstes_ms, n, t0 = 0.0, 0, time.monotonic()
        datei = getattr(quelle, "datei", False)
        for bild in quelle:
            if self.ende.is_set():
                return
            if datei:                                     # Videodatei in Echtzeit abspielen
                await asyncio.sleep(1 / quelle.fps)
            jetzt = time.monotonic()
            if jetzt - t0 >= 10:                          # alle 10 s die Bildrate melden
                await oh.setzen(self.items["bildrate"], round(n / (jetzt - t0), 1))
                n, t0 = 0, jetzt
            if self.privat:
                await self.melden(oh, "privat")
                spur.leeren()
                await asyncio.sleep(0.2)
                continue
            await self.melden(oh, "aktiv")
            if bild.zeit_ms < naechstes_ms:               # Bildrate begrenzen
                await asyncio.sleep(0)
                continue
            naechstes_ms = bild.zeit_ms + abstand_ms
            n += 1
            r = erkenner.recognize_for_video(aufgaben.mp_bild(bild.bgr), bild.zeit_ms)
            form = r.gestures[0][0].category_name if r.gestures else None
            neu = bestaetigt(form if form in formen else None)
            if neu:
                await ausfuehren(oh, formen[neu], neu)
            if not offen(r, form, bild.bgr.shape):
                spur.leeren()
            else:
                spur.hinzu(bild.zeit_ms, *bewegung.handmitte(r.hand_landmarks[0]))
                geste = bewegung.wischen(spur) or bewegung.kreis(spur)
                if geste in self.profil["bewegungen"]:
                    await ausfuehren(oh, self.profil["bewegungen"][geste], geste)
                    spur.leeren()
            await asyncio.sleep(0)                        # Eventstream nicht blockieren

    async def laufen(self) -> None:
        schleife = asyncio.get_running_loop()
        for sig in (signal.SIGTERM, signal.SIGINT):
            schleife.add_signal_handler(sig, self.ende.set)
        if self.args.sekunden:
            schleife.call_later(self.args.sekunden, self.ende.set)
        async with OpenHAB.aus_config(self.cfg) as oh:
            await self.melden(oh, "startet")
            teile = [asyncio.create_task(self.rueckkanal(oh)),
                     asyncio.create_task(self.kamera(oh))]
            await self.ende.wait()
            for t in teile:
                t.cancel()
            await asyncio.gather(*teile, return_exceptions=True)
            await self.melden(oh, "beendet")


p = cli.parser(__doc__.splitlines()[0])
p.add_argument("--config", help="andere Konfigurationsdatei")
p.add_argument("--sekunden", type=float, default=0, help="nach N Sekunden beenden (Test)")
args = p.parse_args()
cli.logging_einrichten(args.verbose)
asyncio.run(Dienst(config.laden(args.config), args).laufen())
