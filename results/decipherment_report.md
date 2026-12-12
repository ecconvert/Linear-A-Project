# Linear A Computational Decipherment & Hypothesis-Testing Report

> **Epistemic Guardrail:** Linear A remains an **undeciphered script**. This report separates **internally verifiable structural facts** (minimal pairs, syntactic slots, arithmetic anchors, cross-validated restoration) from **falsifiable hypotheses** (undeciphered sign values, grammatical glosses, and language-family affinity tests calibrated against permutation nulls).

## 1. Decoding Undeciphered Linear A Signs (`*301`, `*314`, `*118`)

Analyzed **3** undeciphered syllabograms attested in the corpus using (a) direct minimal-pair / frame substitution, (b) PPMI distributional neighbor matching, and (c) Bayesian vowel-transition likelihoods.

### `*118` (`AB118`) — 1 occurrence(s)
- **Attested words:** `DA-SI-*118`
- **Top Distributional Neighbors (PPMI):** `RU` (cos=0.482, CV=ru), `DI` (cos=0.192, CV=di), `RO` (cos=0.142, CV=ro), `ME` (cos=0.130, CV=me)
- **Bayesian Vowel-Transition Posterior:** predicted **`-a`** (`-a`: 59.0%, `-u`: 17.6%, `-i`: 15.6%, `-e`: 6.6%, `-o`: 1.3%)

### `*301` (`A301`) — 13 occurrence(s)
- **Attested words:** `A-RE-NE-SI-DI-*301-PI-KE-PA-JA-TA-RI-SE-TE-RI-MU-A-JA-KU`, `A-TA-I-*301-DE-KA`, `A-TA-I-*301-WA-E`, `A-TA-I-*301-WA-JA`, `TA-NA-I-*301-U-TI-NU`
- **Direct Minimal-Pair / Frame Substitutions:**
  - Shared frame (`TA-NA- ... -U-TI-NU`): `TA-NA-I-*301-U-TI-NU` ↔ `TA-NA-RA-TE-U-TI-NU` ⇒ `I-*301` corresponds to `RA-TE`
- **Top Distributional Neighbors (PPMI):** `RA2` (cos=0.419, CV=ra), `PI` (cos=0.219, CV=pi), `KI` (cos=0.203, CV=ki), `DI` (cos=0.191, CV=di)
- **Bayesian Vowel-Transition Posterior:** predicted **`-a`** (`-a`: 99.9%, `-i`: 0.0%, `-u`: 0.0%, `-e`: 0.0%, `-o`: 0.0%)

### `*314` (`A314`) — 1 occurrence(s)
- **Attested words:** `DU-*314-RE`
- **Direct Minimal-Pair / Frame Substitutions:**
  - Exact 1-to-1 substitution: `DU-*314-RE` ↔ `DU-PU2-RE` ⇒ **`*314` aligns directly with `PU2`**
- **Top Distributional Neighbors (PPMI):** `PU2` (cos=1.000, CV=pu), `WI` (cos=0.535, CV=wi), `JA` (cos=0.325, CV=ja), `NE` (cos=0.300, CV=ne)
- **Bayesian Vowel-Transition Posterior:** predicted **`-a`** (`-a`: 65.7%, `-e`: 11.7%, `-u`: 8.6%, `-i`: 7.7%, `-o`: 6.2%)

## 2. Anchor-Based Administrative Role Decoding

Profiled **30** recurring accounting words (frequency ≥ 2 across 33 tablets) by syntactic slot vectors anchored on `KU-RO` ('total'), `KI-RO` ('deficit'), and `PA-I-TO` (Phaistos).

