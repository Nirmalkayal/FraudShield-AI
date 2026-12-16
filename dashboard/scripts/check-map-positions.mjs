import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';

const source = await readFile(new URL('../src/components/india-map.js', import.meta.url), 'utf8');
const stateBlock = source.match(/const states = \[([\s\S]*?)\n  \];/)?.[1];
assert.ok(stateBlock, 'Could not find the India map state list');

const positions = [...stateBlock.matchAll(/name: "([^"]+)", short: "[^"]+", row: (\d+), col: (\d+)/g)]
  .map(([, name, row, col]) => ({ name, row: Number(row), col: Number(col) }));

assert.equal(positions.length, 30, 'Expected exactly 30 states');
assert.ok(source.includes('grid-template-columns: repeat(7, 1fr)'));
assert.ok(source.includes('grid-template-rows: repeat(8, 1fr)'));

const seen = new Set();
for (const { name, row, col } of positions) {
  assert.ok(Number.isInteger(row) && row >= 0 && row < 8, `${name} has an invalid row: ${row}`);
  assert.ok(Number.isInteger(col) && col >= 0 && col < 7, `${name} has an invalid column: ${col}`);
  const position = `${row},${col}`;
  assert.ok(!seen.has(position), `${name} overlaps another state at row ${row}, col ${col}`);
  seen.add(position);
}

console.log(`Map positions valid: ${positions.length} unique state cells in a 7x8 grid.`);
