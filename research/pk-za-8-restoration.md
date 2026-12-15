# Public control: completion is not observation

**PK Za 8, HM 618 (side b).** At [this pinned main snapshot](https://github.com/ecconvert/Linear-A-Project/blob/c5a1c7e563b0a2c8f7ee03952683186560dd2bd2/data/linear_a_corpus.json), the 53-inscription starter corpus presents `JA-SA-SA-RA-ME` as a complete token in both `raw_text` and structured signs. [Knappett, Del Freo & Zurbach, 2017, pp. 78–79](https://davidtsiokos.com/wp-content/uploads/2023/05/A-Fragmentary-Libation-Table-in-Linear-A-rom-Petsophas.pdf#page=6) report AB57–AB31 before a break. They propose the next AB31–AB60 by comparison, without bounding the full missing tail. This does not attest final AB13. The [edition crosswalk](https://lineara.eu/documents/PK-Za-8/) locates the relevant transcription at [GORILA IV p. 26](https://cefael.efa.gr/index.php?issue_number=4&r=show_volume&serie_id=EtCret&sp=68&volume_number=21), rather than just the entry's opening pages, and records a later reading that allows a third sign. Keep that as an alternate witness rather than silently merging it. The GORILA scan is linked but was not independently collated for this control.

| Comparison | Outcome at this locus |
| --- | --- |
| Trust the normalized five-sign token | Four within-token transitions, one exact match of the complete formula |
| Require both sign identities to be attested and adjacent in the chosen reading | One eligible transition (AB57→AB31), no exact match |

The 53-row input has seven exact candidate tokens. This check removes one candidate from exact observation, leaving six **unreviewed here**, not six confirmed readings. The test is for this token only; it does not validate the other lines of PK Za 8 or change the corpus. Do not collapse a damaged slot and join its neighbors.

**Contrast: PK Za 27.** The [first edition, pp. 74–78](https://davidtsiokos.com/wp-content/uploads/2023/05/A-Fragmentary-Libation-Table-in-Linear-A-rom-Petsophas.pdf#page=3) notes that two acute-angle traces fit several signs. Reading both as AB31 relies partly on the expected formula; retaining that reading is reasonable, but using either uncertain sign as independent support for the same formula would be circular. AB60 and a variant of AB13 receive separate shape arguments. The word wraps around a corner of one carrier; its sides are not separate evaluation units.

**What is justified in English:** “The sign group starts JA-SA…; the rest is broken or disputed.” The syllables are conventional sign labels, not established Minoan pronunciation or meaning. Nothing here identifies a deity, an offering, or a translation.

Use the [machine-readable control](pk-za-8-restoration.json) only for public regression. All faces and witnesses of PK Za 8 and PK Za 27 are exposed for this experiment; neither object belongs in a scored holdout. A future ending prediction needs a different, previously unexposed object whose ending can be established without looking at the prediction.

## Reproduce

From the repository root on this draft branch, with Node.js 18+ and curl:

```sh
tmp=$(mktemp)
curl -fsSL 'https://raw.githubusercontent.com/ecconvert/Linear-A-Project/c5a1c7e563b0a2c8f7ee03952683186560dd2bd2/data/linear_a_corpus.json' -o "$tmp"
node research/check-pk-za-8.mjs "$tmp"
rm -- "$tmp"
```

The control compares the actual pinned 53-row JSON to the published local reading. The synthetic cases test a no-gap positive control, skip-a-gap rejection, and rejection of a changed input token; they provide no extra historical evidence. This is not a scored prediction or an assessment of any existing project-wide model.