| Word | Freq | Sites | Inferred Functional Role | Conf. | Sim(`KU-RO`) | Primary Evidence |
| --- | ---: | --- | --- | ---: | ---: | --- |
| `KU-RO` | 25 | ARKH, HT, KH, KN, PH, TY, ZA | TOTAL_KEYWORD (known: 'total') | 1.00 | 1.000 | Established epigraphic anchor in GORILA / Linear A scholarship |
| `A-DU` | 9 | HT, KN, PH, TY, ZA | TABLET_HEADER / TRANSACTION_OR_PLACE | 0.82 | 0.481 | Tablet-initial in 67% of occurrences (6/9); Directly precedes commodity logogram 78% of the time; Introduces following entry word 22% of the time |
| `KA-PA` | 8 | HT, KH, PH, ZA | TABLET_HEADER / TRANSACTION_OR_PLACE | 0.75 | 0.431 | Tablet-initial in 50% of occurrences (4/8); Directly precedes commodity logogram 100% of the time |
| `SA-RA2` | 7 | ARKH, HT, KH, ZA | COMMODITY_QUALIFIER_OR_HEADER | 0.80 | 0.673 | Immediately precedes a logogram in 86% of occurrences |
| `SA-RU` | 6 | HT, PH, TY | COMMODITY_QUALIFIER_OR_HEADER | 0.68 | 0.872 | Immediately precedes a logogram in 50% of occurrences |
| `TA-NA-TI` | 6 | HT, KH, ZA | ACCOUNT_ENTRY (PERSONAL_NAME / RECIPIENT / ITEM) | 0.73 | 0.765 | Immediately precedes numeral in 67% of occurrences; Attested across multiple sites: ['HT', 'KH', 'ZA'] |
| `DA-RE` | 5 | HT, PH | ACCOUNT_ENTRY (PERSONAL_NAME / RECIPIENT / ITEM) | 0.78 | 0.970 | Immediately precedes numeral in 80% of occurrences; Attested across multiple sites: ['HT', 'PH'] |
| `KA` | 5 | HT | ACCOUNT_ENTRY (PERSONAL_NAME / RECIPIENT / ITEM) | 0.85 | 0.889 | Immediately precedes numeral in 100% of occurrences |
| `KU-NI-SU` | 5 | HT, ZA | COMMODITY_QUALIFIER_OR_HEADER | 0.64 | 0.832 | Immediately precedes a logogram in 40% of occurrences |
| `PA-JA-RE` | 5 | HT, KH | ACCOUNT_ENTRY (PERSONAL_NAME / RECIPIENT / ITEM) | 0.78 | 0.936 | Immediately precedes numeral in 80% of occurrences; Attested across multiple sites: ['HT', 'KH'] |
| `DA-ME` | 4 | HT, PH | COMMODITY_QUALIFIER_OR_HEADER | 0.68 | 0.862 | Immediately precedes a logogram in 50% of occurrences |
| `KI-RO` | 4 | HT | DEFICIT_KEYWORD (known: 'deficit / owed') | 1.00 | 0.577 | Established epigraphic anchor in GORILA / Linear A scholarship |
| `KU-DA` | 4 | HT, KH | ACCOUNT_ENTRY (PERSONAL_NAME / RECIPIENT / ITEM) | 0.76 | 0.793 | Immediately precedes numeral in 75% of occurrences; Attested across multiple sites: ['HT', 'KH'] |
| `DA-KU-NA` | 3 | HT, KH, ZA | COMMODITY_QUALIFIER_OR_HEADER | 0.73 | 0.843 | Immediately precedes a logogram in 67% of occurrences |
| `DI-DE-RU` | 3 | HT | ACCOUNT_ENTRY (PERSONAL_NAME / RECIPIENT / ITEM) | 0.73 | 0.953 | Immediately precedes numeral in 67% of occurrences |
| `KU-PA3-NU` | 3 | HT, KH | ACCOUNT_ENTRY (PERSONAL_NAME / RECIPIENT / ITEM) | 0.73 | 0.696 | Immediately precedes numeral in 67% of occurrences; Attested across multiple sites: ['HT', 'KH'] |
| `MI-NU-TE` | 3 | HT | ACCOUNT_ENTRY (PERSONAL_NAME / RECIPIENT / ITEM) | 0.73 | 0.894 | Immediately precedes numeral in 67% of occurrences |
| `PA-I-TO` | 3 | KN, PH | TOPONYM (known: Phaistos) | 1.00 | 0.333 | Established epigraphic anchor in GORILA / Linear A scholarship |
| `RE-ZA` | 3 | HT | ACCOUNT_ENTRY (PERSONAL_NAME / RECIPIENT / ITEM) | 0.85 | 0.817 | Immediately precedes numeral in 100% of occurrences |
| `A-TA-NA-TE` | 2 | KH, ZA | TABLET_HEADER / TRANSACTION_OR_PLACE | 0.75 | 0.548 | Tablet-initial in 50% of occurrences (1/2); Directly precedes commodity logogram 100% of the time |

