#!/usr/bin/env python3
"""Render the morning board with made-up data for every weather type in every season, to review the design.

Writes one PNG per case to out/mockups/ plus a contact sheet per season. No Home Assistant access needed.
"""
from pathlib import Path

from PIL import Image

import tvdash

OUT = tvdash.ROOT / "out" / "mockups"


def person(name: str, *items: tuple[str | None, str]) -> dict:
    return {"name": name, "items": [{"time": t, "title": title} for t, title in items]}


NEWS = [
    "Kabinet presenteert nieuwe plannen voor woningbouw",
    "Treinen rijden komend weekend minder door werkzaamheden",
    "Ajax wint spektakelstuk in de Johan Cruijff ArenA",
]

# A normal, busy and an empty agenda so the layout is checked against all three.
NORMAL = [
    person("Ben", (None, "🏢 Op kantoor"), ("12:30", "🚌 Kids uit"), ("19:30", "Padel met Tim")),
    person("Anna", ("08:30", "Tandarts"), ("16:00", "Developer meeting 📅")),
    person("Kids", ("08:30", "Schoolreisje groep 6"), ("16:00", "Zwemles C-diploma"), ("18:00", "Rugby training")),
]
BUSY = [
    person("Ben", (None, "🏢 Op kantoor"), ("08:15", "Standup"), ("10:00", "Klantgesprek over de planning van Q1"),
           ("12:30", "🚌 Kids uit"), ("14:00", "Retro"), ("15:30", "Bellen met de accountant"), ("17:00", "Boodschappen doen")),
    person("Anna", (None, "🐺"), ("08:30", "APK en kleine beurt"), ("09:30", "Overleg"), ("12:00", "Lunch met Sophie"),
           ("16:00", "Company session including food and drink"), ("19:00", "Yoga")),
    person("Kids", ("08:30", "Ouderavond groep 6"), ("09:30", "Fluitles"), ("14:30", "HPV-vaccinatie"),
           ("16:00", "Zwemles C-diploma"), ("17:00", "Voetbaltraining"), ("18:00", "Rugby training"), ("19:00", "Kinderfeestje")),
]
EMPTY = [person("Ben"), person("Anna"), person("Kids")]

# The weather types of the board: file name -> Open-Meteo code
WEATHER = {"zonnig": 0, "half-bewolkt": 2, "bewolkt": 3, "mist": 45, "motregen": 51, "regen": 63, "sneeuw": 73, "onweer": 95}
# season -> (a Wednesday in it, minimum, maximum); snow gets freezing temperatures in every season
SEASONS = {"lente": ("2026-04-15", 7, 15), "zomer": ("2026-07-08", 16, 27),
           "herfst": ("2026-10-14", 8, 14), "winter": ("2026-01-14", -1, 5)}
# Varied per case, so the layout is checked with quiet, busy and empty days: (agenda, wissel, bins, bags)
DAYS = [
    (NORMAL, "mama", ["Restafval"], ["Zwemspullen"]),
    (NORMAL, None, ["Papier"], []),
    (NORMAL, None, ["PMD"], ["Gymspullen"]),
    (BUSY, "papa", [], ["Rugbyspullen"]),
    (NORMAL, "papa", ["GFT"], []),
    (NORMAL, None, ["GFT", "PMD"], ["Zwemspullen", "Gymspullen"]),
    (BUSY, "mama", [], ["Sportkleding aan"]),
    (EMPTY, None, [], []),
]


def clothing(code: int, lo: int, hi: int) -> tuple[str, str, bool]:
    mean = (lo + hi) / 2
    return ("Korte broek" if hi >= 22 else "Lange broek",
            "Geen jas" if mean >= 18 else "Dunne jas" if mean >= 8 else "Dikke jas", code in (51, 63, 95))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for s, (season, (day, low, high)) in enumerate(SEASONS.items()):
        names = []
        for i, (kind, code) in enumerate(WEATHER.items()):
            lo, hi = (-4, 0) if kind == "sneeuw" else (low, high)
            legs, jacket, umbrella = clothing(code, lo, hi)
            people, wissel, bins, bags = DAYS[(i + s) % len(DAYS)]
            people = [dict(p) for p in people]
            if wissel:
                people[2]["wissel"] = wissel   # the Kids card
            data = {
                "date": day, "weekday": 0, "bins": bins, "bags": bags, "people": people, "news": NEWS,
                "weather": {"code": code, "min": lo, "max": hi, "legs": legs, "jacket": jacket, "umbrella": umbrella},
            }
            names.append(f"{season}-{kind}")
            tvdash.render(tvdash.MORNING.as_uri(), OUT / f"{names[-1]}.png", data)
            print("wrote", OUT / f"{names[-1]}.png")

        # Contact sheet of the season: two columns, four rows, each tile 960x540.
        sheet = Image.new("RGB", (1920, 540 * 4))
        for i, name in enumerate(names):
            tile = Image.open(OUT / f"{name}.png").convert("RGB").resize((960, 540), Image.LANCZOS)
            sheet.paste(tile, ((i % 2) * 960, (i // 2) * 540))
        sheet.save(OUT / f"overzicht-{season}.png")
        print("wrote", OUT / f"overzicht-{season}.png")


if __name__ == "__main__":
    main()
