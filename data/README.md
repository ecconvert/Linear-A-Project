# Linear A Starter Corpus & Signary (`data/`)

This directory contains a curated, machine-readable Linear A corpus and signary reference table designed for reproducible computational linguistics, statistical decipherment experiments, and paleographic/morphological analysis.

## Files

- **`linear_a_corpus.json`** — 53 canonical, well-preserved Linear A inscriptions spanning 15 Minoan findspots and 6 document types (`tablet`, `libation_table`, `roundel`, `nodulus`, `pithos`, `votive_metal`) across 5 functional genres (`accounting`, `libation`, `sealing`, `storage`, `votive`).
- **`signary.json`** — 103 Linear A signs (pure vowel syllabograms, CV syllabograms, undeciphered Linear A-only syllabograms, commodity/personnel logograms, GORILA A700-series fractions, and Aegean decimal numerals) with AB/A sign numbers, provisional CV decompositions, and official Unicode codepoints (`U+10600`–`U+1077F` and `U+10100`–`U+1013F`).

Both files are deterministically generated and validated by [`scripts/fetch_corpus.py`](../scripts/fetch_corpus.py):

```bash
python3 scripts/fetch_corpus.py
python3 scripts/fetch_corpus.py --validate-only
```

## Provenance & Sources

1. **GORILA**: Transliterations and AB/A sign numbering follow the standard scholarly corpus *Recueil des inscriptions en linéaire A* (Louis Godart & Jean-Pierre Olivier, Vols. I–V, École Française d'Athènes, 1976–1985).
2. **Transliteration Conventions**: Standard Linear B-cognate phonetic readings for shared AB signs follow GORILA and John Younger's widely used digital Linear A conventions.
3. **Open Database Assessment**: During corpus construction, public online databases were inspected:
   - **SigLA** (`https://sigla.phis.me`, Ester Salgarella & Simon Castellan, CC BY-NC-SA 4.0) stores its client-side database in an OCaml `Marshal`-encoded binary payload (`database.js`) compiled for `js_of_ocaml` and primarily covers administrative clay tablets.
   - **lineara.xyz** (`mwenge/lineara.xyz`) does not declare an open-source license on GitHub.
   - Consequently, this repository ships a clean, self-contained, offline-reproducible curated starter corpus built directly from standard published GORILA transliterations, avoiding opaque binary scraping or unclear third-party redistribution terms.

## Corpus Composition

| Category | Count | Highlights |
| --- | --- | --- |
| **Hagia Triada (`HT`) accounting tablets** | 21 | HT 1, 6a, 7a, 9a, 11b, 13, 25a, 27a, 31, 85a, 86a, 88, 89, 94a, 95a/b, 100, 102, 117a, 122a/b — including `KU-RO` totals, `PO-TO-KU-RO` grand total (HT 122b), `KI-RO` deficits, and the vessel inventory HT 31 |
| **Libation formula stone vessels** | 12 | IO Za 2, IO Za 6, PK Za 8/11/12/15, TL Za 1, SY Za 2, KO Za 1, PS Za 2, KN Za 10, AP Za 2 — capturing morphological/orthographic variants (`A-TA-I-*301-WA-JA` / `-WA-E`, `JA-SA-SA-RA-ME` / `A-SA-SA-RA-ME` / `-MA-NA`, `U-NA-KA-NA-SI` / `U-NA-RU-KA-NA-TI`, `I-PI-NA-MA` / `I-PI-NA-MI-NA`, `SI-RU-TE`) |
| **Other sites & document types** | 20 | Khania (`KH`), Phaistos (`PH`), Zakros (`ZA`), Knossos (`KN`), Arkhanes (`ARKH`), Tylissos (`TY`), Arkalochori (`AR`), plus Hagia Triada roundels/noduli (`HT Wc 3001`, `HT Wa 1020`) |

## Epigraphic Conventions & Caveats

1. **Provisional Phonetic Values**: Linear A remains undeciphered. Assigning Linear B phonetic values (e.g., `DA`, `KA`, `KU`, `RO`) to homomorphic AB signs is a standard working hypothesis supported by shared toponyms (such as `PA-I-TO` = Phaistos) and structural parallels, but individual Minoan phonemes may have differed from Mycenaean Greek (e.g., voicing, aspiration, or liquid `r`/`l` distinctions).
2. **Undeciphered Signs**: Signs without secure Linear B phonetic values are transcribed with their GORILA asterisk notation (e.g., `*301`, `*118`, `*314`).
3. **Homomorphic Sign Disambiguation**:
   - `AB30` serves both as syllabogram `NI` and as the fig logogram `FIC`; in `signary.json`, the logographic usage is given the distinct ID `AB30_LOG` (`value: "FIC"`).
   - `A704` (GORILA fraction `E`, value `1/4`) is assigned `value: "FRAC_E"` to prevent collision with the pure vowel syllabogram `AB38` (`value: "E"`).
4. **Fractions**: Decimal values for GORILA A700-series fractions (`J = 0.5`, `FRAC_E = 0.25`, `F = 0.125`, etc.) reflect standard Bennett / Corazza–Ferrara estimates; note that HT 13 exhibits the well-known 0.5 scribal discrepancy (`131.0` item sum vs. `KU-RO 130 J`).
5. **Sample Scope**: This starter corpus focuses on well-preserved canonical inscriptions suitable for computational prototyping rather than all ~1,427 known Linear A artifacts (many of which are single-sign or severely damaged fragments).
