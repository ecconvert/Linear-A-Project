import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { auditCoverage, screen } from "./section-screen.mjs";
if (!process.argv[2]) {
  console.error("Usage: node research/check-section-screen.mjs <pinned-corpus.json>");
  process.exit(2);
}
const corpus = JSON.parse(readFileSync(process.argv[2], "utf8"));
const a = auditCoverage(corpus);
assert.deepEqual(
  [a.unicodeRows, a.markerRows, a.markerOccurrences, a.strictRows, a.strictParentKeys],
  [1709, 35, 39, 9, 8]
);
assert.deepEqual(a.strictSites, ["Haghia Triada"]);
assert.deepEqual(a.distinguishing, ["HT 88"]);
for (const [id, target] of [["HT 94b", 5], ["HT 117a", 10]]) {
  const row = a.diagnostics.find(x => x.id === id);
  assert.deepEqual([row.immediate, row.allPreceding, row.section], [target, target, target]);
  assert.ok(row.followingRuns > 1);
  assert.ok(!screen({[id]: corpus[id]}).length);
}
const ch = String.fromCodePoint;
const boundary = ch(0x10638, 0x10601, 0x10101);
const swapped = ch(0x10604, 0x10601, 0x10101);
const total = ch(0x10642, 0x10601);
for (const marker of [boundary, swapped]) {
  for (const layout of ["\n", "\n\n"]) {
    const value = ch(0x1010c) + layout + marker + ch(0x10108) + " " + ch(0x10109) + total + ch(0x1010b);
    const row = screen({synthetic: {unicode_text: value}})[0];
    assert.deepEqual([row.wholeSum, row.written, row.local], [11, 5, marker === boundary ? 5 : null]);
  }
}
console.log("Coverage, immediate-field binding, and synthetic marker controls passed.");
