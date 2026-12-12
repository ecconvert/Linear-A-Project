"""Tests for mathematical correctness of statistical, distributional, and accounting analyses."""

from __future__ import annotations

import math

import pytest

from src.analysis import (
    _bigram_stats,
    check_tablet_accounting,
    compute_corpus_summary,
    compute_distributional_analysis,
    compute_entropy_metrics,
    compute_sign_frequencies,
    fit_zipf,
    shannon_entropy,
    verify_accounting_totals,
)
from src.corpus import Inscription, Line, Token, load_corpus


def _make_synthetic_tablet(inscription_id: str, token_specs: list[tuple[str, str, float | None]]) -> Inscription:
    """Helper to construct a synthetic tablet Inscription for accounting tests."""
    tokens = []
    for text, ttype, num_val in token_specs:
        signs = tuple(text.split("-")) if ttype == "word" else ()
        tokens.append(Token(text=text, type=ttype, signs=signs, ab_codes=(), numeric_value=num_val))
    return Inscription(
        id=inscription_id,
        site="SYN",
        site_name="Synthetic",
        document_type="tablet",
        genre="accounting",
        period="LM IB",
        reference="Synthetic test",
        raw_text=" ".join(t[0] for t in token_specs),
        lines=(Line(line_number="1", tokens=tuple(tokens)),),
    )


def test_shannon_entropy_and_bigram_bounds_synthetic() -> None:
    # Empty and single-symbol edge cases
    assert shannon_entropy({}) == 0.0
    assert shannon_entropy({"A": 10}) == 0.0

    # Uniform over 4 symbols => exactly 2.0 bits
    assert math.isclose(shannon_entropy({"A": 5, "B": 5, "C": 5, "D": 5}), 2.0, abs_tol=1e-12)

    # Deterministic cycle A->B->C->A has H(X_t | X_{t-1}) = 0
    det = _bigram_stats([["A", "B", "C", "A", "B", "C", "A"]])
    assert math.isclose(det["conditional_bigram_entropy_bits"], 0.0, abs_tol=1e-12)
    assert det["unigram_entropy_bits"] <= det["max_entropy_bits"] + 1e-12
    assert det["adjacent_mutual_information_bits"] > 0.0


def test_entropy_bounds_on_real_corpus() -> None:
    corpus = load_corpus()
    metrics = compute_entropy_metrics(corpus, n_permutations=40, seed=42)

    h_x = metrics["unigram_entropy_bits"]
    h_max = metrics["max_entropy_bits"]
    h_cond = metrics["conditional_bigram_entropy_bits"]
    h_left = metrics["bigram_left_entropy_bits"]
    h_right = metrics["bigram_right_entropy_bits"]
    h_joint = metrics["bigram_joint_entropy_bits"]
    mi = metrics["adjacent_mutual_information_bits"]

    # Fundamental information-theoretic inequalities: 0 <= H(X_t|X_{t-1}) <= H(X) <= log2(|V|)
    assert 0.0 <= h_cond <= h_x + 1e-6
    assert h_x <= h_max + 1e-6
    assert math.isclose(h_max, math.log2(len(set(corpus.all_syllabograms()))), abs_tol=1e-5)

    # Exact chain rule & MI identities (within 6-decimal rounding tolerance)
    assert math.isclose(h_joint - h_left, h_cond, abs_tol=1e-5)
    assert math.isclose(h_left + h_right - h_joint, mi, abs_tol=1e-5)
    assert mi >= 0.0

    # Null model p-values bounded in (0, 1]
    null_m = metrics["null_model_within_word_shuffle"]
    for key in ("conditional_bigram_entropy_bits", "adjacent_mutual_information_bits"):
        assert 0.0 < null_m[key]["p_value"] <= 1.0

    # Vowel transition matrix totals match reported total_pairs
    vt = metrics["cv_transitions"]["vowel_transitions"]
    mat_sum = sum(cnt for row in vt["matrix"].values() for cnt in row.values())
    assert mat_sum == vt["total_pairs"]
    assert 0.0 <= vt["same_vowel_continuation_rate"]["observed"] <= 1.0


