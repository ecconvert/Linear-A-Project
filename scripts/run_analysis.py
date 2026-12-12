#!/usr/bin/env python3
"""Run the complete Linear A computational analysis pipeline.

Generates:
  - results/metrics.json: Structured, reproducible JSON outputs for all analyses.
  - results/analysis_report.md: Publication-style Markdown report summarizing findings.

Usage:
  python3 scripts/run_analysis.py
  python3 scripts/run_analysis.py --permutations 500 --seed 42
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.analysis import (
    compute_corpus_summary,
    compute_distributional_analysis,
    compute_entropy_metrics,
    compute_sign_frequencies,
    verify_accounting_totals,
)
from src.corpus import load_corpus
from src.morphology import (
    compute_lexical_overlap,
    compute_positional_profiles,
    discover_morphological_alternations,
)


def run_pipeline(
    *,
    corpus_path: Path | None = None,
    signary_path: Path | None = None,
    n_permutations: int = 200,
    seed: int = 42,
    min_sign_count: int = 3,
    svd_dims: int = 8,
) -> dict[str, Any]:
    """Execute all statistical, distributional, accounting, and morphological analyses."""
    corpus = load_corpus(corpus_path=corpus_path, signary_path=signary_path)

    return {
        "parameters": {
            "n_permutations": n_permutations,
            "seed": seed,
            "min_sign_count": min_sign_count,
            "svd_dims": svd_dims,
        },
        "corpus_summary": compute_corpus_summary(corpus),
        "frequencies_and_zipf": compute_sign_frequencies(corpus),
        "information_theory": compute_entropy_metrics(
            corpus, n_permutations=n_permutations, seed=seed
        ),
        "distributional_analysis": compute_distributional_analysis(
            corpus,
            min_count=min_sign_count,
            svd_dims=svd_dims,
            n_permutations=n_permutations,
            seed=seed,
        ),
        "accounting_verification": verify_accounting_totals(corpus),
        "positional_profiles": compute_positional_profiles(
            corpus, n_permutations=n_permutations, seed=seed
        ),
        "morphology_and_alternations": discover_morphological_alternations(corpus),
        "lexical_overlap": compute_lexical_overlap(corpus),
    }


def _fmt_table(headers: list[str], rows: list[list[Any]]) -> str:
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for r in rows:
        lines.append("| " + " | ".join(str(cell) for cell in r) + " |")
    return "\n".join(lines)


def render_markdown_report(metrics: dict[str, Any]) -> str:
    """Render a publication-style Markdown report from the structured metrics dictionary."""
    params = metrics["parameters"]
    cs = metrics["corpus_summary"]
    lex = cs["lexical"]
    freq = metrics["frequencies_and_zipf"]
    it = metrics["information_theory"]
    dist = metrics["distributional_analysis"]
    acct = metrics["accounting_verification"]
    pos = metrics["positional_profiles"]
    morph = metrics["morphology_and_alternations"]
    ov = metrics["lexical_overlap"]

    syl_zipf = freq["syllabograms"]
    word_zipf = freq["words"]
    null_it = it["null_model_within_word_shuffle"]
    v_trans = it["cv_transitions"]["vowel_transitions"]
    c_trans = it["cv_transitions"]["consonant_transitions"]
    asym = pos["word_boundary_asymmetry"]
    ht_vs_lib = ov["ht_administrative_vs_libation"]
    ppmi_audit = dist["ventris_grid_audit"].get("ppmi_space", {})
    svd_audit = dist["ventris_grid_audit"].get("svd_space", {})

    lines: list[str] = []
    lines.append("# Computational & Statistical Analysis of Linear A")
    lines.append("")
    lines.append(
        "> **Methodological Note:** All phonetic readings follow standard GORILA / Linear B-cognate "
        "conventions (Godart & Olivier) as working hypotheses. Because the curated starter corpus "
        f"contains {cs['total_inscriptions']} canonical inscriptions ({lex['word_tokens']} word tokens, "
        f"{cs['syllabogram_tokens']} syllabogram tokens), all structural findings are calibrated "
        f"against within-word permutation null baselines (`n = {params['n_permutations']}`, "
        f"`seed = {params['seed']}`) and evaluated with explicit subcorpus controls."
    )
    lines.append("")

    # Executive Summary
    lines.append("## Executive Summary")
    lines.append("")
    lines.append(
        f"- **Corpus Scope:** {cs['total_inscriptions']} inscriptions across {cs['total_sites']} "
        f"archaeological sites and {cs['total_genres']} genres, totaling {cs['total_tokens']} tokens "
        f"({lex['word_tokens']} words / {lex['vocabulary_size']} unique, TTR = {lex['type_token_ratio']:.3f}, "
        f"hapax/vocab = {lex['hapax_to_vocab_ratio']:.3f}; {cs['syllabogram_tokens']} syllabograms / "
        f"{cs['unique_syllabograms']} unique)."
    )
    lines.append(
        f"- **Zipf's Law:** Syllabograms fit a power-law rank-frequency decay with exponent "
        f"$\\alpha = {syl_zipf['alpha']:.3f}$ ($R^2 = {syl_zipf['r_squared']:.3f}$); top 10 signs cover "
        f"{syl_zipf['top_10_coverage'] * 100:.1f}% of occurrences. Words fit $\\alpha = {word_zipf['alpha']:.3f}$ "
        f"($R^2 = {word_zipf['r_squared']:.3f}$)."
    )
    lines.append(
        f"- **Information Theory:** Unigram entropy $H(X) = {it['unigram_entropy_bits']:.3f}$ bits "
        f"(vs. $\\log_2 |V| = {it['max_entropy_bits']:.3f}$ bits), conditional bigram entropy "
        f"$H(X_t \\mid X_{{t-1}}) = {it['conditional_bigram_entropy_bits']:.3f}$ bits, and adjacent mutual "
        f"information $I(X_{{t-1}}; X_t) = {it['adjacent_mutual_information_bits']:.3f}$ bits "
        f"(within-word shuffle null: $z = {null_it['adjacent_mutual_information_bits']['z_score']:+.2f}$, "
        f"$p = {null_it['adjacent_mutual_information_bits']['p_value']:.4f}$)."
    )
    discrepancies = [e for e in acct["entries"] if e["status"] == "discrepancy"]
    disc_desc = "; ".join(
        f"`{e['inscription_id']}` (declared `{e['declared_raw']}` vs. sum `{e['computed_sum']:g}`, $\\Delta = {e['difference']:+g}$)"
        for e in discrepancies
    )
    lines.append(
        f"- **Accounting Verification:** {acct['consistent_count']}/{acct['total_entries_checked']} "
        f"({acct['consistency_rate'] * 100:.1f}%) `KU-RO` and `PO-TO-KU-RO` totals reconcile arithmetically "
        f"({acct['status_counts'].get('exact_match', 0)} exact, "
        f"{acct['status_counts'].get('subsection_match', 0)} subsection match on `HT 88`, "
        f"{len(discrepancies)} discrepancies: {disc_desc})."
    )
    lines.append(
        f"- **Morphology & Lexical Divide:** Pure vowel signs (`A, E, I, O, U`) occur word-initially "
        f"{pos['pure_vowel_positions']['p_initial'] * 100:.1f}% of the time. Word-initial entropy "
        f"({asym['initial_entropy_bits']:.3f} bits) is lower than word-final entropy "
        f"({asym['final_entropy_bits']:.3f} bits, $\\Delta H = {asym['entropy_diff_init_minus_final']:+.3f}$, "
        f"$p = {asym['p_value_two_sided']:.4f}$). Hagia Triada administrative vocabulary and peak-sanctuary "
        f"libation vocabulary share {ht_vs_lib['word_overlap']['shared_count']} word(s) "
        f"(Jaccard = {ht_vs_lib['word_overlap']['jaccard']:.4f}), despite high sign-inventory overlap "
        f"(cosine = {ht_vs_lib['sign_distribution_similarity']['cosine_similarity']:.3f})."
    )
    lines.append("")

    # Section 1: Corpus Summary
    lines.append("## 1. Corpus Summary Statistics")
    lines.append("")
    site_rows = [[site, cnt] for site, cnt in cs["inscriptions_by_site"].items()]
    genre_rows = [[g, cnt] for g, cnt in cs["inscriptions_by_genre"].items()]
    lines.append("### Inscriptions by Genre")
    lines.append("")
    lines.append(_fmt_table(["Genre", "Inscriptions"], genre_rows))
    lines.append("")
    lines.append("### Subcorpus Comparison (Accounting vs. Libation)")
    lines.append("")
    sub_rows = []
    for name, sd in cs["subcorpora"].items():
        sub_rows.append(
            [
                name,
                sd["inscriptions"],
                sd["word_tokens"],
                sd["vocabulary_size"],
                f"{sd['type_token_ratio']:.3f}",
                f"{sd['hapax_to_vocab_ratio']:.3f}",
                f"{sd['mean_word_length_signs']:.2f}",
                sd["unique_syllabograms"],
            ]
        )
    lines.append(
        _fmt_table(
            ["Subcorpus", "Inscriptions", "Words", "Vocab", "TTR", "Hapax/Vocab", "Mean Len", "Unique Signs"],
            sub_rows,
        )
    )
    lines.append("")
    lines.append("### Site Distribution")
    lines.append("")
    lines.append(_fmt_table(["Site Code", "Inscriptions"], site_rows))
    lines.append("")

    # Section 2: Sign Frequency & Zipf's Law
    lines.append("## 2. Sign Frequency & Zipf's Law Fit")
    lines.append("")
    zipf_rows = [
        [
            "Syllabograms",
            syl_zipf["num_types"],
            syl_zipf["total_tokens"],
            f"{syl_zipf['alpha']:.4f}",
            f"{syl_zipf['r_squared']:.4f}",
            f"{syl_zipf['top_10_coverage'] * 100:.1f}%",
        ],
        [
            "Words",
            word_zipf["num_types"],
            word_zipf["total_tokens"],
            f"{word_zipf['alpha']:.4f}",
            f"{word_zipf['r_squared']:.4f}",
            f"{word_zipf['top_10_coverage'] * 100:.1f}%",
        ],
        [
            "Logograms",
            freq["logograms"]["num_types"],
            freq["logograms"]["total_tokens"],
            f"{freq['logograms']['alpha']:.4f}",
            f"{freq['logograms']['r_squared']:.4f}",
            f"{freq['logograms']['top_10_coverage'] * 100:.1f}%",
        ],
    ]
    lines.append(
        _fmt_table(["Unit", "Types", "Tokens", "Zipf alpha", "R^2", "Top-10 Coverage"], zipf_rows)
    )
    lines.append("")
    top_syl_rows = [
        [r["rank"], f"`{r['item']}`", r["count"], f"{r['relative_frequency'] * 100:.2f}%", f"{r['cumulative_coverage'] * 100:.1f}%"]
        for r in syl_zipf["ranked_frequencies"][:15]
    ]
    lines.append("### Top 15 Syllabograms")
    lines.append("")
    lines.append(_fmt_table(["Rank", "Sign", "Count", "Rel. Freq", "Cumulative"], top_syl_rows))
    lines.append("")

    # Section 3: Information-Theoretic Metrics
    lines.append("## 3. Information-Theoretic & Phonotactic Structure")
    lines.append("")
    it_rows = [
        ["Max entropy $\\log_2(|V|)$", f"{it['max_entropy_bits']:.4f} bits", "—"],
        ["Unigram entropy $H(X)$", f"{it['unigram_entropy_bits']:.4f} bits", f"Redundancy = {it['unigram_redundancy']:.3f}"],
        [
            "Conditional bigram entropy $H(X_t \\mid X_{t-1})$",
            f"{it['conditional_bigram_entropy_bits']:.4f} bits",
            f"Null = {null_it['conditional_bigram_entropy_bits']['null_mean']:.4f} ± {null_it['conditional_bigram_entropy_bits']['null_std']:.4f} "
            f"(z = {null_it['conditional_bigram_entropy_bits']['z_score']:+.2f}, p = {null_it['conditional_bigram_entropy_bits']['p_value']:.4f})",
        ],
        [
            "Adjacent mutual information $I(X_{t-1}; X_t)$",
            f"{it['adjacent_mutual_information_bits']:.4f} bits",
            f"Null = {null_it['adjacent_mutual_information_bits']['null_mean']:.4f} ± {null_it['adjacent_mutual_information_bits']['null_std']:.4f} "
            f"(z = {null_it['adjacent_mutual_information_bits']['z_score']:+.2f}, p = {null_it['adjacent_mutual_information_bits']['p_value']:.4f})",
        ],
        [
            "Same-vowel continuation rate",
            f"{v_trans['same_vowel_continuation_rate']['observed'] * 100:.2f}%",
            f"Null = {v_trans['same_vowel_continuation_rate']['null_mean'] * 100:.2f}% "
            f"(z = {v_trans['same_vowel_continuation_rate']['z_score']:+.2f}, p = {v_trans['same_vowel_continuation_rate']['p_value']:.4f})",
        ],
        [
            "Same-consonant continuation rate",
            f"{c_trans['same_consonant_continuation_rate']['observed'] * 100:.2f}%",
            f"Null = {c_trans['same_consonant_continuation_rate']['null_mean'] * 100:.2f}% "
            f"(z = {c_trans['same_consonant_continuation_rate']['z_score']:+.2f}, p = {c_trans['same_consonant_continuation_rate']['p_value']:.4f})",
        ],
    ]
    lines.append(_fmt_table(["Metric", "Observed", "Null-Model Calibration / Notes"], it_rows))
    lines.append("")

    # Vowel transition matrix
    v_mat = v_trans["matrix"]
    vowels = list(v_mat.keys())
    if vowels:
        lines.append("### Adjacent Vowel Transition Matrix ($V_{t-1} \\to V_t$)")
        lines.append("")
        v_rows = [[f"**{v1}**"] + [v_mat[v1][v2] for v2 in vowels] for v1 in vowels]
        lines.append(_fmt_table(["$V_{t-1} \\backslash V_t$"] + vowels, v_rows))
        lines.append("")

    # Section 4: Distributional Sign-Context Analysis (Ventris Grid Audit)
    lines.append("## 4. Distributional Sign-Context Analysis (Ventris-Style Grid Audit)")
    lines.append("")
    lines.append(
        f"Built a left/right neighbor PPMI matrix over **{dist['num_signs']} syllabograms** "
        f"(occurring $\\ge {dist['min_count']}$ times) and **{dist['contexts_count']} positional contexts**, "
        f"followed by exact Jacobi SVD (top {len(dist['singular_values'])} components explain "
        f"**{dist['cumulative_explained_variance'] * 100:.1f}%** of variance)."
    )
    lines.append("")
    audit_rows = []
    for space_name, audit_dict in [("PPMI Space", ppmi_audit), (f"SVD-{svd_audit.get('dims', 0)} Space", svd_audit)]:
        for feat_name, key in [("Shared Vowel", "vowel_clustering"), ("Shared Consonant", "consonant_clustering")]:
            a = audit_dict.get(key, {})
            if a:
                audit_rows.append(
                    [
                        space_name,
                        feat_name,
                        a["labeled_signs"],
                        f"{a['within_mean_similarity']:.4f}",
                        f"{a['between_mean_similarity']:.4f}",
                        f"{a['difference']:+.4f}",
                        f"{a['z_score']:+.2f}",
                        f"{a['p_value']:.4f}",
                    ]
                )
    lines.append(
        _fmt_table(
            ["Space", "Phonetic Grouping", "Signs", "Within Cos", "Between Cos", "Diff", "z-score", "p-value"],
            audit_rows,
        )
    )
    lines.append("")
    pair_rows = [
        [
            f"`{p['sign_1']}` — `{p['sign_2']}`",
            f"{p['ppmi_cosine']:.3f}",
            f"{p['svd_cosine']:.3f}",
            "Yes" if p["shared_vowel"] else "No",
            "Yes" if p["shared_consonant"] else "No",
        ]
        for p in dist["top_similar_pairs"][:12]
    ]
    lines.append("### Top 12 Distributionally Similar Sign Pairs (PPMI Cosine)")
    lines.append("")
    lines.append(_fmt_table(["Sign Pair", "PPMI Cos", "SVD Cos", "Same Vowel", "Same Consonant"], pair_rows))
    lines.append("")

    # Section 5: Accounting Verification
    lines.append("## 5. Accounting Verification (`KU-RO` & `PO-TO-KU-RO`)")
    lines.append("")
    acct_rows = [
        [
            e["inscription_id"],
            e["site"],
            f"`{e['keyword']}`",
            e["declared_raw"] if e["declared_raw"] is not None else "—",
            f"{e['computed_sum']:g}",
            f"{e['difference']:+g}" if e["difference"] is not None else "—",
            e["status"],
        ]
        for e in acct["entries"]
    ]
    lines.append(
        _fmt_table(
            ["Tablet", "Site", "Keyword", "Declared", "Computed Sum", "Diff", "Status"],
            acct_rows,
        )
    )
    lines.append("")

    # Section 6: Positional Profiles & Morphology
    lines.append("## 6. Positional Profiles & Morphological Alternations")
    lines.append("")
    lines.append(
        f"- **Exact Conservation Check:** Initial ({pos['totals']['initial_occurrences']}) + "
        f"Medial ({pos['totals']['medial_occurrences']}) + Final ({pos['totals']['final_occurrences']}) = "
        f"**{pos['totals']['total_occurrences']}** total syllabogram occurrences."
    )
    lines.append(
        f"- **Pure Vowel Initial Bias:** Pure vowel signs (`A, E, I, O, U`) appear word-initially in "
        f"{pos['pure_vowel_positions']['initial']}/{pos['pure_vowel_positions']['total']} "
        f"({pos['pure_vowel_positions']['p_initial'] * 100:.1f}%) occurrences."
    )
    lines.append(
        f"- **Word-Boundary Asymmetry (multi-sign words, n = {asym['multi_sign_words']}):** "
        f"$H_{{\\text{{init}}}} = {asym['initial_entropy_bits']:.3f}$ bits (Gini = {asym['initial_gini']:.3f}) vs. "
        f"$H_{{\\text{{final}}}} = {asym['final_entropy_bits']:.3f}$ bits (Gini = {asym['final_gini']:.3f}), "
        f"$\\Delta H = {asym['entropy_diff_init_minus_final']:+.3f}$ bits "
        f"(permutation $z = {asym['z_score']:+.2f}$, two-sided $p = {asym['p_value_two_sided']:.4f}$)."
    )
    lines.append("")

    # Suffix and prefix alternations
    lines.append("### Discovered Suffix-Alternation Paradigms (Shared Stems)")
    lines.append("")
    suf_rows = [
        [f"`{r['stem']}-`", r["num_forms"], ", ".join(f"`-{e}`" for e in r["endings"]), ", ".join(f"`{f}`" for f in r["forms"])]
        for r in morph["suffix_alternations"][:12]
    ]
    lines.append(_fmt_table(["Shared Stem", "Forms", "Alternating Endings", "Attested Words"], suf_rows))
    lines.append("")

    lines.append("### Discovered Prefix-Alternation Paradigms")
    lines.append("")
    pref_rows = [
        [f"`-{r['stem']}`", r["num_forms"], ", ".join(f"`{p}-`" for p in r["prefixes"]), ", ".join(f"`{f}`" for f in r["forms"])]
        for r in morph["prefix_alternations"][:10]
    ]
    lines.append(_fmt_table(["Shared Final Stem", "Forms", "Alternating Prefixes", "Attested Words"], pref_rows))
    lines.append("")

    # Libation formula alignment
    lib = morph["libation_formula_alignment"]
    lines.append(f"### Libation Formula Structural Variants ({lib['num_libation_inscriptions']} Vessels)")
    lines.append("")
    slot_rows = []
    for slot_name, sdata in lib["slots"].items():
        var_str = "; ".join(f"`{v['form']}` ({v['count']})" for v in sdata["variants"])
        slot_rows.append([slot_name, sdata["num_variants"], sdata["total_attestations"], var_str])
    lines.append(_fmt_table(["Formula Slot", "Variants", "Attestations", "Forms (Count)"], slot_rows))
    lines.append("")

    # Section 7: Cross-Site Lexical Overlap
    lines.append("## 7. Cross-Site & Cross-Genre Lexical Overlap")
    lines.append("")
    ov_rows = [
        [
            "HT Administrative vs. Libation",
            ht_vs_lib["word_overlap"]["vocab_a_size"],
            ht_vs_lib["word_overlap"]["vocab_b_size"],
            ht_vs_lib["word_overlap"]["shared_count"],
            f"{ht_vs_lib['word_overlap']['jaccard']:.4f}",
            f"{ht_vs_lib['sign_distribution_similarity']['cosine_similarity']:.4f}",
            f"{ht_vs_lib['sign_distribution_similarity']['js_divergence_bits']:.4f}",
        ],
        [
            "All Accounting vs. Libation",
            ov["all_accounting_vs_libation"]["word_overlap"]["vocab_a_size"],
            ov["all_accounting_vs_libation"]["word_overlap"]["vocab_b_size"],
            ov["all_accounting_vs_libation"]["word_overlap"]["shared_count"],
            f"{ov['all_accounting_vs_libation']['word_overlap']['jaccard']:.4f}",
            f"{ov['all_accounting_vs_libation']['sign_distribution_similarity']['cosine_similarity']:.4f}",
            f"{ov['all_accounting_vs_libation']['sign_distribution_similarity']['js_divergence_bits']:.4f}",
        ],
    ]
    lines.append(
        _fmt_table(
            ["Comparison", "Vocab A", "Vocab B", "Shared Words", "Word Jaccard", "Sign Cosine", "Sign JSD (bits)"],
            ov_rows,
        )
    )
    lines.append("")
    if ov["multi_site_words"]:
        ms_rows = [
            [f"`{w['word']}`", w["num_sites"], ", ".join(w["sites"]), ", ".join(w["genres"])]
            for w in ov["multi_site_words"][:15]
        ]
        lines.append("### Top Multi-Site Attested Words")
        lines.append("")
        lines.append(_fmt_table(["Word", "Sites", "Site Codes", "Genres"], ms_rows))
        lines.append("")

    # Reproducibility
    lines.append("## 8. Reproducibility")
    lines.append("")
    lines.append("Regenerate `results/metrics.json` and `results/analysis_report.md` from the repository root:")
    lines.append("")
    lines.append("```bash")
    lines.append(
        f"python3 scripts/run_analysis.py --permutations {params['n_permutations']} --seed {params['seed']}"
    )
    lines.append("```")
    lines.append("")

    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the Linear A computational analysis pipeline.")
    parser.add_argument("--corpus", type=Path, default=None, help="Path to linear_a_corpus.json")
    parser.add_argument("--signary", type=Path, default=None, help="Path to signary.json")
    parser.add_argument(
        "--output-json",
        type=Path,
        default=REPO_ROOT / "results" / "metrics.json",
        help="Output path for structured metrics JSON",
    )
    parser.add_argument(
        "--output-report",
        type=Path,
        default=REPO_ROOT / "results" / "analysis_report.md",
        help="Output path for Markdown analysis report",
    )
    parser.add_argument(
        "--permutations",
        type=int,
        default=200,
        help="Number of permutations for null-model calibration",
    )
    parser.add_argument("--seed", type=int, default=42, help="Random seed for reproducibility")
    parser.add_argument(
        "--min-sign-count",
        type=int,
        default=3,
        help="Minimum sign frequency for PPMI/SVD distributional analysis",
    )
    parser.add_argument("--svd-dims", type=int, default=8, help="Number of SVD dimensions")
    args = parser.parse_args()

    metrics = run_pipeline(
        corpus_path=args.corpus,
        signary_path=args.signary,
        n_permutations=args.permutations,
        seed=args.seed,
        min_sign_count=args.min_sign_count,
        svd_dims=args.svd_dims,
    )

    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_report.parent.mkdir(parents=True, exist_ok=True)

    args.output_json.write_text(json.dumps(metrics, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    report_md = render_markdown_report(metrics)
    args.output_report.write_text(report_md, encoding="utf-8")

    print(f"Wrote structured metrics to {args.output_json}")
    print(f"Wrote Markdown report to {args.output_report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
