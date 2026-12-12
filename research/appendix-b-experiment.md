# Appendix B experiment: infer what a sign does before guessing how it sounds

Method source: Alpöge and Furman, [arXiv:2608.13637v2, Appendix B](https://arxiv.org/html/2608.13637v2#A2), and [Anthropic's account and annotated transcripts](https://www.anthropic.com/research/riemann-zeta). The paper improves a lower bound about zeta zeros; it does not prove the Riemann hypothesis. The transferable method is to try distinct lines of attack, run controls designed to make weak claims fail, identify the first unsupported inference, assign distinct reviewers their own failure modes, and rebuild the key result independently before making a claim.

## Copyable investigator prompt (same for both engines)

> Take a serious run at extracting one testable fact about Linear A from the supplied packet. Start from the sign IDs, line breaks, numeral shapes and damage markers, not proposed translations. Pick one claim with an outcome that would show it is wrong. On a development packet, compare at least two distinct explanations and run a negative control that preserves the most obvious superficial clue. Then freeze one executable rule that predicts the masked fields, or abstains. Report the exact steps, the first step the evidence does not justify, and where the claim should fail. On a scored packet, return a prediction or abstention for every packet ID; do not alter your rule. Do not browse, infer the original catalogue IDs, reconstruct missing signs to make an answer fit, or inspect any other investigator's work. Report null results; do not call a functional prediction a translation.

### Distinct development lines

- **Arithmetic/structure:** Given line order and numeral groups, infer which entries an unknown marker governs. Compare section sum, whole-face sum, and fixed-position baselines. Include a two-section control and a wrong-marker control.
- **Distribution/layout:** With numeric values masked, predict whether a candidate sequence closes a section, starts one, or labels an entry. Compare against position alone and type/site-matched shuffled markers. Do not label a sound or language from this alone.

### Separate reviewer prompts after predictions lock

1. **Corpus reviewer:** Find the strongest leak via shared faces, joins, alternative readings, scribes, site or recognizable public sequences. Do not see other reviews before submitting.
2. **Evidence reviewer:** Try to invalidate the earliest uncertain reading, numeral value, segmentation, or scope claim. Give the exact line and at least one alternate reading or a reason none is available.
3. **Statistics reviewer:** Look for overly generous scoring, favorable exclusions, sampling by outcome or a baseline that already explains the result. Require denominator, abstentions and grouped comparison.
4. **Fresh replicator:** Using only the frozen rule description and independently prepared evidence, rebuild the key prediction without the original implementation. If uncertainty is editorial rather than computational, hand the exact locus to an epigrapher instead of repeating model reviews.

Freeze the split IDs and answer key privately before either engine receives an independently masked scored packet. Fix baselines and scoring before revealing results. If only one site qualifies, call it a within-site result. No private answer key, packet, or other contributor output belongs in this public repository.

## First exploratory pass (already run; not the blind test)

Tested the hypothesis that the conventional KU-RO sequence (AB81–AB02) sums all visible preceding whole-number groups, against a rival that can use a locally bounded section. The screen takes rows in the pinned mirror with exactly one adjacent KU-RO marker in the Unicode field, at least three preceding whole-number runs, and one following run. It ignores fractions and uses the mirror's presentation; it does not resolve restoration, token boundaries, or different units. No result is assumed for unscreened rows.

On the full pinned 1,884-row mirror, nine rows met those narrow filters. The whole-face rule matched the written whole part on four. A development-only variant that sums after a unique delimiter-ended KI-RO marker when present matched five, changing only HT 88. These are exploratory checks, not accuracy estimates or evidence of a new decipherment. HT 13 matches numerically in whole parts but contains fractions. HT 119 still differs (158 versus 160 in this mirror), so the local rule is not a universal repair.

**Control that broke the first rule:** On HT 88, all preceding runs sum to 39, but the block after KI-RO has six ones and KU-RO is followed by 6. This scoped reading was already documented (see [SigLA HT 88](https://sigla.phis.me/document/HT%2088/) and Salgarella & Petrakis, eds., *The Wor(l)ds of Linear A*, fig. 4.14). Replacing the earlier marker with a noncandidate sequence while preserving all numbers blocked the local prediction; the whole-face sum stayed 39. That synthetic test verifies the gate, not the ancient meaning. First unsupported step: treating a printed marker and editorial delimiter as a consistent boundary across objects. Do not transfer that rule without a prespecified, source-reviewed test on other whole-object groups.

Run: `node research/section-screen.mjs <pinned-corpus.json>` (see [README](README.md) for pin). The core and synthetic control were executed in JavaScript; no second-engine run or blind score is claimed.

### Coverage and parser diagnostics

Run `node research/section-screen.mjs --audit <pinned-corpus.json>` for the separate coverage funnel and `node research/check-section-screen.mjs <pinned-corpus.json>` to replay the regression checks. Of 1,709 Unicode-bearing rows, 35 contain the exact adjacent string (39 occurrences, including possible matches inside larger sign sequences). Thirty-three are at Hagia Triada, one at Phaistos and one at Zakros. All nine strict-screen rows are at Hagia Triada and HT 9a/b are one object. HT 88, used to develop the delimiter rule, is the only case in the audit where that rule and the whole-prefix sum differ. There is no unseen or cross-site confirmation.

[HT 94b](https://lineara.eu/documents/HT-94b/) and [HT 117a](https://lineara.eu/documents/HT-117a/) are public parser regressions, excluded from the strict screen because other numerals follow the first target. The immediate targets are 5 and 10. Both rules predict both, since no earlier numeric runs precede their delimiter. The extra diagnostic verifies immediate-field binding without expanding the screen's denominator. [HT 102](https://lineara.eu/documents/HT-102/) has damage and a fraction in one structured witness layer; missing fraction glyphs in the normalized Unicode field do not establish that it was fraction-free.

I also rehearsed a synthetic pair with and without an earlier marker and with and without a blank line. With all values fixed (whole prefix 11; local block and target 5), only the right marker triggered the local rule, regardless of spacing. This tests the implementation, not the historical reading. Before a scored run, freeze a broader, source-reviewed set with cases where the two rules actually disagree; if that set is too small, report the limitation rather than using agreement as support.

A different failure mode is covered by the [HT 118 public control](ht118-control.md): interleaved categories, not a single section boundary. It remains outside blind scoring and does not change the strict screen.