def test_zipf_and_frequency_sums() -> None:
    # Exact synthetic power law f(r) = 1000 / r => alpha = 1.0, R^2 = 1.0
    synth_counts = {f"S{r}": int(round(1000 / r)) for r in range(1, 21)}
    synth_fit = fit_zipf(synth_counts)
    assert math.isclose(synth_fit["alpha"], 1.0, abs_tol=0.02)
    assert synth_fit["r_squared"] > 0.999

    # Real corpus frequency conservation
    corpus = load_corpus()
    freqs = compute_sign_frequencies(corpus)
    summary = compute_corpus_summary(corpus)

    assert freqs["syllabograms"]["total_tokens"] == summary["syllabogram_tokens"]
    assert freqs["words"]["total_tokens"] == summary["lexical"]["word_tokens"]
    assert freqs["logograms"]["total_tokens"] == summary["logogram_tokens"]

    for unit in ("syllabograms", "words", "logograms"):
        data = freqs[unit]
        table = data["ranked_frequencies"]
        assert len(table) == data["num_types"]
        assert sum(r["count"] for r in table) == data["total_tokens"]
        assert math.isclose(sum(r["relative_frequency"] for r in table), 1.0, abs_tol=1e-3)
        assert math.isclose(table[-1]["cumulative_coverage"], 1.0, abs_tol=1e-5)
        counts = [r["count"] for r in table]
        assert counts == sorted(counts, reverse=True)
        assert data["alpha"] > 0.0
        assert 0.0 <= data["r_squared"] <= 1.0


def test_ppmi_and_svd_similarity_matrix_properties() -> None:
    corpus = load_corpus()
    dist = compute_distributional_analysis(corpus, min_count=3, svd_dims=8, n_permutations=40, seed=42)

    n = dist["num_signs"]
    assert n == len(dist["signs"]) and n >= 10
    assert dist["contexts_count"] > 0

    # Singular values non-negative and descending; explained variance <= 1
    svs = dist["singular_values"]
    assert len(svs) == min(8, n)
    assert all(sv >= 0.0 for sv in svs)
    assert svs == sorted(svs, reverse=True)
    assert 0.0 <= dist["cumulative_explained_variance"] <= 1.0 + 1e-5

    for mat_name, min_val in (("ppmi_cosine_matrix", 0.0), ("svd_cosine_matrix", -1.0)):
        mat = dist[mat_name]
        assert len(mat) == n
        for i in range(n):
            assert len(mat[i]) == n
            assert mat[i][i] in (0.0, 1.0)
            for j in range(n):
                assert min_val - 1e-6 <= mat[i][j] <= 1.0 + 1e-6
                assert math.isclose(mat[i][j], mat[j][i], abs_tol=1e-6), f"{mat_name} not symmetric at ({i},{j})"

    # Ventris audit p-values in (0, 1]
    for space in ("ppmi_space", "svd_space"):
        for feat in ("vowel_clustering", "consonant_clustering"):
            audit = dist["ventris_grid_audit"][space][feat]
            assert 0.0 < audit["p_value"] <= 1.0
            assert audit["within_pairs"] > 0 and audit["between_pairs"] > 0


