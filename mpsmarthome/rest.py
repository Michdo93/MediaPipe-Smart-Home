"""Anbindung an openHAB über die REST-API (Kapitel 22 und 23).

Verwendet python-openhab-rest-client (AsyncOpenHABClient, AsyncItems, AsyncEvents) und
ergänzt, was eine Kamera-Steuerung braucht:
  * nur senden, wenn sich der Wert geändert hat (sonst Befehlsflut beim Dimmen per Geste)
  * Mindestabstand je Item
  * Fehler protokollieren statt das Programm zu beenden
  * beobachten(): Zustandsänderungen über den Eventstream (Server-Sent Events)
"""
from __future__ import annotations

import asyncio
import logging
import time
from typing import Any, AsyncIterator, Dict, Iterable, Optional, Tuple

from openhab import AsyncEvents, AsyncItems, AsyncOpenHABClient, aiterSSEEvents

log = logging.getLogger("mprest")


class OpenHAB:
    def __init__(self, url: str, token: str = "", min_abstand: float = 0.2):
        self.client = AsyncOpenHABClient(url=url, token=token or None)
        self.items: Optional[AsyncItems] = None
        self.min_abstand = min_abstand
        self._letzter: Dict[str, str] = {}
        self._zeit: Dict[str, float] = {}

    @classmethod
    def aus_config(cls, cfg: Dict[str, Any]) -> "OpenHAB":
        oh = cfg["openhab"]
        return cls(oh["url"], oh.get("token", ""), float(oh.get("min_abstand", 0.2)))

    async def __aenter__(self) -> "OpenHAB":
        await self.client.__aenter__()
        if not self.client.isLoggedIn:
            log.warning("openHAB unter %s nicht erreichbar oder Token ungültig",
                        self.client.url)
        self.items = AsyncItems(self.client)
        return self

    async def __aexit__(self, *exc) -> None:
        await self.client.__aexit__(*exc)

    async def senden(self, item: str, befehl: Any, immer: bool = False) -> bool:
        """sendCommand mit Doppel- und Ratenfilter. True = gesendet."""
        wert = str(befehl)
        jetzt = time.monotonic()
        if not immer:
            if self._letzter.get(item) == wert:
                return False
            if jetzt - self._zeit.get(item, 0.0) < self.min_abstand:
                return False
        self._letzter[item] = wert
        self._zeit[item] = jetzt
        try:
            antwort = await self.items.sendCommand(item, wert)
        except Exception as fehler:            # Netzwerk, Zeitüberschreitung ...
            log.error("sendCommand %s=%s fehlgeschlagen: %s", item, wert, fehler)
            self._letzter.pop(item, None)
            return False
        if isinstance(antwort, dict) and "error" in antwort:
            log.error("sendCommand %s=%s: %s", item, wert, antwort["error"])
            self._letzter.pop(item, None)
            return False
        return True

    async def setzen(self, item: str, zustand: Any) -> bool:
        """postUpdate – Zustand melden, ohne einen Befehl auszulösen."""
        antwort = await self.items.postUpdate(item, str(zustand))
        if isinstance(antwort, dict) and "error" in antwort:
            log.error("postUpdate %s=%s: %s", item, zustand, antwort["error"])
            return False
        return True

    async def zustand(self, item: str) -> Optional[str]:
        antwort = await self.items.getItemState(item)
        if isinstance(antwort, str):
            return antwort.strip()
        log.warning("Zustand von %s nicht lesbar: %s", item, antwort)
        return None

    async def beobachten(self, namen: Iterable[str]) -> AsyncIterator[Tuple[str, str]]:
        """(Item, neuer Zustand) für jede Zustandsänderung; verbindet bei Abbruch neu."""
        themen = ",".join(f"openhab/items/{n}/statechanged" for n in namen)
        ereignisse = AsyncEvents(self.client)
        while True:
            strom = await ereignisse.getEvents(themen)
            if isinstance(strom, dict):
                log.warning("Eventstream nicht verfügbar (%s), neuer Versuch in 3 s",
                            strom["error"])
                await asyncio.sleep(3)
                continue
            try:
                async for e in aiterSSEEvents(strom):
                    yield e["topic"].split("/")[2], str(e["payload"].get("value"))
            except asyncio.CancelledError:
                raise
            except Exception as fehler:
                log.warning("Eventstream unterbrochen (%s), neuer Versuch in 3 s", fehler)
            finally:
                strom.close()
            await asyncio.sleep(3)
