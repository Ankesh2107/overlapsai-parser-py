"""Turns an airline roster PDF into a list of flights.

demo/roster.js is the same logic for the browser. Both are tested against tests/cases.json.
"""
import io
import re

import pdfplumber

MAX_PAGES = 40
MONTHS = "january february march april may june july august september october november december".split()
LOGBOOK_ROLE = {"CP": "P1", "FO": "P2"}   # captain logs as P1, first officer as P2

DATE = re.compile(rf"\b(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun)[a-z]*,\s+(\d{{1,2}})\s+({'|'.join(MONTHS)})\s+(\d{{4}})", re.I)
FLIGHT = re.compile(
    r"\b((?:[A-Z]{2}|[A-Z]\d|\d[A-Z])\s?\d{2,4})\s+(\d{2}:\d{2})\s*-\s*(\d{2}:\d{2})\s*(\+\d)?\s+"
    r"([A-Z]{3})\s*-\s*([A-Z]{3})\s+(CP|FO)\s+Flight\s+Time:\s+(\d{1,2}:\d{2})", re.I)


def parse_lines(lines) -> list[dict]:
    """A date line applies to every flight below it, until the next date."""
    flights, day = [], None
    for line in lines:
        if found := DATE.search(line):
            day = f"{int(found[1]):02d}/{MONTHS.index(found[2].lower()) + 1:02d}/{found[3]}"
        elif day and (found := FLIGHT.search(line)):
            number, dep, arr, plus, origin, destination, role, time = found.groups()
            flights.append({
                "flightNumber": number.upper().replace(" ", ""), "date": day,
                "departure": origin.upper(), "arrival": destination.upper(), "depTime": dep, "arrTime": arr,
                "arrivesNextDay": bool(plus) or arr < dep,
                "role": role.upper(), "dgcaRole": LOGBOOK_ROLE[role.upper()], "flightTime": time.zfill(5),
            })
    return flights


def rows(words, tolerance=3) -> list[str]:
    """Joins words that sit on the same line. PDFs store words, not lines, and heights differ slightly."""
    lines = []
    for word in sorted(words, key=lambda w: w["top"]):
        if lines and word["top"] - lines[-1][0]["top"] <= tolerance:
            lines[-1].append(word)
        else:
            lines.append([word])
    return [" ".join(w["text"] for w in sorted(line, key=lambda w: w["x0"])) for line in lines]


def parse_roster(pdf_bytes: bytes) -> list[dict]:
    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        return parse_lines(line for page in pdf.pages[:MAX_PAGES] for line in rows(page.extract_words()))
