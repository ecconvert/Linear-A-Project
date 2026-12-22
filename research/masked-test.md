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

TEL Zb 1 is a public [disputed-script normalization case](tel-zb-1-crosswalk.md), not an eligible word or total. Do not score this object or any alternate witness in a holdout.

### ZA 11: reject the proposed numerical parallel to ZA 15

ZA 11 (HM 1623, GORILA III pp. 172–175) is one damaged page tablet with two inscribed faces. It is now an exposed screening example: exclude ZA 11, ZA 11a, ZA 11b and any alternate witnesses from scored packets. ZA 15 remains separately excluded. This is not a join or an additional parallel-list split relation.

- **Observed target check.** An online comparison proposes a shared amount of 3 and shared total of 78 with ZA 15. In Younger's edition-linked transcription of ZA 11, reverse b.3 has a 3 associated with GRA+PA (A574) in the KU-PA entry; ZA 15 b.1 has 3 beside VINa, and b.2 has the written 78 with KU-RO and VINa. The readings do not identify the two amounts as the same commodity; neither face of ZA 11 has an observed KU-RO 78 in that transcription. The damaged bottom also prevents a claim that nothing else was ever written there.
- **Marker and damage check.** ZA 11a has the damaged group reported as ]E-KU-RU near a.3–4, not the adjacent sign sequence KU-RO. Line breaks and E also differ between the raw digital rendering, its derived layers and Younger's segmentation. Preserve the variants without resolving them by how well a sum fits. The tablet mixes commodity-sign types and includes fractional and damaged amounts.
- **Decision.** Abstain from an arithmetic total test on ZA 11. The first unsupported inference is promoting a repeated bare number, or a subtotal reconstructed from mixed and damaged lines, into a common written target. There is no English reading, no new tally, and no scored prediction. For a future cross-site test, require a visible marker and amount, a source-locatable same-kind scope identifiable with that amount hidden, and an alternative scope that predicts a different value. Select on those features, not on agreement with the written amount.

Sources: [GORILA III catalogue](https://editions.efa.gr/?id=219&r=publication); [Younger's edition-linked ZA 11 and ZA 15 transcriptions](https://www.academia.edu/120182370/Linear_A_Texts_in_phonetic_transcription_Other_Texts_not_Haghia_Triada); [ZA 11a with the published edition cross-check](https://lineara.eu/documents/ZA-11a/), [ZA 11b](https://lineara.eu/documents/ZA-11b/); [online claim under test](https://linearalinearblinearc.ca/2016/08/06/linear-a-tablets-zakros-za-11-za-15-with-2-apparently-different-types-of-wine-adding-up-to-the-exact-same-amounts-twice-on-both-tablets/). The catalogue locates the edition; this pass used Younger's transcription and the digital page's reported GORILA collation, not a fresh inspection of the tablet or plates.

Exclude HT Zd 155, HT Zd 156, HT Zd 157, HT Zd 157+156 and alternate witnesses from scored packets. The [plaster fraction control](ht-zd-156-fraction-control.md) does not adjudicate their physical/textual grouping; the continued reading is not an independent attestation, and the damaged tail is not a target.
