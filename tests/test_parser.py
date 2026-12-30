import base64
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT))
from app import app  # noqa: E402
from parser import parse_lines, parse_roster, rows  # noqa: E402

CASES = json.loads((ROOT / "tests/cases.json").read_text())
SAMPLE = (ROOT / "sample/sample-roster.pdf").read_bytes()


@pytest.fixture
def client():
    return app.test_client()


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["name"])
def test_lines(case):
    assert parse_lines(case["lines"]) == case["flights"]


def test_words_at_slightly_different_heights_stay_on_one_line():
    word = lambda text, x, top: {"text": text, "x0": x, "top": top}
    words = [word("DEL", 90, 100.9), word("ZZ612", 10, 101.1), word("06:15", 50, 99.0), word("next", 10, 114)]
    assert rows(words) == ["ZZ612 06:15 DEL", "next"]


def test_sample_pdf():
    flights = parse_roster(SAMPLE)
    assert flights == json.loads((ROOT / "sample/expected.json").read_text())


def send(client, data):
    return client.post("/api/parse-roster", json={"pdfBase64": data})


def test_endpoint_accepts_plain_base64_and_data_urls(client):
    encoded = base64.b64encode(SAMPLE).decode()
    for body in (encoded, f"data:application/pdf;base64,{encoded}"):
        response = send(client, body)
        assert response.status_code == 200 and len(response.json) == 16


@pytest.mark.parametrize("body", ["", 5, None, "not base64!", base64.b64encode(b"hello").decode(), base64.b64encode(b"%PDF-1.4 broken").decode()])
def test_bad_files_get_a_clear_400(client, body):
    response = send(client, body)
    assert response.status_code == 400 and response.json["error"]


def test_large_file_is_refused(client):
    assert send(client, "A" * (15 * 1024 * 1024)).status_code == 413


def test_browser_preflight(client):
    response = client.options("/api/parse-roster")
    assert response.status_code == 200 and response.headers["Access-Control-Allow-Headers"] == "Content-Type"
