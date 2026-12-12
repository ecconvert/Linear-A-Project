# Computational & Statistical Analysis of Linear A

> **Methodological Note:** All phonetic readings follow standard GORILA / Linear B-cognate conventions (Godart & Olivier) as working hypotheses. Because the curated starter corpus contains 53 canonical inscriptions (284 word tokens, 888 syllabogram tokens), all structural findings are calibrated against within-word permutation null baselines (`n = 200`, `seed = 42`) and evaluated with explicit subcorpus controls.

## Executive Summary

- **Corpus Scope:** 53 inscriptions across 15 archaeological sites and 5 genres, totaling 554 tokens (284 words / 131 unique, TTR = 0.461, hapax/vocab = 0.664; 888 syllabograms / 56 unique).
- **Zipf's Law:** Syllabograms fit a power-law rank-frequency decay with exponent $\alpha = 1.216$ ($R^2 = 0.716$); top 10 signs cover 47.3% of occurrences. Words fit $\alpha = 0.713$ ($R^2 = 0.913$).
- **Information Theory:** Unigram entropy $H(X) = 5.181$ bits (vs. $\log_2 |V| = 5.807$ bits), conditional bigram entropy $H(X_t \mid X_{t-1}) = 2.318$ bits, and adjacent mutual information $I(X_{t-1}; X_t) = 2.860$ bits (within-word shuffle null: $z = +18.31$, $p = 0.0050$).
- **Accounting Verification:** 24/26 (92.3%) `KU-RO` and `PO-TO-KU-RO` totals reconcile arithmetically (23 exact, 1 subsection match on `HT 88`, 2 discrepancies: `HT 11b` (declared `180` vs. sum `200`, $\Delta = -20$); `HT 13` (declared `130 J` vs. sum `131`, $\Delta = -0.5$)).
- **Morphology & Lexical Divide:** Pure vowel signs (`A, E, I, O, U`) occur word-initially 72.1% of the time. Word-initial entropy (4.126 bits) is lower than word-final entropy (4.815 bits, $\Delta H = -0.689$, $p = 0.0050$). Hagia Triada administrative vocabulary and peak-sanctuary libation vocabulary share 0 word(s) (Jaccard = 0.0000), despite high sign-inventory overlap (cosine = 0.554).

## 1. Corpus Summary Statistics

### Inscriptions by Genre

| Genre | Inscriptions |
| --- | --- |
| accounting | 33 |
| libation | 12 |
| sealing | 5 |
| votive | 2 |
| storage | 1 |

### Subcorpus Comparison (Accounting vs. Libation)

| Subcorpus | Inscriptions | Words | Vocab | TTR | Hapax/Vocab | Mean Len | Unique Signs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| accounting | 33 | 196 | 93 | 0.474 | 0.677 | 2.54 | 49 |
| libation | 12 | 75 | 32 | 0.427 | 0.625 | 4.41 | 36 |
| HT_administrative | 21 | 151 | 87 | 0.576 | 0.724 | 2.56 | 48 |

### Site Distribution

| Site Code | Inscriptions |
| --- | --- |
| HT | 23 |
| KH | 5 |
| PH | 4 |
| PK | 4 |
| ZA | 4 |
| KN | 3 |
| IO | 2 |
| AP | 1 |
| AR | 1 |
| ARKH | 1 |
| KO | 1 |
| PS | 1 |
| SY | 1 |
| TL | 1 |
| TY | 1 |

## 2. Sign Frequency & Zipf's Law Fit

| Unit | Types | Tokens | Zipf alpha | R^2 | Top-10 Coverage |
| --- | --- | --- | --- | --- | --- |
| Syllabograms | 56 | 888 | 1.2162 | 0.7157 | 47.3% |
| Words | 131 | 284 | 0.7134 | 0.9127 | 34.9% |
| Logograms | 11 | 75 | 1.4241 | 0.8011 | 98.7% |

### Top 15 Syllabograms

