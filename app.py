"""
app.py — OverlapsAI Roster Parser
Flask + pdfplumber | Deploy on Railway
"""
import io, re, base64, json
from flask import Flask, request, jsonify
import pdfplumber

app = Flask(__name__)

MONTHS = {
    'january':'01','february':'02','march':'03','april':'04',
    'may':'05','june':'06','july':'07','august':'08',
    'september':'09','october':'10','november':'11','december':'12'
}
ROLE_MAP = {'CP':'P1','FO':'P2'}

DATE_RE = re.compile(
    r'(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun),\s+(\d{1,2})\s+'
    r'(January|February|March|April|May|June|July|August|September|October|November|December)'
    r'\s+(\d{4})', re.I)

FLIGHT_RE = re.compile(
    r'(IX\d{3,4})\s+(\d{2}:\d{2})\s*-\s*(\d{2}:\d{2})(?:\s*\+\d)?\s+'
    r'([A-Z]{3})\s*-\s*([A-Z]{3})\s+(CP|FO)\s+Flight\s+Time:\s+(\d{2}:\d{2})', re.I)


def parse_roster(pdf_bytes: bytes) -> list:
    flights = []
    current_date = None

    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        for page in pdf.pages:
            words = page.extract_words(x_tolerance=3, y_tolerance=3)

            # Group words by Y coordinate (2pt bucket = same visual row)
            rows: dict = {}
            for w in words:
                key = round(w['top'] / 2) * 2
                rows.setdefault(key, []).append(w)

            for key in sorted(rows):
                row_text = ' '.join(
                    w['text'] for w in sorted(rows[key], key=lambda w: w['x0'])
                ).strip()

                dm = DATE_RE.search(row_text)
                if dm:
                    dd   = dm.group(1).zfill(2)
                    mm   = MONTHS[dm.group(2).lower()]
                    yyyy = dm.group(3)
                    current_date = f"{dd}/{mm}/{yyyy}"
                    continue

                fm = FLIGHT_RE.search(row_text)
                if fm and current_date:
                    role = fm.group(6).upper()
                    flights.append({
                        'flightNumber': fm.group(1).upper(),
                        'depTime':      fm.group(2),
                        'arrTime':      fm.group(3),
                        'departure':    fm.group(4).upper(),
                        'arrival':      fm.group(5).upper(),
                        'role':         role,
                        'dgcaRole':     ROLE_MAP.get(role, 'P2'),
                        'flightTime':   fm.group(7),
                        'date':         current_date,
                    })

    return flights


@app.route('/api/parse-roster', methods=['POST', 'OPTIONS'])
def parse_roster_endpoint():
    if request.method == 'OPTIONS':
        return _cors(jsonify({}), 200)

    try:
        body = request.get_json(force=True)
        b64  = body.get('pdfBase64', '')
        if not b64:
            return _cors(jsonify({'error': 'No PDF data received'}), 400)

        if ',' in b64:
            b64 = b64.split(',', 1)[1]

        pdf_bytes = base64.b64decode(b64)
        flights   = parse_roster(pdf_bytes)

        print(f"✅ Parsed {len(flights)} flights")
        return _cors(jsonify(flights), 200)

    except Exception as e:
        print(f"🔥 Error: {e}")
        return _cors(jsonify({'error': str(e)}), 500)


@app.route('/health')
def health():
    return jsonify({'status': 'ok', 'service': 'overlapsai-parser'})


def _cors(response, status):
    response.status_code = status
    response.headers['Access-Control-Allow-Origin']  = '*'
    response.headers['Access-Control-Allow-Methods'] = 'POST, OPTIONS'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
    return response


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
