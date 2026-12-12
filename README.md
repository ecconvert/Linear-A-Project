# Linear A Computational Research & Analysis Toolkit

A reproducible Python toolkit and curated epigraphic dataset for computational linguistics, statistical structure analysis, and decipherment research on **Minoan Linear A** (ca. 1800–1450 BCE).

Built with **zero external runtime dependencies** (pure Python 3.12 standard library for corpus loading, information theory, exact Jacobi SVD distributional clustering, morphology, and accounting verification; `pytest` for testing).

## Repository Structure

```text
Linear-A-Project/
├── data/
│   ├── linear_a_corpus.json       # 53 canonical GORILA-grounded inscriptions (15 sites, 5 genres, 6 document types)
│   ├── signary.json               # 103 AB/A signs with provisional Linear B values, CV decompositions, & Unicode codepoints
│   └── README.md                  # Provenance, epigraphic conventions, and scholarly caveats
├── docs/
│   ├── literature_review.md       # Synthesis of Linear A scholarship & computational decipherment literature (18 arXiv papers)
│   └── references.json            # Structured metadata for all 18 referenced arXiv papers
├── src/
│   ├── corpus.py                  # Dataclasses and loaders/filters for the corpus and signary
│   ├── analysis.py                # Zipf's law, Shannon/conditional entropy, PPMI+SVD Ventris grid, KU-RO accounting checks
│   └── morphology.py              # Positional profiles, boundary entropy/Gini asymmetry, libation variants, lexical overlap
├── scripts/
│   ├── fetch_corpus.py            # Reproducible corpus & signary builder and validator
│   └── run_analysis.py            # End-to-end analysis pipeline generating results/
├── results/
│   ├── metrics.json               # Structured JSON output of all statistical & morphological metrics
│   └── analysis_report.md         # Publication-style Markdown report of all findings
├── tests/                         # Comprehensive pytest verification suite (17 tests)
└── .licenses/
    └── literature_search_arxiv_LICENSE.txt
```

## Quickstart

Validate the corpus and signary:

```bash
python3 scripts/fetch_corpus.py --validate-only
```

Reproduce the full statistical, distributional, accounting, and morphological analysis (`results/metrics.json` and `results/analysis_report.md`):

```bash
python3 scripts/run_analysis.py --permutations 200 --seed 42
```

Run the test suite:

```bash
pytest -v
```

## Summary of Key Findings

- **Corpus Coverage ([`data/README.md`](data/README.md)):** 53 well-preserved canonical inscriptions across 15 Minoan sites (21 Hagia Triada accounting tablets, 12 peak-sanctuary libation formula vessels, plus Khania, Phaistos, Zakros, Knossos, Arkhanes, Tylissos, and Arkalochori documents), totaling 554 tokens (284 words / 131 unique, 888 syllabograms / 56 unique, 75 logograms, 191 numerals, 4 fractions).
- **Zipf's Law & Information Theory ([`results/analysis_report.md`](results/analysis_report.md)):** Words follow a power law with $\alpha = 0.713$ ($R^2 = 0.913$); syllabograms yield $\alpha = 1.216$ ($R^2 = 0.716$). Unigram sign entropy is $H(X) = 5.181$ bits (out of $\log_2 |V| = 5.807$), dropping to conditional bigram entropy $H(X_t \mid X_{t-1}) = 2.318$ bits with adjacent mutual information $I(X_{t-1}; X_t) = 2.860$ bits (within-word shuffle null $z = +18.31$, $p = 0.0050$). Same-vowel continuation occurs at 36.0% vs. 30.7% null ($z = +4.34$, $p = 0.0050$).
- **Ventris-Style Distributional Grid Audit:** In left/right-context PPMI space, sign pairs sharing a provisional Linear B vowel ($\Delta = +0.0133$, $p = 0.0498$) and consonant ($\Delta = +0.0200$, $p = 0.0199$) both cluster above permutation null baselines; consonant clustering persists in rank-8 SVD space ($\Delta = +0.0659$, $p = 0.0348$).
- **Accounting Verification (`KU-RO` / `PO-TO-KU-RO`):** 24 of 26 accounting entries (92.3%) reconcile (23 exact sums including the cross-face grand total `PO-TO-KU-RO = 96 = 31 + 65` on `HT 122b`, plus the `KI-RO` subsection on `HT 88`), while accurately flagging the classic 0.5 scribal discrepancy on `HT 13` (`131.0` vs. `130.5`) and `HT 11b` (`-20`).
- **Morphology & Genre Separation:** Pure vowels occur word-initially 72.1% of the time, with strong word-boundary asymmetry ($H_{\text{init}} = 4.126 < H_{\text{final}} = 4.815$ bits, $z = -7.66$, $p = 0.0050$). Automated alternation discovery recovers canonical libation variants (`A-/JA-SA-SA-RA-ME/-MA-NA`, `U-NA(-RU)-KA-NA-SI/-TI`, `I-PI-NA-MA/-MI-NA`, `A-TA-I-*301-WA-JA/-E`). Hagia Triada administrative tablets and peak-sanctuary libation vessels share zero word types (Jaccard = `0.0000`) despite moderate sign-distribution similarity (cosine = `0.5545`).

## Documentation & Acknowledgments

- **Literature Review:** See [`docs/literature_review.md`](docs/literature_review.md) and [`docs/references.json`](docs/references.json). The literature survey was compiled using the [arXiv API](https://info.arxiv.org/help/api/index.html) (terms notice in [`.licenses/literature_search_arxiv_LICENSE.txt`](.licenses/literature_search_arxiv_LICENSE.txt)).
- **Corpus & Epigraphic Caveats:** See [`data/README.md`](data/README.md). Linear A remains undeciphered; Linear B-cognate phonetic values are provisional analytical conventions.
- **Full Analysis Report:** See [`results/analysis_report.md`](results/analysis_report.md).