| Rank | Sign | Count | Rel. Freq | Cumulative |
| --- | --- | --- | --- | --- |
| 1 | `NA` | 60 | 6.76% | 6.8% |
| 2 | `KU` | 49 | 5.52% | 12.3% |
| 3 | `SA` | 47 | 5.29% | 17.6% |
| 4 | `DA` | 42 | 4.73% | 22.3% |
| 5 | `A` | 41 | 4.62% | 26.9% |
| 6 | `I` | 38 | 4.28% | 31.2% |
| 7 | `KA` | 38 | 4.28% | 35.5% |
| 8 | `TE` | 37 | 4.17% | 39.6% |
| 9 | `JA` | 34 | 3.83% | 43.5% |
| 10 | `TA` | 34 | 3.83% | 47.3% |
| 11 | `RO` | 32 | 3.60% | 50.9% |
| 12 | `RU` | 29 | 3.27% | 54.2% |
| 13 | `RE` | 28 | 3.15% | 57.3% |
| 14 | `PA` | 25 | 2.82% | 60.1% |
| 15 | `SI` | 25 | 2.82% | 63.0% |

## 3. Information-Theoretic & Phonotactic Structure

| Metric | Observed | Null-Model Calibration / Notes |
| --- | --- | --- |
| Max entropy $\log_2(|V|)$ | 5.8074 bits | — |
| Unigram entropy $H(X)$ | 5.1813 bits | Redundancy = 0.108 |
| Conditional bigram entropy $H(X_t \mid X_{t-1})$ | 2.3177 bits | Null = 2.9125 ± 0.0356 (z = -16.71, p = 0.0050) |
| Adjacent mutual information $I(X_{t-1}; X_t)$ | 2.8600 bits | Null = 2.2512 ± 0.0333 (z = +18.31, p = 0.0050) |
| Same-vowel continuation rate | 36.00% | Null = 30.74% (z = +4.34, p = 0.0050) |
| Same-consonant continuation rate | 6.28% | Null = 7.90% (z = -1.76, p = 0.9602) |

### Adjacent Vowel Transition Matrix ($V_{t-1} \to V_t$)

| $V_{t-1} \backslash V_t$ | a | e | i | o | u |
| --- | --- | --- | --- | --- | --- |
| **a** | 163 | 47 | 52 | 5 | 40 |
| **e** | 15 | 7 | 8 | 0 | 6 |
| **i** | 39 | 16 | 26 | 7 | 30 |
| **o** | 1 | 1 | 1 | 1 | 2 |
| **u** | 38 | 20 | 12 | 28 | 10 |

## 4. Distributional Sign-Context Analysis (Ventris-Style Grid Audit)

Built a left/right neighbor PPMI matrix over **41 syllabograms** (occurring $\ge 3$ times) and **104 positional contexts**, followed by exact Jacobi SVD (top 8 components explain **41.5%** of variance).

| Space | Phonetic Grouping | Signs | Within Cos | Between Cos | Diff | z-score | p-value |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PPMI Space | Shared Vowel | 40 | 0.0782 | 0.0649 | +0.0133 | +1.79 | 0.0498 |
| PPMI Space | Shared Consonant | 37 | 0.0872 | 0.0673 | +0.0200 | +2.01 | 0.0199 |
| SVD-8 Space | Shared Vowel | 40 | 0.3094 | 0.3013 | +0.0081 | +0.16 | 0.4527 |
| SVD-8 Space | Shared Consonant | 37 | 0.3551 | 0.2892 | +0.0659 | +1.82 | 0.0348 |

### Top 12 Distributionally Similar Sign Pairs (PPMI Cosine)

