# Preregister a masked independent prediction test

This protocol is for later execution. No blinded evaluation has run.

1. Pick legible accounting inscriptions with a source-locatable field that can be masked and scored. An adjudicator freezes eligible records, exclusions, variants and accepted values before model runs. Keep opposing faces, join members and near duplicates together. Apply the [split policy](split-policy.json) before making assignments. Keep all listed pending-review families and any records connected to them out of both development and the scored holdout. Audit additional candidate-specific overlaps before freezing the split; use a site holdout only where enough independent objects remain.
2. Give both contributors identical inputs: neutral sign IDs, allowed context, ordered lines and damage markers. Remove corpus IDs, glosses, answers and revealing filenames. Do not let contributors inspect the key, browse the corpus, or see each other's predictions. Keep the key and unreleased packets out of this public repository.
3. First task: predict a masked numerical total or abstain. Compare exact whole-number accuracy and coverage against sum-of-lines and position baselines; also report results with within-site/type shuffling. Score fractional or editorially ambiguous targets separately under prespecified accepted ranges. A functional sign classification can be a follow-up, not a translation claim.
4. Freeze each contributor's rule and predictions before revealing the answers. Score with masked contributor labels. Publish failures, abstentions and denominators as well as successes. Compare improvements on held-out objects, not on the controls used to tune the method.

Use HT 9 and HT 104 for [fraction regression](fraction-controls.md) only. Exclude both objects, all faces and alternate witnesses, from scored predictions. Public-corpus material may have appeared in model training, so masking reduces leakage but does not guarantee literal double blinding. Agreement is not independent evidence that a proposed meaning is correct.

SY Za 2 and its alternate witnesses are public development data: exclude them from scored packets (see [offering-vessel control](sy-za-2-control.md)).

PK Za 8 and PK Za 27, including all faces and alternate witnesses, are exposed public development material for the [restoration control](pk-za-8-restoration.md). Exclude them from scored packets. Never create adjacent pairs by dropping intervening damaged or restored slots.

IO Za 2 and IO Za 6, all faces and alternative witnesses, are exposed public development controls. Exclude both from scored packets. TL Za 1, PK Za 15, AP Za 2 and PS Za 2 are named in the public [formula audit](io-za-2-restoration.md); exclude those known examples from any scored test of this formula too.

ZA 4, ZA 15 and PH (?) 31 are exposed [cross-site controls](cross-site-controls.md). Exclude both faces, alternative witnesses and all listed alias records in the control fixture from scored packets. The Zakros pair belongs to one split family, not one artifact.
