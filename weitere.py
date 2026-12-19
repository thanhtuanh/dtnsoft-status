#!/usr/bin/env python
"""Weitere öffentliche Dienste neben GPAA: Website dtnsoft.de, Anmeldung (Keycloak), Warenwirtschaft eines Kunden. Nur lesen, kein Login. Exit 0 = alles wie erwartet.

Kundenadressen stehen nicht im Code (vertraulich), sondern im Secret KUNDE_URLS: Einträge „URL|Status|Ziel“ durch „;“ getrennt (Ziel leer = egal).
Im Protokoll erscheint nur „Kunde 1, 2, …“."""
import os
import sys
import urllib.error
import urllib.request

# (URL, erwarteter Status, erwartetes Ziel nach Weiterleitungen oder None)
ERWARTET = [
    ("https://dtnsoft.de/", 200, None), ("https://www.dtnsoft.de/", 200, None), ("https://dtnsoft.de/steuerkanzleien.html", 200, None),
    ("https://keycloak.dtnsoft.de/realms/gpaa", 200, None),
] + [(u, int(st), z or None) for u, st, z in (e.split("|") for e in os.environ.get("KUNDE_URLS", "").split(";") if e.strip())]
KUNDE = {u for u, _, _ in ERWARTET if "dtnsoft.de" not in u}


def holen(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "dtnsoft-status"}), timeout=15) as r: return r.status, r.geturl()
    except urllib.error.HTTPError as e: return e.code, e.geturl()
    except Exception as e: return 0, f"{type(e).__name__}: {e}"


def main():
    rot = 0
    for url, status, ziel in ERWARTET:
        st, end = holen(url)
        ok = st == status and (ziel is None or end == ziel)
        rot += not ok
        name = f"Kunde {sorted(KUNDE).index(url) + 1}" if url in KUNDE else url
        zeige = (lambda x: "(Ziel)") if url in KUNDE else (lambda x: x)
        print(f"{'✅' if ok else '❌'} {name} → {st}{'' if ziel is None else ' ' + zeige(end)}" + ("" if ok else f"   (erwartet {status}{'' if ziel is None else ' ' + zeige(ziel)})"))
    print(f"\nERGEBNIS: {len(ERWARTET) - rot} / {len(ERWARTET)} OK")
    return 1 if rot else 0


if __name__ == "__main__": sys.exit(main())