| Sign Pair | PPMI Cos | SVD Cos | Same Vowel | Same Consonant |
| --- | --- | --- | --- | --- |
| `QE` — `SA` | 0.452 | 0.857 | No | No |
| `MI` — `TI` | 0.439 | 0.759 | Yes | No |
| `KI` — `RI` | 0.433 | 0.753 | Yes | No |
| `*301` — `RA2` | 0.426 | 0.607 | No | No |
| `DI` — `KI` | 0.416 | 0.869 | Yes | No |
| `PA3` — `TI` | 0.412 | 0.888 | No | No |
| `KI` — `TE` | 0.391 | 0.980 | No | No |
| `U` — `WA` | 0.367 | 0.871 | No | No |
| `MA` — `RU` | 0.366 | 0.901 | No | No |
| `QA` — `QE` | 0.353 | 0.901 | No | Yes |
| `RA` — `RA2` | 0.342 | 0.653 | Yes | Yes |
| `RA2` — `TI` | 0.331 | 0.784 | No | No |

## 5. Accounting Verification (`KU-RO` & `PO-TO-KU-RO`)

| Tablet | Site | Keyword | Declared | Computed Sum | Diff | Status |
| --- | --- | --- | --- | --- | --- | --- |
| HT 9a | HT | `KU-RO` | 31 | 31 | +0 | exact_match |
| HT 11b | HT | `KU-RO` | 180 | 200 | -20 | discrepancy |
| HT 13 | HT | `KU-RO` | 130 J | 131 | -0.5 | discrepancy |
| HT 25a | HT | `KU-RO` | 22 | 22 | +0 | exact_match |
| HT 27a | HT | `KU-RO` | 277 | 277 | +0 | exact_match |
| HT 85a | HT | `KU-RO` | 30 | 30 | +0 | exact_match |
| HT 88 | HT | `KU-RO` | 6 | 39 | +0 | subsection_match |
| HT 89 | HT | `KU-RO` | 87 | 87 | +0 | exact_match |
| HT 94a | HT | `KU-RO` | 110 | 110 | +0 | exact_match |
| HT 100 | HT | `KU-RO` | 97 | 97 | +0 | exact_match |
| HT 102 | HT | `KU-RO` | 1060 | 1060 | +0 | exact_match |
| HT 117a | HT | `KU-RO` | 10 | 10 | +0 | exact_match |
| HT 122a | HT | `KU-RO` | 31 | 31 | +0 | exact_match |
| HT 122b | HT | `KU-RO` | 65 | 65 | +0 | exact_match |
| HT 122b | HT | `PO-TO-KU-RO` | 96 | 96 | +0 | exact_match |
| KH 5 | KH | `KU-RO` | 9 | 9 | +0 | exact_match |
| KH 6 | KH | `KU-RO` | 25 | 25 | +0 | exact_match |
| KH 7a | KH | `KU-RO` | 20 | 20 | +0 | exact_match |
| PH 6 | PH | `KU-RO` | 12 | 12 | +0 | exact_match |
| PH 31a | PH | `KU-RO` | 60 | 60 | +0 | exact_match |
| ZA 4a | ZA | `KU-RO` | 30 | 30 | +0 | exact_match |
| ZA 10a | ZA | `KU-RO` | 14 | 14 | +0 | exact_match |
| ZA 15 | ZA | `KU-RO` | 80 | 80 | +0 | exact_match |
| KN 1a | KN | `KU-RO` | 80 | 80 | +0 | exact_match |
| ARKH 2 | ARKH | `KU-RO` | 18 | 18 | +0 | exact_match |
| TY 3a | TY | `KU-RO` | 45 | 45 | +0 | exact_match |

## 6. Positional Profiles & Morphological Alternations

- **Exact Conservation Check:** Initial (284) + Medial (328) + Final (276) = **888** total syllabogram occurrences.
- **Pure Vowel Initial Bias:** Pure vowel signs (`A, E, I, O, U`) appear word-initially in 75/104 (72.1%) occurrences.
- **Word-Boundary Asymmetry (multi-sign words, n = 276):** $H_{\text{init}} = 4.126$ bits (Gini = 0.508) vs. $H_{\text{final}} = 4.815$ bits (Gini = 0.513), $\Delta H = -0.689$ bits (permutation $z = -7.66$, two-sided $p = 0.0050$).

### Discovered Suffix-Alternation Paradigms (Shared Stems)

