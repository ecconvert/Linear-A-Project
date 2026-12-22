import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const fixture = JSON.parse(readFileSync(new URL("./fraction-controls.json", import.meta.url), "utf8"));
const { models, cases, quarterUnitsPerWhole: scale } = fixture;
assert.equal(scale, 4);
assert.equal(fixture.split, "public-development-only");
assert.equal(models.additive.J + models.additive.E, models.additive.JE);
assert.notEqual(models.compound.J + models.compound.E, models.compound.JE);

function amount([whole, fraction], model) {
  assert.ok(Number.isSafeInteger(whole) && whole >= 0);
  if (fraction !== undefined) {
    assert.ok(Object.hasOwn(model, fraction), `Unrecognized fraction: ${fraction}`);
    assert.ok(Number.isInteger(model[fraction]) && model[fraction] > 0 && model[fraction] < scale);
  }
  return scale * whole + (fraction === undefined ? 0 : model[fraction]);
}

assert.throws(() => amount([5, "unreadable"], models.additive), /Unrecognized fraction/);
assert.deepEqual([...new Set(cases.map(c => c.object))].sort(), [...fixture.excludedObjects].sort());
const casesById = Object.fromEntries(cases.map(c => [c.id, c]));
assert.ok(casesById["HT 104"].condition);
assert.equal(casesById["HT 9a"].object, casesById["HT 9b"].object);
for (const c of cases) {
  for (const [name, model] of Object.entries(models)) {
    const total = c.entries.reduce((sum, entry) => sum + amount(entry, model), 0);
    const result = [total, amount(c.written, model), c.earlierWritten ? amount(c.earlierWritten, model) : null];
    assert.deepEqual(result, c.expected[name], `${c.id} ${name}`);
    console.log(JSON.stringify({ id: c.id, model: name, computedQuarters: total,
      writtenQuarters: result[1], earlierWrittenQuarters: result[2], condition: c.condition ?? null }));
  }
}
