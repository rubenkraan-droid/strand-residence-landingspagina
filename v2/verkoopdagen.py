#!/usr/bin/env python3
"""Zet de reeks verkoopdagen in src/ en in de geplakte GHL-blokken (zonder build.py,
want build.py schrijft GitHub-beeld-URL's en de geplakte blokken gebruiken GHL Media Storage).

Gebruik (vanuit v2):  python3 verkoopdagen.py vr-za 2027-01-29 7
                      python3 verkoopdagen.py do-vr 2027-01-28 8
Eerste datum = de eerste dag van de eerste verkoopdag; daarna elke drie weken, zo vaak als het getal zegt.
Neem alleen data op die in het feitenblad staan.

Daarna in GHL opnieuw plakken, op NL-control, variant B en DE: blok 2 en de kop boven het aanmeldformulier.
Pushen naar GitHub past ook de datum in de mails aan (Supabase-functie sr-verkoopdag leest NL-blok-2)."""
import re, sys, pathlib, datetime as dt

HIER = pathlib.Path(__file__).resolve().parent
NL_MND = "januari februari maart april mei juni juli augustus september oktober november december".split()
DE_MND = "Januar Februar März April Mai Juni Juli August September Oktober November Dezember".split()
DAGEN = {"do-vr": (("Donderdag", "vrijdag"), ("Donnerstag", "Freitag")),
         "vr-za": (("Vrijdag", "zaterdag"), ("Freitag", "Samstag"))}

ritme, start = sys.argv[1], dt.date.fromisoformat(sys.argv[2])
(nl1, nl2), (de1, de2) = DAGEN[ritme]
aantal = int(sys.argv[3]) if len(sys.argv) > 3 else 8
reeks = [start + dt.timedelta(weeks=3 * i) for i in range(aantal)]


def li_nl(a, b, ind):
    m = NL_MND[a.month - 1]
    tekst = (f"{nl1} {a.day} en {nl2} {b.day} {m} {a.year}" if a.month == b.month
             else f"{nl1} {a.day} {m} en {nl2} {b.day} {NL_MND[b.month - 1]} {b.year}")
    return f'{ind}<li data-eind="{b.isoformat()}">{tekst}</li>'


def li_de(a, b, ind):
    m = DE_MND[a.month - 1]
    tekst = (f"{de1}, {a.day}. und {de2}, {b.day}. {m} {a.year}" if a.month == b.month
             else f"{de1}, {a.day}. {m} und {de2}, {b.day}. {DE_MND[b.month - 1]} {b.year}")
    return f'{ind}<li data-eind="{b.isoformat()}">{tekst}</li>'


def zet(pad, maak):
    tekst = pad.read_text()
    m = re.search(r'(<ol class="data">\n)((?:[ \t]*<li data-eind=.*?</li>\n)+)', tekst)
    assert m, f"geen datumlijst in {pad}"
    ind = re.match(r"[ \t]*", m.group(2)).group(0)
    nieuw = "".join(maak(a, a + dt.timedelta(days=1), ind) + "\n" for a in reeks)
    tekst = tekst[:m.start(2)] + nieuw + tekst[m.end(2):]
    pad.write_text(tekst)
    print("bijgewerkt:", pad.relative_to(HIER))


KOPPEN = (("ghl/NL-kop-verkoopweekend.html", li_nl), ("ghl/DE-kop-verkaufswochenende.html", li_de))
eerste, laatste = reeks[0], reeks[-1]
NL = ("src/nl.html", "voorbeeld-nl.html", "ghl/NL-blok-2-onder-formulieren.html")
DE = ("src/de.html", "voorbeeld-de.html", "ghl/DE-blok-2-onder-formulieren.html")
for naam in NL:
    zet(HIER / naam, li_nl)
for naam in DE:
    zet(HIER / naam, li_de)
for naam, maak in KOPPEN:  # datum boven het aanmeldformulier
    zet(HIER / naam, maak)

# toelichting in de bron
for nl in (HIER / n for n in NL):
  nl.write_text(re.sub(r"<!-- Data: .*? -->",
    f"<!-- Data: vanaf {eerste.day} en {eerste.day + 1} {NL_MND[eerste.month - 1]} {eerste.year} elke drie weken op "
    f"{nl1.lower()} en {nl2} (Ruben, 21 december 2026). Een script haalt verstreken data weg; alleen de eerstvolgende "
    f"verkoopdagen zijn zichtbaar. Na {laatste.day + 1} {NL_MND[laatste.month - 1]} {laatste.year} de lijst aanvullen. -->",
    nl.read_text(), count=1))
for de in (HIER / n for n in DE):
  de.write_text(re.sub(r"<!-- Termine: .*? -->",
    f"<!-- Termine: ab {eerste.day}. und {eerste.day + 1}. {DE_MND[eerste.month - 1]} {eerste.year} alle drei Wochen "
    f"{de1} und {de2} (Ruben, 21 december 2026). Ein Script entfernt vergangene Termine; nur der nächste Termin ist "
    f"sichtbar. Nach dem {laatste.day + 1}. {DE_MND[laatste.month - 1]} {laatste.year} ergänzen. -->",
    de.read_text(), count=1))
