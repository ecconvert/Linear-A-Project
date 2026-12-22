import {readFileSync} from "node:fs";
import assert from "node:assert/strict";
const obs = JSON.parse(readFileSync(new URL("./ht117-observations.json", import.meta.url), "utf8"));
const sectionSizes = obs.lists.map(row => row.entries * row.quantityPerEntry);
const sum = rows => rows.reduce((a,b) => a + b, 0);
const printed = obs.lists[0].closing.number;
const hypotheses = {
  firstList: sectionSizes[0],
  entireSameFace: sum(sectionSizes.slice(0,2)),
  bothFaces: sum(sectionSizes)
};
assert.deepEqual(hypotheses, {firstList:10, entireSameFace:15, bothFaces:17});
assert.deepEqual(Object.keys(hypotheses).filter(k => hypotheses[k] === printed), ["firstList"]);
assert.ok(obs.lists.slice(1).every(r => r.closing === null));
console.log(JSON.stringify({written:printed, hypotheses},null,2));
