"""Unit and integration tests for src/decipherment.py and scripts/run_decipherment.py."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from src.corpus import load_corpus
from src.decipherment import (
    decode_administrative_roles,
    decode_libation_grammar,
    evaluate_masked_sign_restoration,
    infer_undeciphered_signs,
    phonological_similarity,
    evaluate_language_family_affinities,
)

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_infer_undeciphered_signs_finds_301_and_314() -> None:
    corpus = load_corpus()
    res = infer_undeciphered_signs(corpus)
    assert res["n_undeciphered_attested"] >= 2
    by_sign = {item["sign"]: item for item in res["inferences"]}
    assert "*301" in by_sign
    assert "*314" in by_sign

    # *314 must detect the exact 1-to-1 minimal pair DU-*314-RE <-> DU-PU2-RE
    mp_314 = by_sign["*314"]["minimal_pair_substitutions"]
    assert any(m["type"] == "exact_1_to_1" and m["aligned_segment"] == "PU2" for m in mp_314)

    # Vowel posteriors must sum to ~1.0
    for item in res["inferences"]:
        post = item["bayesian_vowel_model"]["vowel_posteriors"]
        assert abs(sum(post.values()) - 1.0) < 1e-2


def test_decode_administrative_roles_anchors() -> None:
    corpus = load_corpus()
    res = decode_administrative_roles(corpus)
    by_word = {w["word"]: w for w in res["decoded_words"]}
    assert "KU-RO" in by_word
    assert "TOTAL_KEYWORD" in by_word["KU-RO"]["inferred_role"]
    assert "KI-RO" in by_word
    assert "DEFICIT_KEYWORD" in by_word["KI-RO"]["inferred_role"]
    assert "A-DU" in by_word
    assert "TABLET_HEADER" in by_word["A-DU"]["inferred_role"]


def test_decode_libation_grammar_six_slots() -> None:
    corpus = load_corpus()
    res = decode_libation_grammar(corpus)
    assert res["n_libation_inscriptions"] >= 10
    assert len(res["grammar_slots"]) == 6
    slot_map = {s["slot"]: s for s in res["grammar_slots"]}
    assert slot_map["SLOT_6_CLOSING_FORMULA"]["variants"].get("SI-RU-TE", 0) >= 8


def test_phonological_similarity_and_language_family_null() -> None:
    assert phonological_similarity("kuro", "kuro") == 1.0
    assert 0.0 <= phonological_similarity("kuro", "kullu") <= 1.0
    assert phonological_similarity("kuro", "kullu") > phonological_similarity("kuro", "atata")

    corpus = load_corpus()
    res = evaluate_language_family_affinities(corpus, n_permutations=100, seed=42)
    assert len(res["family_rankings"]) == 5
    for fam in res["family_rankings"]:
        assert 0.0 <= fam["observed_mean_similarity"] <= 1.0
        assert 0.0 < fam["p_value"] <= 1.0
    assert abs(
        res["typological_profile"]["a_i_u_combined_share"]
        + res["typological_profile"]["e_o_combined_share"]
        - 1.0
    ) < 1e-3


def test_masked_sign_restoration_beats_unigram_baseline() -> None:
    corpus = load_corpus()
    res = evaluate_masked_sign_restoration(corpus)
    assert res["n_masked_signs"] > 0
    assert 0.0 <= res["mrr"] <= 1.0
    assert res["accuracy"]["top_1"] > res["unigram_baseline"]["top_1"]
    assert res["accuracy"]["top_5"] > res["unigram_baseline"]["top_5"]
    assert res["accuracy"]["top_1"] <= res["accuracy"]["top_3"] <= res["accuracy"]["top_5"]


def test_run_decipherment_cli_reproducible(tmp_path: Path) -> None:
    proc = subprocess.run(
        [
            sys.executable,
            str(REPO_ROOT / "scripts" / "run_decipherment.py"),
            "--permutations",
            "500",
            "--seed",
            "42",
            "--output-dir",
            str(tmp_path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    assert "Wrote" in proc.stdout
    gen_json = json.loads((tmp_path / "decipherment.json").read_text(encoding="utf-8"))
    ref_json = json.loads((REPO_ROOT / "results" / "decipherment.json").read_text(encoding="utf-8"))
    assert gen_json == ref_json
