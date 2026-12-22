import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const { zakros: z, phaistos: p, exposedControlIds } = JSON.parse(readFileSync(new URL("./cross-site-controls.json", import.meta.url)));
const sum = xs => xs.reduce((a, b) => a + b, 0);
const scoped = (entries, [start, end]) => sum(entries.slice(start, end).map(([, amount]) => amount));
const singleTarget = ({topBroken, targets, damagedTarget}) =>
  !topBroken && targets.length === 1 && !damagedTarget ? targets[0][1] : null;

assert.equal(z.unitDenominator, 2);
const prefix = sum(z.entries.filter(([line]) => line.startsWith("b.")).map(([, amount]) => amount));
const wholeObject = scoped(z.entries, [0,z.entries.length]);
const local = scoped(z.entries, z.ranges.marked);
const other = scoped(z.entries, z.ranges.other);
assert.deepEqual([prefix, wholeObject, local, other], [6,191,157,34]);
assert.equal(z.written.marked.amount, 156);
assert.equal(z.written.other.amount, 34);
assert.equal(z.written.other.sign, null);
assert.notEqual(local, z.written.marked.amount);

// Negative control: throwing away the half falsely changes a miss to a hit.
const truncated = z.entries.map(([line, amount]) => [line, amount - amount % 2]);
assert.equal(scoped(truncated, z.ranges.marked), z.written.marked.amount);

assert.equal(sum(p.prefixScalars), 5);
assert.equal(singleTarget(p), null);
// Synthetic checks isolate each abstention gate, including an otherwise clean example.
const clean = {topBroken:false, targets:[["A513",1]], damagedTarget:null};
assert.equal(singleTarget(clean), 1);
assert.equal(singleTarget({...clean, topBroken:true}), null);
assert.equal(singleTarget({...clean, targets:p.targets}), null);
assert.equal(singleTarget({...clean, damagedTarget:"A513"}), null);

const policy = JSON.parse(readFileSync(new URL("./split-policy.json", import.meta.url)));
const protectedFamilies = policy.groupTogether.filter(f =>
  ["published-parallel-list-split-family", "parallel-edition-sigla-for-one-tablet"].includes(f.relation));
assert.deepEqual(protectedFamilies.flatMap(f => f.ids), exposedControlIds);

console.log(JSON.stringify({
  ZA15:{denominator:2, reverseOnly:prefix, wholeObjectBeforeMarker:wholeObject,
    editorialScope:local, written:z.written.marked.amount, exact:false,
    truncatedFalseHit:scoped(truncated,z.ranges.marked), unmarkedSummary:other},
  PH31:{flatPrefix:sum(p.prefixScalars), singleTarget:singleTarget(p), siteCertain:p.siteCertain},
  publicControls:2, scoredPredictions:0
}, null, 2));
