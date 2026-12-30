import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { hours, minutes, parseLines, rows } from '../demo/roster.js';

const cases = JSON.parse(readFileSync(new URL('./cases.json', import.meta.url)));
for (const { name, lines, flights } of cases) test(name, () => assert.deepEqual(parseLines(lines), flights));

test('words at slightly different heights stay on one line', () => {
  const word = (text, x0, top) => ({ text, x0, top });
  assert.deepEqual(rows([word('DEL', 90, 100.9), word('ZZ612', 10, 101.1), word('06:15', 50, 99), word('next', 10, 114)]), ['ZZ612 06:15 DEL', 'next']);
});

test('times add up', () => assert.equal(hours(minutes('01:45') + minutes('02:20')), '04:05'));
