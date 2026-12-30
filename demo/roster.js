// The same rules as parser.py. Both are tested against tests/cases.json.
const MONTHS = 'january february march april may june july august september october november december'.split(' ');
const DATE = new RegExp(`\\b(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun)[a-z]*,\\s+(\\d{1,2})\\s+(${MONTHS.join('|')})\\s+(\\d{4})`, 'i');
const FLIGHT = /\b((?:[A-Z]{2}|[A-Z]\d|\d[A-Z])\s?\d{2,4})\s+(\d{2}:\d{2})\s*-\s*(\d{2}:\d{2})\s*(\+\d)?\s+([A-Z]{3})\s*-\s*([A-Z]{3})\s+(CP|FO)\s+Flight\s+Time:\s+(\d{1,2}:\d{2})/i;
const LOGBOOK_ROLE = { CP: 'P1', FO: 'P2' };

export function parseLines(lines) {
  const flights = [];
  let day = null;
  for (const line of lines) {
    const date = DATE.exec(line);
    if (date) {
      day = `${date[1].padStart(2, '0')}/${String(MONTHS.indexOf(date[2].toLowerCase()) + 1).padStart(2, '0')}/${date[3]}`;
      continue;
    }
    const found = day && FLIGHT.exec(line);
    if (!found) continue;
    const [, number, depTime, arrTime, plus, from, to, role, time] = found;
    flights.push({
      flightNumber: number.toUpperCase().replace(' ', ''), date: day,
      departure: from.toUpperCase(), arrival: to.toUpperCase(), depTime, arrTime,
      arrivesNextDay: Boolean(plus) || arrTime < depTime,
      role: role.toUpperCase(), dgcaRole: LOGBOOK_ROLE[role.toUpperCase()], flightTime: time.padStart(5, '0'),
    });
  }
  return flights;
}

/** Joins words that sit on the same line. Each word is { text, x0, top }. */
export function rows(words, tolerance = 3) {
  const lines = [];
  for (const word of [...words].sort((a, b) => a.top - b.top)) {
    const line = lines.at(-1);
    if (line && word.top - line[0].top <= tolerance) line.push(word); else lines.push([word]);
  }
  return lines.map((line) => line.sort((a, b) => a.x0 - b.x0).map((w) => w.text).join(' '));
}

export const minutes = (time) => time.split(':').reduce((h, m) => h * 60 + Number(m), 0);
export const hours = (total) => `${String(Math.floor(total / 60)).padStart(2, '0')}:${String(total % 60).padStart(2, '0')}`;
