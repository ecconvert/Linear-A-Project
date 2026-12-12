#!/usr/bin/env python3
"""Run computational decipherment & hypothesis-testing experiments on Linear A.

Generates:
  - results/decipherment.json
  - results/decipherment_report.md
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

from src.corpus import load_corpus
from src.decipherment import run_all_decipherment_analyses


def _render_markdown_report(res: dict[str, Any]) -> str:
    lines: list[str] = []
    lines.append("# Linear A Computational Decipherment & Hypothesis-Testing Report")
    lines.append("")
    lines.append(
        "> **Epistemic Guardrail:** Linear A remains an **undeciphered script**. "
        "This report separates **internally verifiable structural facts** (minimal pairs, "
        "syntactic slots, arithmetic anchors, cross-validated restoration) from "
        "**falsifiable hypotheses** (undeciphered sign values, grammatical glosses, and "
        "language-family affinity tests calibrated against permutation nulls)."
    )
    lines.append("")

    # 1. Undeciphered Signs
    undec = res["undeciphered_signs"]
    lines.append("## 1. Decoding Undeciphered Linear A Signs (`*301`, `*314`, `*118`)")
    lines.append("")
    lines.append(
        f"Analyzed **{undec['n_undeciphered_attested']}** undeciphered syllabograms attested in the corpus "
        "using (a) direct minimal-pair / frame substitution, (b) PPMI distributional neighbor matching, "
        "and (c) Bayesian vowel-transition likelihoods."
    )
    lines.append("")
    for item in undec["inferences"]:
        lines.append(f"### `{item['sign']}` (`{item['id']}`) — {item['corpus_count']} occurrence(s)")
        lines.append(f"- **Attested words:** {', '.join(f'`{w}`' for w in item['attested_words'])}")
        if item["minimal_pair_substitutions"]:
            lines.append("- **Direct Minimal-Pair / Frame Substitutions:**")
            for mp in item["minimal_pair_substitutions"]:
                if mp["type"] == "exact_1_to_1":
                    lines.append(
                        f"  - Exact 1-to-1 substitution: `{mp['target_word']}` ↔ `{mp['parallel_word']}` "
                        f"⇒ **`{item['sign']}` aligns directly with `{mp['aligned_segment']}`**"
                    )
                else:
                    lines.append(
                        f"  - Shared frame (`{mp['shared_prefix']}- ... -{mp['shared_suffix']}`): "
                        f"`{mp['target_word']}` ↔ `{mp['parallel_word']}` "
                        f"⇒ `{mp['target_segment']}` corresponds to `{mp['aligned_segment']}`"
                    )
        top_nbs = item["top_distributional_neighbors"][:4]
        if top_nbs:
            nb_str = ", ".join(
                f"`{nb['sign']}` (cos={nb['cosine_similarity']:.3f}, CV={nb['consonant'] or '∅'}{nb['vowel'] or ''})"
                for nb in top_nbs
            )
            lines.append(f"- **Top Distributional Neighbors (PPMI):** {nb_str}")
        vb = item["bayesian_vowel_model"]
        post_str = ", ".join(f"`-{v}`: {p*100:.1f}%" for v, p in sorted(vb["vowel_posteriors"].items(), key=lambda kv: -kv[1]))
        lines.append(
            f"- **Bayesian Vowel-Transition Posterior:** predicted **`-{vb['predicted_vowel']}`** ({post_str})"
        )
        lines.append("")

    # 2. Administrative Roles
    admin = res["administrative_roles"]
    lines.append("## 2. Anchor-Based Administrative Role Decoding")
    lines.append("")
    lines.append(
        f"Profiled **{admin['n_words_analyzed']}** recurring accounting words (frequency ≥ 2 across "
        f"{admin['n_accounting_inscriptions']} tablets) by syntactic slot vectors anchored on "
        "`KU-RO` ('total'), `KI-RO` ('deficit'), and `PA-I-TO` (Phaistos)."
    )
    lines.append("")
    lines.append("| Word | Freq | Sites | Inferred Functional Role | Conf. | Sim(`KU-RO`) | Primary Evidence |")
    lines.append("| --- | ---: | --- | --- | ---: | ---: | --- |")
    for item in admin["decoded_words"][:20]:
        ev = "; ".join(item["evidence"])
        lines.append(
            f"| `{item['word']}` | {item['count']} | {', '.join(item['sites'])} | "
            f"{item['inferred_role']} | {item['confidence']:.2f} | "
            f"{item['anchor_similarities']['KU-RO']:.3f} | {ev} |"
        )
    lines.append("")

    # 3. Libation Formula Grammar
    lib = res["libation_grammar"]
    lines.append("## 3. Structural & Paradigmatic Decoding of the Minoan Libation Formula")
    lines.append("")
    lines.append(
        f"Aligned **{lib['n_libation_inscriptions']}** libation inscriptions into 6 canonical syntactic slots:"
    )
    lines.append("")
    lines.append("| Slot | Occ. | Attested Variants | Internal Structural Evidence | Hypothetical Gloss |")
    lines.append("| --- | ---: | --- | --- | --- |")
    for sl in lib["grammar_slots"]:
        var_str = ", ".join(f"`{k}` ({v})" for k, v in list(sl["variants"].items())[:4])
        lines.append(
            f"| `{sl['slot']}` | {sl['total_occurrences']} | {var_str} | "
            f"{sl['internal_structural_evidence']} | {sl['hypothetical_gloss']} |"
        )
    lines.append("")
    lines.append("### Key Paradigmatic Alternations")
    for p in lib["paradigmatic_alternations"]:
        lines.append(f"- **{p['phenomenon']}:** {', '.join(f'`{e}`' for e in p['examples'])} — {p['structural_note']}")
    lines.append("")

    # 4. Language Family Affinity Test
    lf = res["language_family_test"]
    lines.append("## 4. Permutation-Calibrated Language-Family Affinity Test")
    lines.append("")
    lines.append(
        f"Tested **5 major candidate language families** against **{lf['n_anchors']}** Linear A semantic anchors "
        f"using articulatory feature-weighted phonetic alignment calibrated with **{lf['n_permutations']}** "
        f"meaning-swap permutation nulls (seed `{lf['seed']}`)."
    )
    lines.append("")
    lines.append("| Candidate Family | Mean Sim | High-Conf Sim (`KU-RO`/`PO-TO-KU-RO`/`KI-RO`) | Null Mean ± SD | z-score | Empirical p-value | Pass p < 0.05? |")
    lines.append("| --- | ---: | ---: | ---: | ---: | ---: | :---: |")
    for fam in lf["family_rankings"]:
        flag = "YES" if fam["significant_at_0_05"] else "no"
        lines.append(
            f"| {fam['family']} | {fam['observed_mean_similarity']:.4f} | "
            f"{fam['high_confidence_anchor_similarity']:.4f} | "
            f"{fam['null_mean']:.4f} ± {fam['null_std']:.4f} | "
            f"{fam['z_score']:+.2f} | {fam['p_value']:.4f} | {flag} |"
        )
    lines.append("")
    tp = lf["typological_profile"]
    v_str = ", ".join(f"`{v}`={s*100:.1f}%" for v, s in tp["vowel_shares"].items())
    lines.append(
        f"- **Typological Vowel Profile:** {v_str} (`a/i/u` = **{tp['a_i_u_combined_share']*100:.1f}%**, "
        f"`e/o` = **{tp['e_o_combined_share']*100:.1f}%**). {tp['note']}"
    )
    lines.append("")
    lines.append("### Strongest Individual Anchor Alignments (Top Ranked Family)")
    if lf["family_rankings"]:
        top_fam = lf["family_rankings"][0]
        lines.append(f"Top-ranked by z-score: **{top_fam['family']}** ($z = {top_fam['z_score']:+.2f}$, $p = {top_fam['p_value']:.4f}$)")
        lines.append("")
        lines.append("| Concept | Linear A | Candidate Form | Phonetic Sim | Anchor Tier |")
        lines.append("| --- | --- | --- | ---: | --- |")
        for pair in top_fam["pair_alignments"]:
            lines.append(
                f"| `{pair['concept']}` | `{pair['linear_a']}` (`{pair['linear_a_phon']}`) | "
                f"`{pair['candidate_form']}` | {pair['similarity']:.4f} | {pair['anchor_tier']} |"
            )
    lines.append("")

    # 5. Masked-Sign Restoration Benchmark
    mr = res["masked_sign_restoration"]
    lines.append("## 5. Tablet-Grouped Cross-Validated Masked-Sign Restoration")
    lines.append("")
    lines.append(
        f"Evaluated leave-one-inscription-out restoration across **{mr['n_inscriptions_cv']}** inscriptions "
        f"(**{mr['n_masked_signs']}** masked sign positions, vocabulary size `{mr['vocab_size']}`):"
    )
    lines.append("")
    lines.append("| Metric | Bidirectional Bigram + Position | Unigram Frequency Baseline | Gain |")
    lines.append("| --- | ---: | ---: | ---: |")
    for k in (1, 3, 5):
        key = f"top_{k}"
        acc = mr["accuracy"][key]
        base = mr["unigram_baseline"][key]
        lines.append(f"| Top-{k} Accuracy | {acc*100:.2f}% | {base*100:.2f}% | +{(acc - base)*100:.2f} pp |")
    lines.append(f"| Mean Reciprocal Rank (MRR) | {mr['mrr']:.4f} | — | — |")
    lines.append("")
    lines.append("### Restoration Accuracy by Genre")
    lines.append("| Genre | Masked Signs | Top-1 Acc | Top-5 Acc |")
    lines.append("| --- | ---: | ---: | ---: |")
    for g, stats in mr["by_genre"].items():
        lines.append(f"| `{g}` | {stats['n_signs']} | {stats['top1_acc']*100:.1f}% | {stats['top5_acc']*100:.1f}% |")
    lines.append("")

    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run computational Linear A decipherment experiments.")
    parser.add_argument("--permutations", type=int, default=500, help="Permutation trials for language-family null test.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for reproducibility.")
    parser.add_argument("--output-dir", type=Path, default=REPO_ROOT / "results", help="Output directory.")
    args = parser.parse_args()

    corpus = load_corpus()
    results = run_all_decipherment_analyses(
        corpus, n_permutations=args.permutations, seed=args.seed
    )

    args.output_dir.mkdir(parents=True, exist_ok=True)
    json_path = args.output_dir / "decipherment.json"
    md_path = args.output_dir / "decipherment_report.md"

    json_path.write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    md_path.write_text(_render_markdown_report(results), encoding="utf-8")

    print(f"Wrote {json_path}")
    print(f"Wrote {md_path}")


if __name__ == "__main__":
    main()
