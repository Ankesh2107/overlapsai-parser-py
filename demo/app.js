import { hours, minutes, parseLines, rows } from './roster.js';

const PDFJS = 'https://cdn.jsdelivr.net/npm/pdfjs-dist@5.4.296/build/';
const $ = (id) => document.getElementById(id);
const bay = $('bay'), status = $('status');
let flights = [], pdfjs, job = 0;

async function readLines(data) {
  pdfjs ??= await import(`${PDFJS}pdf.min.mjs`);
  // A worker from another site must be started through a small local script.
  pdfjs.GlobalWorkerOptions.workerSrc ||= URL.createObjectURL(new Blob([`import '${PDFJS}pdf.worker.min.mjs';`], { type: 'text/javascript' }));
  const pdf = await pdfjs.getDocument({ data }).promise;
  const lines = [];
  for (let n = 1; n <= Math.min(pdf.numPages, 40); n++) {
    const page = await pdf.getPage(n);
    const { items } = await page.getTextContent();
    const words = items.filter((i) => i.str?.trim()).map((i) => ({ text: i.str.trim(), x0: i.transform[4], top: page.view[3] - i.transform[5] }));
    lines.push(...rows(words));
  }
  await pdf.destroy();
  return lines;
}

const el = (tag, className, text) => Object.assign(document.createElement(tag), { className: className || '', textContent: text ?? '' });
function cell(big, small) {
  const span = el('span');
  span.append(el('b', '', big), el('small', '', small));
  return span;
}

function show() {
  bay.replaceChildren();
  let day = '';
  flights.forEach((f, i) => {
    if (f.date !== day) {
      day = f.date;
      const [d, m, y] = day.split('/').map(Number);
      bay.append(el('li', 'day', new Date(y, m - 1, d).toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'long' })));
    }
    const strip = el('li', `strip ${f.dgcaRole.toLowerCase()}`);
    strip.style.setProperty('--i', Math.min(i, 14));
    strip.append(cell(f.flightNumber, f.date), cell(f.departure, `off ${f.depTime}`), cell(f.arrival, `on ${f.arrTime}${f.arrivesNextDay ? ' next day' : ''}`), cell(f.flightTime, 'flight time'), cell(f.dgcaRole, 'role'));
    bay.append(strip);
  });
  const sum = (list) => hours(list.reduce((t, f) => t + minutes(f.flightTime), 0));
  $('count').textContent = flights.length;
  $('time').textContent = sum(flights);
  $('p1').textContent = sum(flights.filter((f) => f.dgcaRole === 'P1'));
  $('p2').textContent = sum(flights.filter((f) => f.dgcaRole === 'P2'));
  $('totals').hidden = $('exports').hidden = !flights.length;
}

async function open(load) {
  const mine = ++job;
  status.textContent = 'Reading the PDF';
  try {
    const found = parseLines(await readLines(new Uint8Array(await load())));
    if (mine !== job) return;   // a newer file was opened meanwhile
    flights = found;
    show();
    status.textContent = flights.length ? '' : 'No flights found. This reads rosters with lines like “ZZ612 06:15 - 08:25 DEL - BOM FO Flight Time: 02:10”.';
  } catch (error) {
    if (mine !== job) return;
    console.error(error);
    status.textContent = error.name === 'InvalidPDFException' ? 'That file isn’t a readable PDF.' : error.name === 'PasswordException' ? 'That PDF needs a password. Save a copy without one first.' : 'The PDF reader couldn’t start. Check your connection and try again.';
  }
}

$('sample').onclick = () => open(async () => (await fetch('sample/sample-roster.pdf')).arrayBuffer());
$('file').onchange = (e) => { const [file] = e.target.files; e.target.value = ''; if (file) open(() => file.arrayBuffer()); };
addEventListener('dragover', (e) => { e.preventDefault(); bay.classList.add('over'); });
addEventListener('dragleave', (e) => { if (!e.relatedTarget) bay.classList.remove('over'); });
addEventListener('drop', (e) => { e.preventDefault(); bay.classList.remove('over'); const file = e.dataTransfer.files[0]; if (file) open(() => file.arrayBuffer()); });

$('csv').onclick = () => {
  const columns = Object.keys(flights[0]);
  const csv = [columns, ...flights.map((f) => columns.map((c) => f[c]))].map((r) => r.join(',')).join('\r\n');
  const link = Object.assign(document.createElement('a'), { href: URL.createObjectURL(new Blob([csv], { type: 'text/csv' })), download: 'flights.csv' });
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
};
$('json').onclick = async () => {
  try { await navigator.clipboard.writeText(JSON.stringify(flights, null, 2)); status.textContent = `Copied ${flights.length} flights.`; } catch { status.textContent = 'Your browser blocked copying. Download the CSV instead.'; }
};
