"""Tests for positional sign profiles, morphological alternations, and lexical overlap."""

from __future__ import annotations

import math
from collections import Counter

from src.corpus import load_corpus
from src.morphology import (
    analyze_libation_formula_variants,
    compute_lexical_overlap,
    compute_positional_profiles,
    discover_morphological_alternations,
    gini_coefficient,
)


def test_gini_coefficient_properties() -> None:
    assert gini_coefficient({}) == 0.0
    assert gini_coefficient({"A": 5}) == 0.0
    assert math.isclose(gini_coefficient({"A": 5, "B": 5, "C": 5, "D": 5}), 0.0, abs_tol=1e-12)
    skewed = gini_coefficient({"A": 100, "B": 1, "C": 1, "D": 1})
    assert 0.5 < skewed < 1.0


def test_positional_frequency_conservation() -> None:
    corpus = load_corpus()
    pos = compute_positional_profiles(corpus, n_permutations=40, seed=42)

    actual_counts = Counter(corpus.all_syllabograms())
    profiles = pos["profiles"]
    assert set(profiles.keys()) == set(actual_counts.keys())

    # Exact conservation for every individual sign: initial + medial + final == total
    sum_init = 0
    sum_med = 0
    sum_fin = 0
    sum_tot = 0
    for sign, prof in profiles.items():
        assert prof["total"] == actual_counts[sign]
        assert prof["initial"] + prof["medial"] + prof["final"] == prof["total"], (
            f"Conservation violated for sign {sign}: {prof}"
        )
        assert 0 <= prof["singleton"] <= prof["initial"]
        assert math.isclose(
            prof["p_initial"] + prof["p_medial"] + prof["p_final"], 1.0, abs_tol=1e-4
        )
        sum_init += prof["initial"]
        sum_med += prof["medial"]
        sum_fin += prof["final"]
        sum_tot += prof["total"]

    # Exact conservation for corpus-wide totals
    totals = pos["totals"]
    assert totals["initial_occurrences"] == sum_init
    assert totals["medial_occurrences"] == sum_med
    assert totals["final_occurrences"] == sum_fin
    assert totals["total_occurrences"] == sum_tot == len(corpus.all_syllabograms())
    assert sum_init + sum_med + sum_fin == sum_tot

    # Pure vowel conservation and expected initial-position enrichment
    pv = pos["pure_vowel_positions"]
    assert pv["initial"] + pv["medial"] + pv["final"] == pv["total"]
    assert pv["p_initial"] > 0.5

    # Word-boundary asymmetry bounds
    asym = pos["word_boundary_asymmetry"]
    assert 0.0 <= asym["initial_gini"] < 1.0
    assert 0.0 <= asym["final_gini"] < 1.0
    assert 0.0 < asym["p_value_two_sided"] <= 1.0


def test_libation_formula_and_stem_affix_extraction() -> None:
    corpus = load_corpus()
    lib = analyze_libation_formula_variants(corpus)
    assert lib["num_libation_inscriptions"] >= 8

    slots = lib["slots"]
    # Verify canonical formula variants are extracted in their expected slots
    s1_forms = {v["form"] for v in slots["slot_1_opening"]["variants"]}
    assert "A-TA-I-*301-WA-JA" in s1_forms
    assert "A-TA-I-*301-WA-E" in s1_forms

    s3_forms = {v["form"] for v in slots["slot_3_theonym"]["variants"]}
    assert {"JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "JA-SA-SA-RA-MA-NA"}.issubset(s3_forms)

    s4_forms = {v["form"] for v in slots["slot_4_unakana"]["variants"]}
    assert "U-NA-KA-NA-SI" in s4_forms

    s5_forms = {v["form"] for v in slots["slot_5_ipinami"]["variants"]}
    assert {"I-PI-NA-MA", "I-PI-NA-MI-NA"}.issubset(s5_forms)

    s6_forms = {v["form"] for v in slots["slot_6_sirute"]["variants"]}
    assert "SI-RU-TE" in s6_forms

    # Verify morphological alternation discovery recovers known stems and prefix/suffix pairs
    morph = discover_morphological_alternations(corpus)
    suf_stems = {r["stem"]: r for r in morph["suffix_alternations"]}
    pref_stems = {r["stem"]: r for r in morph["prefix_alternations"]}

    assert "A-TA-I-*301-WA" in suf_stems
    assert set(suf_stems["A-TA-I-*301-WA"]["endings"]) == {"E", "JA"}

    assert "JA-SA-SA-RA" in suf_stems
    assert set(suf_stems["JA-SA-SA-RA"]["endings"]) == {"MA-NA", "ME"}

    assert "I-PI-NA" in suf_stems
    assert set(suf_stems["I-PI-NA"]["endings"]) == {"MA", "MI-NA"}

    assert "SA-SA-RA-ME" in pref_stems
    assert set(pref_stems["SA-SA-RA-ME"]["prefixes"]) == {"A", "JA"}

    assert "KU-RO" in pref_stems
    assert set(pref_stems["KU-RO"]["prefixes"]) == {"PO-TO", "∅"}


def test_cross_site_lexical_overlap_bounds() -> None:
    corpus = load_corpus()
    ov = compute_lexical_overlap(corpus)

    for key in ("ht_administrative_vs_libation", "all_accounting_vs_libation"):
        block = ov[key]
        wo = block["word_overlap"]
        assert 0.0 <= wo["jaccard"] <= 1.0
        assert 0.0 <= wo["overlap_coefficient"] <= 1.0
        assert wo["shared_count"] == len(wo["shared_words"])

        sim = block["sign_distribution_similarity"]
        assert 0.0 <= sim["cosine_similarity"] <= 1.0 + 1e-6
        assert 0.0 <= sim["js_divergence_bits"] <= 1.0 + 1e-6

    # KU-RO should be attested across multiple sites
    multi = {r["word"]: r for r in ov["multi_site_words"]}
    assert "KU-RO" in multi and multi["KU-RO"]["num_sites"] >= 2
