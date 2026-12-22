# Does the 19-label order require a loop?

**Public calibration only.** Davis and Valério ([2020, Tables 6 and 8, note 18](https://www.academia.edu/44643375/2020_Names_and_designations_of_people_in_Linear_A_A_contextual_study_of_tablets_HT_85_and_117)) propose an ordering of 19 recurring labels. A cycle can explain a sequence that passes from label 19 to label 1, but so can a linear list whose fixed start falls elsewhere. We compared the proposals without assigning translations.

We selected all seven Table 8 faces with at least four distinct labels, representing five physical tablets. The numbered labels and their order come from the paper; HT 10a and HT 13 are in physical direction here rather than the paper's reversed presentation. Both models allow either direction and allow omitted labels. The strict loop allows one pass without repeated labels; the fixed-list model uses one shared cut (chosen from all 19 cuts on these data). It cannot choose a new cut for each face.

| Treatment of the three documented occurrences outside Table 8 order | Strict loop, faces | Best fixed list, faces | Strict loop, objects | Best fixed list, objects |
| --- | ---: | ---: | ---: | ---: |
| Table 8 edited order | 7/7 | 5/7 | 5/5 | 3/5 |
| Restore all; HT 10a insertion registered in physical-line order | 5/7 | 5/7 | 3/5 | 3/5 |
| Restore all; HT 10a insertion registered beside its main entry | 5/7 | 5/7 | 3/5 | 3/5 |

An object passes only when all of its selected faces pass. This is a descriptive sensitivity check, not statistical significance or unseen prediction. The order was derived partly from these tablets.

- [HT 122a](https://lineara.eu/documents/HT-122a/), especially physical lines 5–7: the extra #19 and the out-of-order #16 are separate constraints. Restoring either one alone defeats the strict loop on this face. The repeated #19 is not a second face.
- [HT 10a](https://lineara.eu/documents/HT-10a/): note 18 documents a smaller inserted #3 as well as the main #3. The two full arrangements tested here are sensitivity scenarios, not a fresh collation. Excluding the insertion may be justified as a scribal correction; failing when it is restored does not refute a correction-aware model.
- [HT 13](https://lineara.eu/documents/HT-13/): the label crosswalk here follows Table 6; the digital AB79 spelling does not independently establish the paper's phonetic reading. Removing HT 13 from the denominator would not recover an advantage under the full-occurrence treatment.

The first unsupported step would be treating a fitted label order as independent evidence for a historical itinerary, a lexical meaning, or a securely generalizable loop. The conservative English reading remains: **some labels recur in a recognizable order; their referents are unresolved.**

A later masked experiment can test **order**, not semantic guesses: freeze sign crosswalks, the insertion rule, direction conventions, baselines and abstention criteria before scoring on a different physical object. Exclude all faces, joins, near duplicates and already exposed objects. Prefer distinct scribal hands or report a within-hand comparison. If no genuinely contrasting candidates survive, report that rather than reusing these controls.

## Replay

Paste this block into a JavaScript runtime. This checker uses only published label numbers and the three source-noted exceptions, not copied plates or any masked material.

```js
const rows = [
  ["HT85", "a", [1,2,3,4,5,6,7]],
  ["HT85", "b", [8,9,10,11,12,13]],
  ["HT122", "a", [3,4,6,13,14,15,19,1], [3,4,6,13,16,14,19,15,19,1]],
  ["HT9", "a", [14,15,16,17,18]],
  ["HT13", "", [8,6,5,4]],
  ["HT10", "a", [7,3,1,9], [3,7,3,1,9], [7,3,3,1,9]],
  ["HT9", "b", [14,15,16,17]],
];
const mod = n => ((n % 19) + 19) % 19;
const dirs = [1,-1];
const cuts = Array.from({length:19}, (_,i) => i+1);
const fixed = (xs,cut) => dirs.some(d =>
  xs.slice(1).every((x,i) => d*(mod(x-cut)-mod(xs[i]-cut))>0));
const cycle = xs => dirs.some(d =>
  xs.slice(1).reduce((sum,x,i) => sum+(mod(d*(x-xs[i]))||19),0)<19);
const count = (records,passes) => {
  const objects = [...new Set(records.map(([obj])=>obj))];
  return [
    records.filter(([, , xs])=>passes(xs)).length,
    objects.filter(obj=>records.filter(([o])=>o===obj).every(([, , xs])=>passes(xs))).length,
  ];
};
function score(index) {
  const records = rows.map(r=>[r[0],r[1],r[index]??r[3]??r[2]]);
  for(const [,,xs] of records) {
    if(cycle(xs)!==cuts.some(c=>fixed(xs,c))) throw Error("Independent loop checks disagree");
  }
  const [loopFaces,loopObjects]=count(records,cycle);
  const fits=cuts.map(c=>count(records,xs=>fixed(xs,c)));
  return [loopFaces,Math.max(...fits.map(x=>x[0])),loopObjects,Math.max(...fits.map(x=>x[1]))];
}
const result=[2,3,4].map(score);
const assert=(ok,msg)=>{if(!ok)throw Error(msg);};
assert(JSON.stringify(result)==="[[7,5,5,3],[5,5,3,3],[5,5,3,3]]","Unexpected score");
assert(!cycle([3,4,6,13,16,14,15,19,1]),"HT 122a extra #16 was lost");
assert(!cycle([3,4,6,13,14,19,15,19,1]),"HT 122a extra #19 was lost");
console.log(result);
```