| Shared Stem | Forms | Alternating Endings | Attested Words |
| --- | --- | --- | --- |
| `A-TA-I-*301-WA-` | 2 | `-E`, `-JA` | `A-TA-I-*301-WA-E`, `A-TA-I-*301-WA-JA` |
| `U-NA-RU-KA-NA-` | 2 | `-SI`, `-TI` | `U-NA-RU-KA-NA-SI`, `U-NA-RU-KA-NA-TI` |
| `A-TA-I-*301-` | 3 | `-DE-KA`, `-WA-E`, `-WA-JA` | `A-TA-I-*301-DE-KA`, `A-TA-I-*301-WA-E`, `A-TA-I-*301-WA-JA` |
| `JA-SA-SA-RA-` | 2 | `-MA-NA`, `-ME` | `JA-SA-SA-RA-MA-NA`, `JA-SA-SA-RA-ME` |
| `I-PI-NA-` | 2 | `-MA`, `-MI-NA` | `I-PI-NA-MA`, `I-PI-NA-MI-NA` |
| `JA-DI-KI-` | 2 | `-TE-TE`, `-TU` | `JA-DI-KI-TE-TE`, `JA-DI-KI-TU` |
| `A-TA-` | 5 | `-I-*301-DE-KA`, `-I-*301-WA-E`, `-I-*301-WA-JA`, `-NA-TE`, `-NO` | `A-TA-I-*301-DE-KA`, `A-TA-I-*301-WA-E`, `A-TA-I-*301-WA-JA`, `A-TA-NA-TE`, `A-TA-NO` |
| `A-SA-` | 3 | `-MU-NE`, `-RA2`, `-SA-RA-ME` | `A-SA-MU-NE`, `A-SA-RA2`, `A-SA-SA-RA-ME` |
| `I-DA-` | 3 | `-A`, `-MA-TE`, `-∅` | `I-DA`, `I-DA-A`, `I-DA-MA-TE` |
| `TA-NA-` | 3 | `-I-*301-U-TI-NU`, `-RA-TE-U-TI-NU`, `-TI` | `TA-NA-I-*301-U-TI-NU`, `TA-NA-RA-TE-U-TI-NU`, `TA-NA-TI` |
| `U-NA-` | 3 | `-KA-NA-SI`, `-RU-KA-NA-SI`, `-RU-KA-NA-TI` | `U-NA-KA-NA-SI`, `U-NA-RU-KA-NA-SI`, `U-NA-RU-KA-NA-TI` |
| `A-KA-` | 2 | `-O-NE`, `-RU` | `A-KA-O-NE`, `A-KA-RU` |

### Discovered Prefix-Alternation Paradigms

| Shared Final Stem | Forms | Alternating Prefixes | Attested Words |
| --- | --- | --- | --- |
| `-DI-KI-TE-TE` | 2 | `A-`, `JA-` | `A-DI-KI-TE-TE`, `JA-DI-KI-TE-TE` |
| `-SA-SA-RA-ME` | 2 | `A-`, `JA-` | `A-SA-SA-RA-ME`, `JA-SA-SA-RA-ME` |
| `-KA-NA-SI` | 2 | `U-NA-`, `U-NA-RU-` | `U-NA-KA-NA-SI`, `U-NA-RU-KA-NA-SI` |
| `-U-TI-NU` | 2 | `TA-NA-I-*301-`, `TA-NA-RA-TE-` | `TA-NA-I-*301-U-TI-NU`, `TA-NA-RA-TE-U-TI-NU` |
| `-DA-RE` | 3 | `JA-MI-`, `SI-`, `∅-` | `DA-RE`, `JA-MI-DA-RE`, `SI-DA-RE` |
| `-NA-SI` | 3 | `U-MI-`, `U-NA-KA-`, `U-NA-RU-KA-` | `U-MI-NA-SI`, `U-NA-KA-NA-SI`, `U-NA-RU-KA-NA-SI` |
| `-I-DA` | 2 | `I-NA-`, `∅-` | `I-DA`, `I-NA-I-DA` |
| `-KA-SE` | 2 | `DI-DI-`, `PI-TA-` | `DI-DI-KA-SE`, `PI-TA-KA-SE` |
| `-KU-RO` | 2 | `PO-TO-`, `∅-` | `KU-RO`, `PO-TO-KU-RO` |
| `-MA-NA` | 2 | `JA-SA-SA-RA-`, `SA-JA-` | `JA-SA-SA-RA-MA-NA`, `SA-JA-MA-NA` |

