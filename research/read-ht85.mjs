import { readFileSync } from "node:fs";
import assert from "node:assert/strict";

const t = JSON.parse(readFileSync(new URL("./ht85-observations.json", import.meta.url), "utf8"));
const quantities = t.a.quantities;
const sum = quantities.reduce((a, b) => a + b, 0);
assert.equal(sum, t.a.closing.value);
assert.equal(t.b.quantityPerMark, 1);
const ratio = sum / (t.b.markedUnits * t.b.quantityPerMark);
assert.equal(ratio, 6);
const residuals = quantities.filter(x => x % ratio !== 0);
assert.deepEqual(residuals, [5, 3, 4]);
const subsetSums = residuals.reduce((sums, n) => [...sums, ...sums.map(x => x + n)], [0]);
assert.equal(subsetSums.includes(6), false);

console.log(`${t.object} — evidence-labeled English reading`);
console.log(`Side A [likely ${t.a.category.gloss}; heading and labels unread]: ${quantities.join(", ")}. `);
console.log(`${t.a.closing.gloss}: ${t.a.closing.value} [edition reading; damage at closing entry; entries sum to ${sum}].`);
console.log(`Side B [heading and designations unresolved]: ${t.b.markedUnits} one-unit entries; some signs damaged.`);
console.log(`Hypothesis only: ratio ${ratio} to 1 across the faces; no link between individual entries established.`);
console.log(`Constraint: the remaining ${residuals.join(", ")} cannot be assembled into two sixes without splitting an entry.`);