## 3. Structural & Paradigmatic Decoding of the Minoan Libation Formula

Aligned **12** libation inscriptions into 6 canonical syntactic slots:

| Slot | Occ. | Attested Variants | Internal Structural Evidence | Hypothetical Gloss |
| --- | ---: | --- | --- | --- |
| `SLOT_1_OPENING_DEDICATION` | 12 | `A-TA-I-*301-WA-JA` (7), `TA-NA-I-*301-U-TI-NU` (3), `TA-NA-RA-TE-U-TI-NU` (1), `A-TA-I-*301-WA-E` (1) | Clause-initial formulaic opener; alternates prefix A-/JA-/TA-NA- and ending -WA-JA / -WA-E / -DE-KA / -U-TI-NU | Dedicatory verb or offering phrase ('dedicated / offered [this] to...') [HYPOTHETICAL] |
| `SLOT_2_LOCATIVE_OR_EPITHET` | 11 | `JA-DI-KI-TE-TE` (2), `DU-PU2-RE` (2), `A-DI-KI-TE-TE` (2), `JA-DI-KI-TU` (1) | Follows Slot 1; contains Cretan mountain toponyms DI-KI-TE (Mt. Dikte) / I-DA (Mt. Ida) and title DU-PU2-RE | Sanctuary locative / divine epithet ('of/at Mt. Dikte, master/lord?') [PARTIALLY ANCHORED BY TOPONYMS] |
| `SLOT_3_THEONYM` | 10 | `JA-SA-SA-RA-ME` (7), `A-SA-SA-RA-ME` (2), `JA-SA-SA-RA-MA-NA` (1) | Core recurring stem SA-SA-RA with prefix alternation JA-/A- and suffix -ME / -MA-NA | Primary Minoan deity name or title ('Lady / Goddess Asasarame') [WIDELY HYPOTHESIZED] |
| `SLOT_4_RITUAL_CLAUSE_A` | 10 | `U-NA-KA-NA-SI` (8), `U-NA-RU-KA-NA-TI` (1), `U-NA-RU-KA-NA-SI` (1) | Recurring clause U-NA-KA-NA-SI with infixed/extended variant U-NA-RU-KA-NA-TI (-SI / -TI alternation) | Ritual action, benediction, or dative-plural recipient clause [HYPOTHETICAL] |
| `SLOT_5_RITUAL_CLAUSE_B` | 10 | `I-PI-NA-MA` (8), `I-PI-NA-MI-NA` (2) | Tightly coupled with Slot 4 & 6; alternates I-PI-NA-MA / I-PI-NA-MI-NA (-MA / -MI-NA) | Paired ritual verb or votive object/blessing [HYPOTHETICAL] |
| `SLOT_6_CLOSING_FORMULA` | 10 | `SI-RU-TE` (10) | Invariant clause-final word across 10/12 libation vessels (0 morphological variation in corpus) | Closing ritual verb, imperative, or benediction ('for well-being / accept / amen-like closer') [HYPOTHETICAL] |

### Key Paradigmatic Alternations
- **Initial A- / JA- alternation:** `A-SA-SA-RA-ME ~ JA-SA-SA-RA-ME`, `A-DI-KI-TE-TE ~ JA-DI-KI-TE-TE` — Glide epenthesis or prefixing particle (j-glide before a- or grammatical prefix)
- **Final -JA / -E alternation (Slot 1):** `A-TA-I-*301-WA-JA ~ A-TA-I-*301-WA-E` — Inflectional ending contrast (e.g., case, number, or verb tense/person)
- **Final -TE / -TU alternation (Slot 2 toponym):** `JA-DI-KI-TE-TE ~ JA-DI-KI-TU` — Case or derivational suffix on the toponym stem DI-KI-T- (Mt. Dikte)
- **Final -MA / -MI-NA alternation (Slot 5):** `I-PI-NA-MA ~ I-PI-NA-MI-NA` — Suffixal extension (-NA) accompanied by stem vowel shift (-MA -> -MI-)
- **Slot 2 sign substitution *314 ~ PU2:** `DU-*314-RE (KO Za 1) ~ DU-PU2-RE (PK Za 8, PK Za 15)` — Direct minimal-pair substitution suggesting *314 shares phonetic/allographic value with PU2

