import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const tablet = JSON.parse(readFileSync(new URL("./ht118-calibration.json", import.meta.url), "utf8"));
const sums = { main: 0, AB67: 0 };
let flat = 0;
for (const row of tablet.amounts) {
  assert.ok(Object.hasOwn(sums, row.series));
  assert.ok(Number.isSafeInteger(row.quantity) && row.quantity > 0);
  sums[row.series] += row.quantity;
  flat += row.quantity;
}
const written = tablet.written.map(({ series, visibleValue, breakAfterValue }) => ({
  series, visibleValue, breakAfterValue, residual: visibleValue - sums[series]
}));
assert.deepEqual(sums, { main: 35, AB67: 15 });
assert.equal(flat, 50);
assert.deepEqual(written, [
  {series:"main", visibleValue:30, breakAfterValue:false, residual:-5},
  {series:"AB67", visibleValue:15, breakAfterValue:true, residual:0}
]);
console.log(JSON.stringify({ id: tablet.id, flat, sums, written }, null, 2));