### Libation Formula Structural Variants (12 Vessels)

| Formula Slot | Variants | Attestations | Forms (Count) |
| --- | --- | --- | --- |
| slot_1_opening | 3 | 11 | `A-TA-I-*301-WA-JA` (7); `TA-NA-I-*301-U-TI-NU` (3); `A-TA-I-*301-WA-E` (1) |
| slot_2_dikte_or_epithet | 7 | 9 | `A-DI-KI-TE-TE` (2); `JA-DI-KI-TE-TE` (2); `DI-KI-TE` (1); `I-DA` (1); `I-DA-A` (1); `I-NA-I-DA` (1); `JA-DI-KI-TU` (1) |
| slot_3_theonym | 3 | 10 | `JA-SA-SA-RA-ME` (7); `A-SA-SA-RA-ME` (2); `JA-SA-SA-RA-MA-NA` (1) |
| slot_4_unakana | 3 | 10 | `U-NA-KA-NA-SI` (8); `U-NA-RU-KA-NA-SI` (1); `U-NA-RU-KA-NA-TI` (1) |
| slot_5_ipinami | 2 | 10 | `I-PI-NA-MA` (8); `I-PI-NA-MI-NA` (2) |
| slot_6_sirute | 1 | 10 | `SI-RU-TE` (10) |

## 7. Cross-Site & Cross-Genre Lexical Overlap

| Comparison | Vocab A | Vocab B | Shared Words | Word Jaccard | Sign Cosine | Sign JSD (bits) |
| --- | --- | --- | --- | --- | --- | --- |
| HT Administrative vs. Libation | 87 | 32 | 0 | 0.0000 | 0.5545 | 0.3081 |
| All Accounting vs. Libation | 93 | 32 | 1 | 0.0081 | 0.5462 | 0.3066 |

### Top Multi-Site Attested Words

| Word | Sites | Site Codes | Genres |
| --- | --- | --- | --- |
| `KU-RO` | 7 | ARKH, HT, KH, KN, PH, TY, ZA | accounting |
| `U-NA-KA-NA-SI` | 7 | AP, IO, KN, KO, PK, SY, TL | libation |
| `A-TA-I-*301-WA-JA` | 6 | AP, IO, KO, PK, SY, TL | libation |
| `I-PI-NA-MA` | 6 | AP, IO, KO, PK, PS, TL | libation |
| `SI-RU-TE` | 6 | AP, IO, KO, PK, PS, TL | libation |
| `A-DU` | 5 | HT, KN, PH, TY, ZA | accounting |
| `JA-SA-SA-RA-ME` | 5 | AP, IO, PK, PS, TL | libation |
| `KA-PA` | 4 | HT, KH, PH, ZA | accounting, sealing |
| `SA-RA2` | 4 | ARKH, HT, KH, ZA | accounting, sealing |
| `DA-KU-NA` | 3 | HT, KH, ZA | accounting |
| `SA-RU` | 3 | HT, PH, TY | accounting |
| `TA-NA-I-*301-U-TI-NU` | 3 | IO, KN, PS | libation |
| `TA-NA-TI` | 3 | HT, KH, ZA | accounting |
| `A-SA-SA-RA-ME` | 2 | PH, PK | libation, sealing |
| `A-SE` | 2 | HT, ZA | accounting, storage |

## 8. Reproducibility

Regenerate `results/metrics.json` and `results/analysis_report.md` from the repository root:

```bash
python3 scripts/run_analysis.py --permutations 200 --seed 42
```