## 4. Permutation-Calibrated Language-Family Affinity Test

Tested **5 major candidate language families** against **8** Linear A semantic anchors using articulatory feature-weighted phonetic alignment calibrated with **500** meaning-swap permutation nulls (seed `42`).

| Candidate Family | Mean Sim | High-Conf Sim (`KU-RO`/`PO-TO-KU-RO`/`KI-RO`) | Null Mean ± SD | z-score | Empirical p-value | Pass p < 0.05? |
| --- | ---: | ---: | ---: | ---: | ---: | :---: |
| Hurro-Urartian | 0.5965 | 0.6439 | 0.4739 ± 0.0335 | +3.65 | 0.0020 | YES |
| Northwest Semitic (Akkadian / Ugaritic / Phoenician) | 0.6366 | 0.6852 | 0.5133 ± 0.0351 | +3.51 | 0.0040 | YES |
| Anatolian / Luwian (Indo-European) | 0.5761 | 0.4800 | 0.4828 ± 0.0297 | +3.14 | 0.0020 | YES |
| Mycenaean / Ancient Greek (Indo-European control) | 0.5641 | 0.6033 | 0.4960 ± 0.0321 | +2.12 | 0.0160 | YES |
| Tyrsenian / Etruscan | 0.4563 | 0.4257 | 0.4433 ± 0.0290 | +0.45 | 0.3273 | no |

- **Typological Vowel Profile:** `a`=46.7%, `i`=18.2%, `u`=18.0%, `e`=12.1%, `o`=4.9% (`a/i/u` = **82.9%**, `e/o` = **17.1%**). Linear A strongly favors a/i/u over e/o (especially low o-series), which typologically resembles 3-vowel Semitic/Hurrian/Anatolian inventories more than 5-vowel Mycenaean Greek, but is non-diagnostic on its own.

### Strongest Individual Anchor Alignments (Top Ranked Family)
Top-ranked by z-score: **Hurro-Urartian** ($z = +3.65$, $p = 0.0020$)

| Concept | Linear A | Candidate Form | Phonetic Sim | Anchor Tier |
| --- | --- | --- | ---: | --- |
| `total_all` | `KU-RO` (`kuro`) | `suwe` | 0.5900 | high (proven internally) |
| `grand_total` | `PO-TO-KU-RO` (`potokuro`) | `talawusuwe` | 0.5417 | high (proven internally) |
| `deficit_owed` | `KI-RO` (`kiro`) | `kiri` | 0.8000 | high (proven internally) |
| `emmer_wheat` | `KU-NI-SU` (`kunisu`) | `kade` | 0.5092 | medium (co-occurs with GRA) |
| `lady_goddess` | `JA-SA-SA-RA-ME` (`jasasarame`) | `allai` | 0.5140 | medium (libation theonym) |
| `lord_master` | `DU-PU2-RE` (`dupure`) | `ewri` | 0.4817 | low-medium (libation title) |
| `dedicate_offer` | `A-TA-I-*301-WA-JA` (`ataiwaja`) | `aruse` | 0.4683 | low-medium (libation opener) |
| `ritual_closer` | `SI-RU-TE` (`sirute`) | `sirate` | 0.8667 | low (invariant libation closer) |

## 5. Tablet-Grouped Cross-Validated Masked-Sign Restoration

Evaluated leave-one-inscription-out restoration across **53** inscriptions (**888** masked sign positions, vocabulary size `56`):

| Metric | Bidirectional Bigram + Position | Unigram Frequency Baseline | Gain |
| --- | ---: | ---: | ---: |
| Top-1 Accuracy | 45.83% | 6.76% | +39.07 pp |
| Top-3 Accuracy | 63.51% | 17.57% | +45.94 pp |
| Top-5 Accuracy | 72.18% | 26.91% | +45.27 pp |
| Mean Reciprocal Rank (MRR) | 0.5765 | — | — |

### Restoration Accuracy by Genre
| Genre | Masked Signs | Top-1 Acc | Top-5 Acc |
| --- | ---: | ---: | ---: |
| `accounting` | 497 | 34.0% | 64.4% |
| `libation` | 331 | 67.7% | 87.6% |
| `sealing` | 13 | 69.2% | 100.0% |
| `storage` | 24 | 20.8% | 37.5% |
| `votive` | 23 | 0.0% | 39.1% |
