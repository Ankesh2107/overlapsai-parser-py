"""Builds sample-roster.pdf. The airline, the pilot and every flight are invented. Needs: pip install reportlab"""
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

DAYS = [
    ("Thu, 1 January 2026", ["ZZ612 06:15 - 08:25 DEL - BOM", "ZZ613 09:10 - 11:20 BOM - DEL"], "FO"),
    ("Fri, 2 January 2026", ["ZZ418 07:05 - 08:40 DEL - JLR", "ZZ419 09:20 - 10:55 JLR - DEL", "ZZ702 13:10 - 15:50 DEL - BLR"], "FO"),
    ("Sat, 3 January 2026", ["ZZ703 08:30 - 11:15 BLR - DEL"], "FO"),
    ("Sun, 4 January 2026", ["Off duty"], None),
    ("Mon, 5 January 2026", ["Standby 04:00 - 12:00 DEL"], None),
    ("Tue, 6 January 2026", ["ZZ530 17:20 - 19:35 DEL - CCU", "ZZ531 20:25 - 22:55 CCU - DEL"], "FO"),
    ("Wed, 7 January 2026", ["ZZ288 23:40 - 01:25 +1 DEL - JLR"], "FO"),
    ("Thu, 8 January 2026", ["Off duty"], None),
    ("Fri, 9 January 2026", ["ZZ289 06:50 - 08:30 JLR - DEL", "ZZ840 11:15 - 14:10 DEL - COK"], "FO"),
    ("Sat, 10 January 2026", ["ZZ841 07:00 - 10:05 COK - DEL"], "FO"),
    ("Sun, 11 January 2026", ["Off duty"], None),
    ("Mon, 12 January 2026", ["ZZ350 05:55 - 08:10 DEL - HYD", "ZZ351 09:00 - 11:20 HYD - DEL"], "CP"),
    ("Tue, 13 January 2026", ["ZZ966 14:30 - 16:00 DEL - AMD", "ZZ967 16:45 - 18:15 AMD - DEL"], "CP"),
    ("Wed, 14 January 2026", ["Travel as passenger ZZ120 DEL - BOM"], None),
]


def minutes(line):
    dep, arr = line.split()[1], line.split()[3]
    a, b = (int(t[:2]) * 60 + int(t[3:]) for t in (dep, arr))
    return (b - a) % 1440


pdf = canvas.Canvas(str(Path(__file__).with_name("sample-roster.pdf")), pagesize=A4, invariant=1)
pdf.setTitle("Sample roster")
y = 780
pdf.setFont("Helvetica-Bold", 18)
pdf.drawString(50, y, "Sample Air crew roster")
pdf.setFont("Helvetica", 10)
pdf.drawString(50, y - 18, "1 to 14 January 2026. Invented for testing. No real airline, pilot or flight.")
y -= 56
for day, items, role in DAYS:
    pdf.setFont("Helvetica-Bold", 11)
    pdf.drawString(50, y, day)
    pdf.setFont("Helvetica", 10)
    for item in items:
        y -= 16
        if role:
            parts, t = item.split(), minutes(item)
            code, times, route = parts[0], " ".join(parts[1:-3]), " ".join(parts[-3:])
            pdf.drawString(70, y, code)
            pdf.drawString(130, y + 0.6, times)     # real rosters rarely line up exactly
            pdf.drawString(240, y, route)
            pdf.drawString(320, y - 0.5, role)
            pdf.drawString(360, y, f"Flight Time: {t // 60:02d}:{t % 60:02d}")
        else:
            pdf.drawString(70, y, item)
    y -= 26
pdf.save()
