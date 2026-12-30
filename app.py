"""POST /api/parse-roster with {"pdfBase64": "..."} returns the flights as JSON."""
import base64
import binascii
import logging
import os

from flask import Flask, jsonify, request
from pdfminer.pdfparser import PDFSyntaxError
from pdfplumber.utils.exceptions import PdfminerException

from parser import parse_roster

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 14 * 1024 * 1024   # a 10 MB PDF is about 13.4 MB in base64


@app.post("/api/parse-roster")
def parse_roster_endpoint():
    body = request.get_json(silent=True)
    encoded = body.get("pdfBase64") if isinstance(body, dict) else None
    if not isinstance(encoded, str) or not encoded:
        return jsonify(error="Send the PDF as base64 in pdfBase64"), 400
    try:
        pdf = base64.b64decode(encoded.rsplit(",", 1)[-1], validate=True)
    except binascii.Error:
        return jsonify(error="pdfBase64 isn't valid base64"), 400
    if not pdf.startswith(b"%PDF-"):
        return jsonify(error="That file isn't a PDF"), 400
    try:
        return jsonify(parse_roster(pdf))
    except (PDFSyntaxError, PdfminerException):
        return jsonify(error="That PDF can't be read"), 400
    except Exception:
        logging.exception("Parsing failed")
        return jsonify(error="Something went wrong while reading the PDF"), 500


@app.errorhandler(413)
def too_large(_):
    return jsonify(error="The PDF must be under 10 MB"), 413


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.after_request
def cors(response):
    response.headers["Access-Control-Allow-Origin"] = os.environ.get("ALLOWED_ORIGIN", "*")
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return response


if __name__ == "__main__":
    app.run(port=8080)
