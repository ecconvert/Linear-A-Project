# Fraction controls: HT 9 and HT 104

Two publicly exposed objects, three tested faces, no scored predictions. This extends the [integer-only HT 9 check](ht9-control.md). It compares two published fraction hypotheses, not vessel capacities, pronunciation, or translation.

Source signs and quantities are kept distinct from model values in [the fixture](fraction-controls.json). For HT 9a, [Schrijver §2.2.3](https://doi.org/10.1515/kadmos-2014-0001) transcribes the entries as 5+JE, 10, 4, 2, 2+J, 2+J, 4+E, the final written total as 31+JE, and an earlier state as 30+JE. This is a published reading, not an independent collation. The mirror's derived label A732 is not another witness.

| Face | Additive J = ½, E = ¼, JE = ¾ | Compound J = ¾, E = ½, JE = ¼ |
| --- | --- | --- |
| HT 9a | entries 31; written 31¾ | entries 31¼; written 31¼ |
| HT 9b | 24 vs 24 | 24 vs 24 |
| HT 104 | 95 vs 95, conditional | 95½ vs 95, conditional |

The additive example uses [Corazza et al., §2 and Tables 8–9](https://cris.unibo.it/handle/11585/789546.3); the rival is Billigmeier's treatment as discussed by Schrijver. The original additive disagreement is not fixed by tuning proper fractions: cancel the same JE on both sides of the final equation to get 2J + E = 2. In an additive model this is J + JE = 2, impossible with J and JE each strictly less than 1. This excludes exact additive balance only for the transcribed entries, common units and fixed scope. It does not explain the discrepancy or prove a scribal error. The alternative fit on HT 9a is not independent evidence because that object informed the model.

HT 104 checks transfer in the opposite direction, but only if the damaged second J stands alone after 20. [Facchetti](https://doi.org/10.1515/kadmos-2012-0002) discusses alternative readings, including an additional sign. Do not promote that damaged locus to a clean test or average it with HT 9b as if it were a blind win.

Run `node research/check-fraction-controls.mjs` from the repository root. The checks preserve the earlier HT 9a total, flag the conditional HT 104 reading and reject unknown signs rather than treating them as zero. The fixture is for development only; all faces and alternate witnesses of HT 9 and HT 104 stay out of scored packets. These tests do not alter the strict whole-number screening denominator.
