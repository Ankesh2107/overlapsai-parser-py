# Roster parser

Reads a pilot's roster PDF and returns every flight, ready for a logbook.

**[Try it in your browser](https://ankesh2107.github.io/overlapsai-parser-py/)**. Press *Use the sample roster*, or drop in your own PDF. The file never leaves the page.

## What it does

A roster is a table drawn as loose words on a page. The parser groups words into rows by their height on the page, remembers the last date it saw, and reads each flight row:

```
Wednesday, 7 January 2026
ZZ288  23:40 - 01:25 +1  DEL - JLR  FO  Flight Time: 01:45
```

```json
{"flightNumber": "ZZ288", "date": "07/01/2026", "departure": "DEL", "arrival": "JLR",
 "depTime": "23:40", "arrTime": "01:25", "arrivesNextDay": true,
 "role": "FO", "dgcaRole": "P2", "flightTime": "01:45"}
```

- Any two-character airline code works, not only one airline's.
- A landing after midnight is marked, whether or not the roster prints `+1`.
- Days off, standby and flying as a passenger are skipped.
- `dgcaRole` is the role the Indian logbook asks for: captain is P1, first officer is P2.

## Two versions, one set of tests

| | Runs in | Reads PDFs with |
|---|---|---|
| `parser.py` + `app.py` | a Flask API | pdfplumber |
| `demo/roster.js` | the browser | pdf.js |

Both are tested against the same `tests/cases.json` and must find the same 16 flights in `sample/sample-roster.pdf`, so they can't drift apart.

## Run it

```bash
pip install -r requirements-dev.txt
python app.py                      # http://localhost:8080
python -m pytest                   # Python tests
npm test                           # JavaScript tests, nothing to install
python -m http.server 4105         # the demo page
```

```bash
curl localhost:8080/api/parse-roster -H 'content-type: application/json' \
  -d "{\"pdfBase64\": \"$(base64 -w0 sample/sample-roster.pdf)\"}"
```

A file that isn't a readable PDF gets a 400 with the reason; one over 10 MB gets a 413. Set `ALLOWED_ORIGIN` to limit which site may call the API.

## Limits

It reads one roster layout, the one in `sample/`. Scanned rosters have no text to read, so they return no flights. The airline, pilot and flights in the sample are invented.