def test_ku_ro_accounting_on_synthetic_tablets() -> None:
    # 1. Exact integer + fraction match: 10 + 5 J (5.5) = 15.5
    t_exact = _make_synthetic_tablet(
        "SYN 1",
        [
            ("DA-MA", "word", None),
            ("10", "numeral", 10.0),
            ("KA-PA", "word", None),
            ("5", "numeral", 5.0),
            ("J", "fraction", 0.5),
            ("KU-RO", "word", None),
            ("15", "numeral", 15.0),
            ("J", "fraction", 0.5),
        ],
    )
    res_exact = check_tablet_accounting(t_exact)
    assert len(res_exact) == 1
    assert res_exact[0]["status"] == "exact_match"
    assert res_exact[0]["computed_sum"] == 15.5
    assert res_exact[0]["declared_total"] == 15.5
    assert res_exact[0]["difference"] == 0.0

    # 2. Discrepancy: 10 + 20 = 30, declared 29 => diff = -1
    t_disc = _make_synthetic_tablet(
        "SYN 2",
        [
            ("A-DU", "word", None),
            ("10", "numeral", 10.0),
            ("SA-RU", "word", None),
            ("20", "numeral", 20.0),
            ("KU-RO", "word", None),
            ("29", "numeral", 29.0),
        ],
    )
    res_disc = check_tablet_accounting(t_disc)
    assert res_disc[0]["status"] == "discrepancy"
    assert res_disc[0]["difference"] == -1.0

    # 3. KI-RO subsection match: header 20, then KI-RO 2 + 4 = 6, KU-RO 6
    t_sub = _make_synthetic_tablet(
        "SYN 3",
        [
            ("A-DU", "word", None),
            ("20", "numeral", 20.0),
            ("KI-RO", "word", None),
            ("KA-PA", "word", None),
            ("2", "numeral", 2.0),
            ("SA-RU", "word", None),
            ("4", "numeral", 4.0),
            ("KU-RO", "word", None),
            ("6", "numeral", 6.0),
        ],
    )
    res_sub = check_tablet_accounting(t_sub)
    assert res_sub[0]["status"] == "subsection_match"
    assert res_sub[0]["difference"] == 0.0

    # 4. Cross-face PO-TO-KU-RO grand total: companion face 31 + local KU-RO 65 = 96
    t_grand = _make_synthetic_tablet(
        "SYN 4b",
        [
            ("DA-MA", "word", None),
            ("40", "numeral", 40.0),
            ("SA-RU", "word", None),
            ("25", "numeral", 25.0),
            ("KU-RO", "word", None),
            ("65", "numeral", 65.0),
            ("PO-TO-KU-RO", "word", None),
            ("96", "numeral", 96.0),
        ],
    )
    res_grand = check_tablet_accounting(t_grand, companion_ku_ro_totals={"SYN 4a": 31.0})
    assert len(res_grand) == 2
    assert res_grand[0]["keyword"] == "KU-RO" and res_grand[0]["status"] == "exact_match"
    assert res_grand[1]["keyword"] == "PO-TO-KU-RO" and res_grand[1]["status"] == "exact_match"
    assert res_grand[1]["computed_sum"] == 96.0

    # 5. Missing numeral after KU-RO
    t_missing = _make_synthetic_tablet("SYN 5", [("10", "numeral", 10.0), ("KU-RO", "word", None)])
    res_missing = check_tablet_accounting(t_missing)
    assert res_missing[0]["status"] == "missing_total"
    assert res_missing[0]["declared_total"] is None


def test_ku_ro_accounting_on_real_corpus() -> None:
    corpus = load_corpus()
    acct = verify_accounting_totals(corpus)

    assert acct["total_entries_checked"] >= 20
    assert acct["po_to_ku_ro_count"] >= 1
    assert 0.8 <= acct["consistency_rate"] <= 1.0

    by_key = {(e["inscription_id"], e["keyword"]): e for e in acct["entries"]}

    # Classic HT 13 0.5 scribal discrepancy (130.5 vs 131.0)
    ht13 = by_key[("HT 13", "KU-RO")]
    assert ht13["status"] == "discrepancy"
    assert ht13["declared_total"] == 130.5
    assert ht13["computed_sum"] == 131.0
    assert ht13["difference"] == -0.5

    # HT 88 KI-RO subsection match
    assert by_key[("HT 88", "KU-RO")]["status"] == "subsection_match"

    # HT 122b PO-TO-KU-RO grand total = 31 + 65 = 96
    ht122_grand = by_key[("HT 122b", "PO-TO-KU-RO")]
    assert ht122_grand["status"] == "exact_match"
    assert ht122_grand["declared_total"] == 96.0
    assert ht122_grand["computed_sum"] == 96.0
