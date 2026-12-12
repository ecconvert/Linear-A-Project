# Computational Linear A Research: Literature Review & Methodological Framework

> **Literature Search Attribution & Terms Notice:** This review was compiled using the `literature-search-arxiv` skill (`scripts/search_arxiv.py`) querying the arXiv API in strict compliance with the [arXiv API Terms of Use](https://info.arxiv.org/help/api/index.html) (see `.licenses/literature_search_arxiv_LICENSE.txt`). Individual paper licenses should be verified before redistributing full texts. Structured metadata for all 18 retrieved arXiv papers is stored in [`docs/references.json`](references.json).

---

## 1. State of Linear A Scholarship

### 1.1 Script, Chronology, and Signary
Linear A is an undeciphered Bronze Age Aegean writing system attested primarily on Crete (and select Aegean islands and mainland sites) from approximately **1800 to 1450 BCE** (Middle Minoan II through Late Minoan IB), overlapping chronologically with Cretan Hieroglyphic and directly inspiring Mycenaean **Linear B** (deciphered in 1952 by Michael Ventris as an archaic form of Greek).

Structurally, Linear A is a **logosyllabary** comprising:
- **Core Syllabograms (~90–100 signs):** Predominantly open-syllable (CV and V) phonetic signs. Roughly **60–75%** of Linear A syllabograms have clear graphic homomorphs in Linear B (labeled `AB01`–`AB180` in the standard GORILA taxonomy), alongside Linear A-specific signs (`A301`–`A364`).
- **Logograms / Ideograms & Ligatures:** Signs denoting commodities (grain, wine, figs, olives, oil, livestock, vessels, personnel) and compound ligatures combining a commodity sign with a phonetic qualifier.
- **Numerals & Fractions:** A well-understood **base-10** non-positional numeral system (units, tens, hundreds, thousands) paired with a rich fractional signary (`A701`–`A732`, e.g., `J`, `E`, `B`, `L`, `F`, `D`, `K`) whose exact unit-fraction ratios remain an active area of computational and metrological study.

The surviving corpus is **small and fragmentary**: roughly **1,400–1,500 inscriptions** containing ~7,300–7,500 sign occurrences in total, dominated by clay administrative tablets (especially from Hagia Triada, `HT`), roundels, nodules, and ~30–40 stone offering tables and metal objects bearing religious inscriptions.

### 1.2 Standard Corpora and Digital Editions
- **GORILA** (*Recueil des inscriptions en linéaire A*, Godart & Olivier, 1976–1985): The canonical 5-volume print edition establishing sign numbering (`AB` shared with Linear B, `A` unique to Linear A) and site prefixes (`HT`, `KN`, `KH`, `ZA`, `PK`, `IO`, `SY`, `PH`, `TY`, etc.).
- **John Younger's Linear A Corpus:** Widely used online transliterated corpus and lexicon applying Linear B phonetic values to `AB` homomorphs, facilitating computational parsing.
- **SigLA** (*The Signs of Linear A*, Salgarella & Castellan): Modern paleographic and structural digital database tracking sign variants, allographs, ligatures, and Linear A–B transmission continuity.
- **Unicode Block (`U+10600`–`U+1077F`):** Standardizes 341 Linear A codepoints for digital encoding.

### 1.3 Linear B Phonetic Parallels and Limits of Transliteration
Applying Linear B phonetic values to graphically identical `AB` signs produces consistent readings for several Cretan place names (`PA-I-TO` = Phaistos, `KU-DO-NI` = Kydonia, `SU-KI-RI-TA` = Sybrita, `SE-TO-I-JA`), supporting the consensus that Linear B largely inherited Linear A's phonetic grid. However, **exact phonological equivalence cannot be assumed**:
- Linear B under-represents Greek stop voicing (lacking distinct signs for *p/b/ph*, *k/g/kh*) and merges *l* and *r*, features likely inherited from Minoan phonology rather than invented for Greek.
- Linear A exhibits a higher frequency of `a`-series and `i`-series signs and lower frequency of `o`-series signs than Mycenaean Greek, suggesting a different underlying vowel system (possibly a 3- or 4-vowel inventory with secondary palatalization/labialization).
- Unmatched `A300+` signs have no Linear B phonetic counterparts and must be analyzed distributionally.

### 1.4 Known Vocabulary, Formulas, and Accounting Structure
Despite the unknown underlying language, internal structural analysis has established several high-confidence anchors:
- **Accounting Totals & Deficits:**
  - `KU-RO` ("total") — consistently precedes the arithmetic sum of preceding numeric entries on Hagia Triada (`HT`) and other accounting tablets.
  - `PO-TO-KU-RO` ("grand total") — sums multiple `KU-RO` subtotals (e.g., `HT 122`, `HT 131`).
  - `KI-RO` ("deficit" / "owed" / "missing") — appears alongside smaller quantities contrasting with delivered amounts.
- **The Minoan Libation Formula:** Recurring on stone libation tables and ritual vessels from peak sanctuaries (`IO`, `PK`, `SY`, `TL`, `KN`, `KO`), exhibiting a structured sequence with morphological variants:
  - `(J)A-TA-I-*301-WA-JA` (frequently opening the formula, with prefix alternation `A-` / `JA-`)
  - `JA-SA-SA-RA-ME` (often interpreted as a theonym or ritual epithet, with variants `A-SA-SA-RA-ME`, `JA-SA-SA-RA-MA-NA`)
  - `U-NA-KA-NA-SI`, `I-PI-NA-MA`, `SI-RU-TE` (recurring ritual/verbal or dedicatory clauses)
- **Administrative Tablet Grammar:** Most `HT` tablets follow a rigid **Header (site/transaction/person) → Entry list (sign-group + commodity logogram + integer/fraction) → Total (`KU-RO` + sum)** schema.
- **Genetic Affiliation Hypotheses:** Proposals linking Minoan to Anatolian (Luwian), Hurro-Urartian, Northwest Semitic, Tyrsenian, or Indo-European more broadly remain unproven; the prevailing scholarly consensus treats Minoan as an **unclassified language (or isolate)** pending rigorous, falsifiable quantitative evidence.

---

## 2. Computational Approaches in the Literature

A systematic arXiv search retrieved **18 directly relevant papers** across four methodological pillars that directly inform computational Linear A analysis.

### 2.1 Neural & Unsupervised Decipherment of Ancient Scripts
- **Minimum-Cost Flow Neural Decipherment (`1906.06718v1`):** Luo, Cao & Barzilay (ACL 2019) introduced the first neural automatic decipherment system evaluated on **Linear B** (alongside Ugaritic). By encoding historical sound-change regularities into a sequence-to-sequence character alignment model trained via minimum-cost flow, their system translated **67.3% of Linear B–Ancient Greek cognates** without parallel supervision. For Linear A, this demonstrates that phonetic-correspondence models are viable *if* a candidate related language exists, while highlighting that the absence of a confirmed genetic relative is the primary bottleneck.
- **Phonetic Priors & Language-Closeness Discovery (`2010.11054v1`):** Extending their 2019 framework, Luo et al. (2020) tackled two core challenges shared by Linear A: **(1) undersegmented scripts** and **(2) unknown closest known language**. Using IPA-derived phonological feature embeddings, their generative model jointly infers word segmentation and cognate alignment, and introduces a quantitative **language-closeness metric**. Evaluated on Gothic, Ugaritic, and undeciphered **Iberian**, it accurately identified genetic relatives for Gothic/Ugaritic while finding no strong support for the Iberian–Basque hypothesis. This framework provides a rigorous blueprint for testing proposed Minoan language-family affinities without cherry-picking cognates.
- **Deep Learning Language-Family Affinity (`2409.02393v2`):** Lerner (2024) applied convolutional GANs (c-GANs) to transliterated text fragments across extant, ancient, and undeciphered **Cypro-Minoan** (a direct Aegean cousin of Linear A), exploring translation-agnostic affinity classification.
- **Multilingual Seq2Seq Substitution Solvers (`2012.15229v2`):** Aldarrab & May (2020) showed that end-to-end multilingual seq2seq models can crack noisy historical substitution ciphers without prior target-language identification, offering insights into noise-tolerant character-mapping hypotheses.

### 2.2 Statistical, Information-Theoretic, and Distributional Analysis
- **N-Gram Markov Chains & Syntactic Sign Classes (`0901.3017v1`):** Yadav et al. (2009, *PLoS ONE*) applied $n$-gram Markov models to the small, undeciphered Indus corpus—identifying text-initial and text-final boundary signs, directional transition asymmetries, groups of signs sharing identical syntactic contexts, intermediate conditional entropy, and probabilistic restoration of damaged signs.
- **Complex Network & Recursive Segmentation Analysis (`1005.4997v1`):** Sinha et al. (2010, *Computer Speech & Language*) modeled sign co-occurrence networks and recursive segmentation trees to uncover hierarchical syntactic structure without phonetic assumptions.
- **Universal Word-Boundary Asymmetry ("Handedness") (`1509.09121v2`):** Ashraf & Sinha (2015) demonstrated across numerous languages and scripts that sign occurrence distributions at word beginnings vs. word ends exhibit a universal quantitative asymmetry (measured via **Shannon entropy** and the **Gini index**): word-initial positions are systematically less constrained than word-final positions, even in bare roots. This provides a phonetic-free test for **affixation directionality** and word segmentation in Linear A.
- **Cross-Linguistic Conditional Character Entropy (`2010.14697v2`):** Lindemann & Bowern (2020) compiled 294 modern language samples and 18 historical texts to calibrate **conditional character entropy ($H_2$)** against script type, inventory size, glyph compositionality, and scribal conventions. Any entropy measurement on Linear A syllabograms must be calibrated against syllabaries of comparable inventory size (~70–90 signs) rather than 26-letter alphabets.
- **Zipf Scaling & Anchor-Based Word Similarity (`0808.2904v1`, `0808.3616v3`):** Smith (2008a, 2008b) applied Zipf-plot diagnostics and distributional word-similarity pairing to undeciphered Meroitic, leveraging a small set of known words to extract partial semantic classes for unknown words—directly analogous to anchoring Linear A distributional similarity on `KU-RO`, `PO-TO-KU-RO`, `KI-RO`, and libation terms.
- **Economic & Administrative Corpus Parallels (`1812.00049v1`):** Rao (2018) analyzed miniature administrative tablets and rationing parallels across proto-Elamite, proto-Cuneiform, and Indus seals, highlighting how repetitive economic bookkeeping creates strong structural regularities distinct from prose.

### 2.3 Epigraphic Restoration & Human-Workflow AI
- **Neural Restoration of Damaged Inscriptions (`1910.06262v1`):** Assael, Sommerschield & Prag (EMNLP 2019) introduced **Pythia**, a deep neural model trained on ancient Greek epigraphy (`PHI-ML`) that restores missing characters in damaged inscriptions (30.1% CER vs. 57.3% for human epigraphists; 73.5% top-20 recall). Even without deciphering Minoan, sequence models trained on Linear A can propose ranked restorations for fragmentary tablets and score competing epigraphic readings.
- **LLM/LVLM Benchmarks on Rare Non-Unicode Scripts (`2501.17785v1`):** Shih, Lin & Hsieh (2025) evaluated frontier LLMs/LVLMs on deciphering rare scripts, documenting tokenization pitfalls and the gap between glyph-level visual representations and structured symbolic descriptions.
- **Human-Workflow-Inspired Decipherment Pipelines (`2607.17849v1`):** Liu et al. (2026, *The Innovation*) introduced **AlphaOracle** for Oracle Bone Script, integrating morphological decomposition, contextual retrieval, and philological validation into explicit, **confidence-weighted evidence chains** rather than opaque black-box predictions—a strong design principle for transparent Linear A tooling.

### 2.4 Methodological Audits, Null Models, and Epistemic Guardrails (2026 Literature)
A crucial theme emerging from recent 2026 computational decipherment audits is that **standard statistical metrics are vulnerable to false positives and corpus artifacts** unless paired with rigorous controls:
- **Non-Specificity of Statistical Measures (`2608.02999v1`):** Raghavendra (2026) constructed **SIGIL**, a 3,000-text synthetic non-linguistic emblem system with compositional semantics but zero phonological encoding, and showed that it reproduces canonical Indus-like signatures across entropy, directional asymmetry, frequency, network, and even sequential dictionary-coverage tests (achieving high apparent coverage for English, Sanskrit, and Tamil!). **Lesson for Linear A:** Every statistical and alignment test *must* include **grouped held-out validation** and **structured non-linguistic / permuted null baselines**.
- **Calibrated Known-Answer Controls (`2610.34499v2`):** Zhang & Sheng (2026) demonstrated that statistical tests on undeciphered scripts (Voynich) are interpretable only when calibrated on known-answer corpora (28 texts in 16 languages) with matched search budgets and held-out evaluation (e.g., line-level word-pair recurrence).
- **Clustering & Provenance Confound Audits (`2607.00185v2`):** Contreras (2026) audited UMAP/HDBSCAN clustering and provenance classification on Inka khipus (OKR v2.1.0), uncovering two major traps directly applicable to Linear A:
  1. **Embedding silhouette inflation:** UMAP produced silhouette = 0.82 while raw feature-space silhouette was only 0.06, and permutation null tests were not rejected ($p > 0.82$).
  2. **Cataloger/missingness confounds:** Apparent site/provenance clusters tracked recording conventions and missingness rather than ancient artifact structure.
  - **Lesson for Linear A:** Clustering (e.g., Ventris-grid sign grouping) must be validated in **raw feature space with permutation null tests**, and site/genre analyses must control for corpus imbalance (e.g., Hagia Triada `HT` dominance vs. sanctuary libation vessels).
- **Locked Blind-Test Partitions (`2612.17262v1`):** Kummervold (2026) demonstrated strict train/validation/blind-test locking when evaluating unsupervised distributional sign-class clustering and transition graphs on an undeciphered corpus.

---

## 3. Concrete, Testable Research Questions & Experiments for This Repository

Based on the scholarship and methodological guardrails above, we propose **five concrete, falsifiable computational experiments** suited for `src/` and `results/` in this repository:

### Experiment 1: Information-Theoretic & Distributional Profiling (with Null Controls)
- **Research Question:** How do Linear A's sign unigram entropy ($H_1$), bigram conditional entropy ($H_2$), Zipf exponent, and word-boundary asymmetry compare to Linear B, other syllabaries, and structured null models?
- **Method:** Compute $H_1$, $H_2$, type-token ratio (TTR), Zipf slope, and word-initial vs. word-final entropy & Gini index (per `1509.09121v2`, `2010.14697v2`) on transliterated Linear A sign-groups. Compare against (a) character-shuffled within-word nulls, (b) first-order Markov surrogates, and (c) Linear B administrative tablets as a matched syllabic control (per `2608.02999v1`, `2610.34499v2`).

### Experiment 2: Computational Ventris-Grid & Distributional Sign Clustering
- **Research Question:** Do purely distributional contexts of Linear A syllabograms (without using Linear B phonetic labels) recover the vowel columns (`-a, -e, -i, -o, -u`) or consonant rows of the Linear B phonetic grid?
- **Method:** Build sign-level contextual feature vectors (positional frequencies: initial/medial/final; left/right PMI-weighted transition profiles). Perform clustering (hierarchical, spectral, k-means) in **raw/PCA feature space** (never relying solely on UMAP/t-SNE silhouettes, per `2607.00185v2`) and score cluster concordance against Linear B vowel and consonant classes using **Adjusted Rand Index (ARI)** and **Normalized Mutual Information (NMI)** with **1,000-trial permutation p-values**.

### Experiment 3: Unsupervised Morphological & Affixation Analysis
- **Research Question:** Does Linear A exhibit stronger prefixing or suffixing morphology, and do recurring affixes differ systematically between administrative (`HT`) and religious (libation) subcorpora?
- **Method:** Implement prefix/suffix frequency-drop (Harris successor/predecessor variety) and stem-alternation graph mining (identifying minimal pairs sharing $\ge 2$-sign stems, such as `A-`/`JA-`/`I-` prefix alternations and `-JA`/`-TE`/`-ME`/`-RE` suffix alternations). Test whether observed affix productivity significantly exceeds frequency-matched random-segmentation nulls.

### Experiment 4: Accounting Structure & Anchor-Based Distributional Semantics
- **Research Question:** Can we automatically discover new functional/administrative keywords (analogous to `KU-RO`, `PO-TO-KU-RO`, `KI-RO`) from tablet slot positions and numeral co-occurrence?
- **Method:** Model each tablet as a structured sequence of sign-groups, logograms, and numerals. Compute distributional similarity (cosine/PMI over slot contexts, per `0808.3616v3`) anchored on `KU-RO` and `KI-RO`, and verify arithmetic sum relationships on tablets with intact totals to flag candidate total/subtotal/deficit terms.

### Experiment 5: Genre/Provenance Confound Audit & Held-Out Sign Restoration
- **Research Question:** How strongly do sign distributions differ across findspots (`HT`, `KH`, `ZA`, `KN`, `PK`, `IO`) and document genres (administrative tablets vs. libation vessels), and how accurately can $n$-gram / smoothing models predict masked signs?
- **Method:** Perform a stratified provenance/genre audit controlling for sample size and missingness (per `2607.00185v2`). Train a smoothed $n$-gram Markov model (per `0901.3017v1`) with **grouped tablet-level cross-validation** (preventing intra-tablet leakage, per `2608.02999v1` & `2612.17262v1`) to measure top-$k$ masked-sign restoration accuracy as a quantitative benchmark for future neural restoration models (cf. `1910.06262v1`).

---

## 4. Retrieved arXiv Papers & Complete Citations

All 18 papers below were retrieved via the `literature-search-arxiv` skill (`scripts/search_arxiv.py`) and are archived in machine-readable format in [`docs/references.json`](references.json):

### Aegean & Neural Decipherment
1. **Luo, J., Cao, Y., & Barzilay, R. (2019).** *Neural Decipherment via Minimum-Cost Flow: from Ugaritic to Linear B.* ACL 2019. — https://arxiv.org/abs/1906.06718v1
2. **Luo, J., Hartmann, F., Santus, E., Cao, Y., & Barzilay, R. (2020).** *Deciphering Undersegmented Ancient Scripts Using Phonetic Prior.* — https://arxiv.org/abs/2010.11054v1
3. **Lerner, P. B. (2024).** *Determination of language families using deep learning.* — https://arxiv.org/abs/2409.02393v2

### Statistical, Entropy, Network & Distributional Methods
4. **Yadav, N., Joglekar, H., Rao, R. P. N., Vahia, M. N., Mahadevan, I., & Adhikari, R. (2009).** *Statistical analysis of the Indus script using $n$-grams.* PLoS ONE (DOI: `10.1371/journal.pone.0009506`). — https://arxiv.org/abs/0901.3017v1
5. **Sinha, S., Ashraf, M. I., Pan, R. K., & Wells, B. K. (2010).** *Network analysis of a corpus of undeciphered Indus civilization inscriptions indicates syntactic organization.* Computer Speech and Language, 25 (2011), 639–654 (DOI: `10.1016/j.csl.2010.05.007`). — https://arxiv.org/abs/1005.4997v1
6. **Ashraf, M. I., & Sinha, S. (2015).** *The "handedness" of language: Directional symmetry breaking of sign usage in words.* — https://arxiv.org/abs/1509.09121v2
7. **Rao, R. P. N. (2018).** *The Indus Script and Economics. A Role for Indus Seals and Tablets in Rationing and Administration of Labor.* — https://arxiv.org/abs/1812.00049v1
8. **Smith, R. D. (2008a).** *Investigation of the Zipf-plot of the extinct Meroitic language.* Glottometrics 15 (2007), 53–61. — https://arxiv.org/abs/0808.2904v1
9. **Smith, R. D. (2008b).** *Constructing word similarities in Meroitic as an aid to decipherment.* British Museum Studies in Ancient Egypt and Sudan, 12 (2009), 1–10. — https://arxiv.org/abs/0808.3616v3
10. **Lindemann, L., & Bowern, C. (2020).** *Character Entropy in Modern and Historical Texts: Comparison Metrics for an Undeciphered Manuscript.* — https://arxiv.org/abs/2010.14697v2

### Methodological Audits, Null Models & Epistemic Calibration
11. **Raghavendra, N. (2026).** *On the Non-Specificity of Statistical Measures Used in Script Decipherment.* — https://arxiv.org/abs/2608.02999v1
12. **Zhang, X., & Sheng, V. S. (2026).** *Can Statistics Tell Whether an Undeciphered Text Is Language? Calibrated Tests on the Voynich Manuscript.* — https://arxiv.org/abs/2610.34499v2
13. **Contreras, M. (2026).** *Structural Pattern Mining in Inka Khipus: An Audit of Clustering and Provenance Classification in the Open Khipu Repository.* — https://arxiv.org/abs/2607.00185v2
14. **Kummervold, P. E. (2026).** *Combinatorial grammar without lexical conservation in the Voynich codex.* — https://arxiv.org/abs/2612.17262v1

### Epigraphic Restoration, Cipher Solvers & Human-Workflow AI
15. **Assael, Y., Sommerschield, T., & Prag, J. (2019).** *Restoring ancient text using deep learning: a case study on Greek epigraphy.* EMNLP 2019. — https://arxiv.org/abs/1910.06262v1
16. **Aldarrab, N., & May, J. (2020).** *Can Sequence-to-Sequence Models Crack Substitution Ciphers?* — https://arxiv.org/abs/2012.15229v2
17. **Shih, Y.-F., Lin, Z.-L., & Hsieh, S.-K. (2025).** *Reasoning Over the Glyphs: Evaluation of LLM's Decipherment of Rare Scripts.* — https://arxiv.org/abs/2501.17785v1
18. **Liu, Y., Guan, H., Wang, P., Wang, X., Wan, J., et al. (2026).** *AlphaOracle: Oracle bone script decipherment via human-workflow-inspired deep learning.* The Innovation 7(11), 101462 (DOI: `10.1016/j.xinn.2026.101462`). — https://arxiv.org/abs/2607.17849v1
