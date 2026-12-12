"""Tests for Linear A corpus integrity, signary consistency, and src/corpus.py API."""

from __future__ import annotations

import json
import re
from pathlib import Path

from src.corpus import (
    DEFAULT_CORPUS_PATH,
    DEFAULT_SIGNARY_PATH,
    LinearACorpus,
    Signary,
    load_corpus,
    load_signary,
)

VALID_TOKEN_TYPES = {"word", "logogram", "numeral", "fraction"}
VALID_SIGN_CATEGORIES = {"syllabogram", "logogram", "fraction", "numeral"}
VALID_VOWELS = {"a", "e", "i", "o", "u"}


def test_raw_json_files_are_valid_and_non_empty() -> None:
    corpus_payload = json.loads(DEFAULT_CORPUS_PATH.read_text(encoding="utf-8"))
    signary_payload = json.loads(DEFAULT_SIGNARY_PATH.read_text(encoding="utf-8"))

    assert isinstance(corpus_payload, dict)
    assert isinstance(signary_payload, dict)
    assert "inscriptions" in corpus_payload and len(corpus_payload["inscriptions"]) >= 30
    assert "signs" in signary_payload and len(signary_payload["signs"]) >= 50


def test_signary_consistency_and_cv_decomposition() -> None:
    signary = load_signary()
    assert isinstance(signary, Signary)
    assert len(signary.signs) == len(signary.by_id), "Duplicate sign IDs in signary"
    assert len(signary.signs) == len(signary.by_value), "Duplicate sign values in signary"

    for s in signary.signs:
        assert s.id.strip() == s.id and len(s.id) > 0
        assert s.value.strip() == s.value and len(s.value) > 0
        assert s.category in VALID_SIGN_CATEGORIES

        # Unicode codepoint / char consistency when present
        if s.unicode is not None:
            assert re.fullmatch(r"U\+[0-9A-F]{4,6}", s.unicode), f"Bad unicode format: {s.unicode}"
            expected_char = chr(int(s.unicode[2:], 16))
            assert s.char == expected_char, f"Char mismatch for {s.id}: {s.char!r} != {expected_char!r}"

        # CV decomposition validity
        if s.category == "syllabogram":
            if s.vowel is not None:
                assert s.vowel in VALID_VOWELS, f"Invalid vowel {s.vowel!r} for {s.id}"
            if s.consonant is not None:
                assert s.consonant.isalpha() and s.consonant.islower()
                assert s.vowel is not None, f"Consonant without vowel for {s.id}"
                assert s.is_cv and not s.is_pure_vowel
            elif s.vowel is not None:
                assert s.is_pure_vowel and not s.is_cv
            else:
                assert not s.is_cv and not s.is_pure_vowel
        else:
            assert s.consonant is None and s.vowel is None, f"Non-syllabogram has CV: {s.id}"
            assert not s.is_cv and not s.is_pure_vowel

        if s.category in ("fraction", "numeral"):
            assert s.numeric_value is not None and s.numeric_value > 0

    # Lookup by both value and ID
    assert signary.get_cv("KU") == ("k", "u")
    assert signary.get_cv("AB81") == ("k", "u")
    assert signary.get_cv("A") == (None, "a")
    assert signary.get_cv("*301") == (None, None)
    assert signary.get_cv("NONEXISTENT_SIGN") == (None, None)


def test_corpus_inscriptions_and_tokens_integrity() -> None:
    corpus = load_corpus()
    assert isinstance(corpus, LinearACorpus)
    assert len(corpus) >= 30

    seen_ids: set[str] = set()
    for ins in corpus.inscriptions:
        assert ins.id and ins.id not in seen_ids, f"Duplicate or empty inscription ID: {ins.id!r}"
        seen_ids.add(ins.id)
        assert ins.site and ins.site_name
        assert ins.document_type and ins.genre
        assert len(ins.lines) > 0, f"Inscription {ins.id} has no lines"

        tokens = ins.tokens()
        assert len(tokens) > 0, f"Inscription {ins.id} has no tokens"

        for tok in tokens:
            assert tok.type in VALID_TOKEN_TYPES, f"Unknown token type {tok.type!r} in {ins.id}"
            assert tok.text and tok.text.strip() == tok.text, f"Broken token text {tok.text!r} in {ins.id}"

            if tok.type == "word":
                assert len(tok.signs) > 0, f"Word token {tok.text!r} in {ins.id} has empty signs"
                assert "-".join(tok.signs) == tok.text, (
                    f"Word text {tok.text!r} does not match signs {tok.signs!r} in {ins.id}"
                )
                assert len(tok.ab_codes) == len(tok.signs), (
                    f"ab_codes length mismatch for {tok.text!r} in {ins.id}"
                )
                for sign_val, ab_code in zip(tok.signs, tok.ab_codes):
                    info = corpus.signary.get(sign_val)
                    assert info is not None, f"Sign {sign_val!r} in {ins.id} missing from signary"
                    assert info.category == "syllabogram", (
                        f"Sign {sign_val!r} in word {tok.text!r} ({ins.id}) is not a syllabogram"
                    )
                    assert info.id == ab_code, (
                        f"AB code mismatch for {sign_val!r} in {ins.id}: {ab_code!r} != {info.id!r}"
                    )
            elif tok.type == "logogram":
                info = corpus.signary.get(tok.text)
                assert info is not None and info.category == "logogram", (
                    f"Logogram {tok.text!r} in {ins.id} missing or wrong category in signary"
                )
            elif tok.type == "fraction":
                info = corpus.signary.get(tok.text)
                assert info is not None and info.category == "fraction", (
                    f"Fraction {tok.text!r} in {ins.id} missing or wrong category in signary"
                )
                assert tok.numeric_value is not None and 0 < tok.numeric_value < 1
            elif tok.type == "numeral":
                assert tok.numeric_value is not None and tok.numeric_value > 0


def test_corpus_filtering_and_accessors() -> None:
    corpus = load_corpus()
    assert "HT" in corpus.sites()
    assert "accounting" in corpus.genres()
    assert "libation" in corpus.genres()
    assert "tablet" in corpus.document_types()

    ht_acct = corpus.filter(site="HT", genre="accounting")
    assert len(ht_acct) >= 15
    assert all(ins.site == "HT" and ins.genre == "accounting" for ins in ht_acct)

    ht13 = corpus.get_inscription("HT 13")
    assert ht13 is not None
    assert "KU-RO" in ht13.words()
    assert corpus.get_inscription("DOES NOT EXIST") is None

    # Conservation of word syllabograms
    flat_syls = corpus.all_syllabograms()
    seq_syls = [s for seq in corpus.all_word_sign_sequences() for s in seq]
    assert flat_syls == seq_syls
    assert len(flat_syls) > 0
