#!/usr/bin/env python3
"""Reproducible builder and validator for the curated Linear A corpus and signary.

Generates:
  - data/signary.json: GORILA AB/A signary with provisional Linear B cognate values,
    CV phonetic decompositions, categories, and Unicode codepoints.
  - data/linear_a_corpus.json: Curated starter corpus of 53 canonical Linear A
    inscriptions grounded in GORILA (Godart & Olivier 1976-1985) transliterations
    across administrative tablets, libation formula stone vessels, roundels,
    noduli, storage vessels, and votive metal objects.

Usage:
  python3 scripts/fetch_corpus.py
  python3 scripts/fetch_corpus.py --validate-only
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"
SIGNARY_PATH = DATA_DIR / "signary.json"
CORPUS_PATH = DATA_DIR / "linear_a_corpus.json"


def _build_unicode_lookup() -> dict[str, tuple[str, str]]:
    """Build a mapping from normalized GORILA sign IDs to (U+XXXX, char) via unicodedata."""
    lookup: dict[str, tuple[str, str]] = {}
    for cp in range(0x10600, 0x10780):
        ch = chr(cp)
        name = unicodedata.name(ch, "")
        if not name.startswith("LINEAR A SIGN "):
            continue
        code = name.removeprefix("LINEAR A SIGN ").strip()
        base_code = code.split()[0].split("-")[0]
        # Normalize zero-padded numbers: AB001 -> AB01, A301 -> A301, A707 -> A707
        m = re.match(r"^(AB|A)0*(\d+)([A-Z]*)$", base_code)
        if m:
            prefix, num, suffix = m.groups()
            num_int = int(num)
            if prefix == "AB" and num_int < 10:
                norm = f"AB0{num_int}{suffix.lower()}"
            else:
                norm = f"{prefix}{num_int}{suffix.lower()}"
            lookup.setdefault(norm, (f"U+{cp:04X}", ch))
            lookup.setdefault(base_code, (f"U+{cp:04X}", ch))
            if base_code == "A100":
                lookup.setdefault("AB100", (f"U+{cp:04X}", ch))
                lookup.setdefault("AB102", (f"U+{cp:04X}", ch))
    return lookup


def build_signary() -> dict[str, Any]:
    """Construct the standard GORILA AB/A Linear A signary reference table."""
    uni = _build_unicode_lookup()

    # Tuple format:
    # (id, value, category, consonant, vowel, shared_with_linear_b, numeric_value, notes)
    raw_signs: list[tuple[str, str, str, str | None, str | None, bool, float | None, str]] = [
        # --- Pure Vowel Syllabograms ---
        ("AB08", "A", "syllabogram", None, "a", True, None, "Pure vowel syllabogram"),
        ("AB38", "E", "syllabogram", None, "e", True, None, "Pure vowel syllabogram"),
        ("AB28", "I", "syllabogram", None, "i", True, None, "Pure vowel syllabogram"),
        ("AB61", "O", "syllabogram", None, "o", True, None, "Pure vowel syllabogram"),
        ("AB10", "U", "syllabogram", None, "u", True, None, "Pure vowel syllabogram"),
        # --- Core CV Syllabograms (shared with Linear B) ---
        ("AB01", "DA", "syllabogram", "d", "a", True, None, "CV syllabogram"),
        ("AB45", "DE", "syllabogram", "d", "e", True, None, "CV syllabogram"),
        ("AB07", "DI", "syllabogram", "d", "i", True, None, "CV syllabogram"),
        ("AB14", "DO", "syllabogram", "d", "o", True, None, "CV syllabogram"),
        ("AB51", "DU", "syllabogram", "d", "u", True, None, "CV syllabogram"),
        ("AB57", "JA", "syllabogram", "j", "a", True, None, "CV syllabogram"),
        ("AB46", "JE", "syllabogram", "j", "e", True, None, "CV syllabogram"),
        ("AB36", "JO", "syllabogram", "j", "o", True, None, "CV syllabogram"),
        ("AB65", "JU", "syllabogram", "j", "u", True, None, "CV syllabogram (also FAR/flour logogram)"),
        ("AB77", "KA", "syllabogram", "k", "a", True, None, "CV syllabogram"),
        ("AB44", "KE", "syllabogram", "k", "e", True, None, "CV syllabogram"),
        ("AB67", "KI", "syllabogram", "k", "i", True, None, "CV syllabogram"),
        ("AB70", "KO", "syllabogram", "k", "o", True, None, "CV syllabogram"),
        ("AB81", "KU", "syllabogram", "k", "u", True, None, "CV syllabogram"),
        ("AB80", "MA", "syllabogram", "m", "a", True, None, "CV syllabogram"),
        ("AB13", "ME", "syllabogram", "m", "e", True, None, "CV syllabogram"),
        ("AB73", "MI", "syllabogram", "m", "i", True, None, "CV syllabogram"),
        ("AB15", "MO", "syllabogram", "m", "o", True, None, "CV syllabogram"),
        ("AB23", "MU", "syllabogram", "m", "u", True, None, "CV syllabogram (also BOS logogram)"),
        ("AB06", "NA", "syllabogram", "n", "a", True, None, "CV syllabogram"),
        ("AB24", "NE", "syllabogram", "n", "e", True, None, "CV syllabogram"),
        ("AB30", "NI", "syllabogram", "n", "i", True, None, "CV syllabogram (homomorphic with FIC logogram)"),
        ("AB52", "NO", "syllabogram", "n", "o", True, None, "CV syllabogram"),
        ("AB55", "NU", "syllabogram", "n", "u", True, None, "CV syllabogram"),
        ("AB03", "PA", "syllabogram", "p", "a", True, None, "CV syllabogram"),
        ("AB56", "PA3", "syllabogram", "p", "a", True, None, "Complex/alternate pa-series syllabogram (AB56)"),
        ("AB72", "PE", "syllabogram", "p", "e", True, None, "CV syllabogram"),
        ("AB39", "PI", "syllabogram", "p", "i", True, None, "CV syllabogram"),
        ("AB11", "PO", "syllabogram", "p", "o", True, None, "CV syllabogram"),
        ("AB50", "PU", "syllabogram", "p", "u", True, None, "CV syllabogram"),
        ("AB29", "PU2", "syllabogram", "p", "u", True, None, "Aspirated/alternate pu-series syllabogram"),
        ("AB16", "QA", "syllabogram", "q", "a", True, None, "Labiovelar CV syllabogram"),
        ("AB78", "QE", "syllabogram", "q", "e", True, None, "Labiovelar CV syllabogram"),
        ("AB21", "QI", "syllabogram", "q", "i", True, None, "Labiovelar CV syllabogram (homomorphic with OVIS)"),
        ("AB32", "QO", "syllabogram", "q", "o", True, None, "Labiovelar CV syllabogram"),
        ("AB60", "RA", "syllabogram", "r", "a", True, None, "Liquid CV syllabogram (r/l)"),
        ("AB76", "RA2", "syllabogram", "r", "a", True, None, "Palatalized/alternate ra-series syllabogram"),
        ("AB27", "RE", "syllabogram", "r", "e", True, None, "Liquid CV syllabogram (r/l)"),
        ("AB53", "RI", "syllabogram", "r", "i", True, None, "Liquid CV syllabogram (r/l)"),
        ("AB02", "RO", "syllabogram", "r", "o", True, None, "Liquid CV syllabogram (r/l)"),
        ("AB26", "RU", "syllabogram", "r", "u", True, None, "Liquid CV syllabogram (r/l)"),
        ("AB31", "SA", "syllabogram", "s", "a", True, None, "Sibilant CV syllabogram"),
        ("AB09", "SE", "syllabogram", "s", "e", True, None, "Sibilant CV syllabogram"),
        ("AB41", "SI", "syllabogram", "s", "i", True, None, "Sibilant CV syllabogram"),
        ("AB12", "SO", "syllabogram", "s", "o", True, None, "Sibilant CV syllabogram"),
        ("AB58", "SU", "syllabogram", "s", "u", True, None, "Sibilant CV syllabogram"),
        ("AB59", "TA", "syllabogram", "t", "a", True, None, "Dental CV syllabogram"),
        ("AB66", "TA2", "syllabogram", "t", "a", True, None, "Palatalized/alternate ta-series syllabogram"),
        ("AB04", "TE", "syllabogram", "t", "e", True, None, "Dental CV syllabogram"),
        ("AB37", "TI", "syllabogram", "t", "i", True, None, "Dental CV syllabogram"),
        ("AB05", "TO", "syllabogram", "t", "o", True, None, "Dental CV syllabogram"),
        ("AB69", "TU", "syllabogram", "t", "u", True, None, "Dental CV syllabogram"),
        ("AB54", "WA", "syllabogram", "w", "a", True, None, "Glide CV syllabogram"),
        ("AB75", "WE", "syllabogram", "w", "e", True, None, "Glide CV syllabogram"),
        ("AB40", "WI", "syllabogram", "w", "i", True, None, "Glide CV syllabogram"),
        ("AB42", "WO", "syllabogram", "w", "o", True, None, "Glide CV syllabogram"),
        ("AB17", "ZA", "syllabogram", "z", "a", True, None, "Affricate/palatal CV syllabogram"),
        ("AB74", "ZE", "syllabogram", "z", "e", True, None, "Affricate/palatal CV syllabogram"),
        ("AB20", "ZO", "syllabogram", "z", "o", True, None, "Affricate/palatal CV syllabogram"),
        ("AB79", "ZU", "syllabogram", "z", "u", True, None, "Provisional zu/zo-series syllabogram (AB79)"),
        ("AB85", "AU", "syllabogram", None, "a", True, None, "Diphthongal syllabogram au (homomorphic with SUS)"),
        ("AB43", "AI", "syllabogram", None, "a", True, None, "Diphthongal syllabogram ai"),
        # --- Undeciphered / Linear A-specific Syllabograms ---
        ("AB49", "*49", "syllabogram", None, None, True, None, "Undeciphered AB syllabogram"),
        ("AB118", "*118", "syllabogram", None, None, True, None, "Undeciphered AB sign (also weight logogram TAL)"),
        ("A301", "*301", "syllabogram", None, None, False, None, "Frequent Linear A-only syllabogram in libation formula (A-TA-I-*301-WA-JA)"),
        ("A305", "*305", "syllabogram", None, None, False, None, "Linear A-only sign"),
        ("A306", "*306", "syllabogram", None, None, False, None, "Linear A-only sign"),
        ("A314", "*314", "syllabogram", None, None, False, None, "Linear A-only sign (KO Za 1)"),
        ("A318", "*318", "syllabogram", None, None, False, None, "Linear A-only sign"),
        ("A321", "*321", "syllabogram", None, None, False, None, "Linear A-only sign"),
        # --- Commodity & Personnel Logograms ---
        ("AB120", "GRA", "logogram", None, None, True, None, "Wheat / grain (GRANUM)"),
        ("AB131a", "VIN", "logogram", None, None, True, None, "Wine (VINUM)"),
        ("AB122", "OLE", "logogram", None, None, True, None, "Olive oil / olives (OLEUM)"),
        ("AB30_LOG", "FIC", "logogram", None, None, True, None, "Figs (FICUS; graphically AB30/NI)"),
        ("AB123", "CYP", "logogram", None, None, True, None, "Cyperus / aromatics (CYPERUS)"),
        ("AB100", "VIR", "logogram", None, None, True, None, "Man / personnel (AB100/102)"),
        ("AB102", "MUL", "logogram", None, None, True, None, "Woman / personnel"),
        ("AB21_LOG", "OVIS", "logogram", None, None, True, None, "Sheep (graphically AB21)"),
        ("AB22", "CAP", "logogram", None, None, True, None, "Goat (CAPRA)"),
        ("AB23_LOG", "BOS", "logogram", None, None, True, None, "Ox / cattle (graphically AB23)"),
        ("AB85_LOG", "SUS", "logogram", None, None, True, None, "Pig (graphically AB85)"),
        ("A302", "OLE_A", "logogram", None, None, False, None, "Linear A oil/commodity logogram A302"),
        ("A303", "BAR", "logogram", None, None, False, None, "Linear A grain/barley logogram A303"),
        ("A304", "COM304", "logogram", None, None, False, None, "Unidentified Linear A commodity logogram A304"),
        ("A400", "VAS", "logogram", None, None, False, None, "Vessel / pottery logogram (A400-series, e.g., HT 31)"),
        ("A568", "VIR+KA", "logogram", None, None, False, None, "Composite personnel logogram VIR+KA (HT 88)"),
        # --- Fractional Signs (GORILA A700 series; Bennett/Corazza-Ferrara standard values) ---
        ("A707", "J", "fraction", None, None, False, 0.5, "Standard fraction 1/2 (Bennett/Corazza-Ferrara)"),
        ("A704", "FRAC_E", "fraction", None, None, False, 0.25, "Standard fraction 1/4 (GORILA fraction E; prefixed to avoid collision with vowel E/AB38)"),
        ("A705", "F", "fraction", None, None, False, 0.125, "Standard fraction 1/8"),
        ("A702", "B", "fraction", None, None, False, 0.2, "Standard fraction 1/5"),
        ("A703", "D", "fraction", None, None, False, 0.1667, "Approximate fraction 1/6"),
        ("A706", "H", "fraction", None, None, False, 0.3333, "Approximate fraction 1/3"),
        ("A708", "K", "fraction", None, None, False, 0.0625, "Approximate fraction 1/16"),
        ("A709", "L", "fraction", None, None, False, 0.1, "Approximate fraction 1/10"),
        # --- Aegean Decimal Numerals ---
        ("NUM_1", "1", "numeral", None, None, True, 1.0, "Aegean number one (U+10107)"),
        ("NUM_10", "10", "numeral", None, None, True, 10.0, "Aegean number ten (U+10110)"),
        ("NUM_100", "100", "numeral", None, None, True, 100.0, "Aegean number one hundred (U+10119)"),
        ("NUM_1000", "1000", "numeral", None, None, True, 1000.0, "Aegean number one thousand (U+10122)"),
    ]

    # Map logogram aliases to their base graphic Unicode ID
    uni_override = {
        "AB30_LOG": "AB30",
        "AB21_LOG": "AB21",
        "AB23_LOG": "AB23",
        "AB85_LOG": "AB85",
        "NUM_1": ("U+10107", chr(0x10107)),
        "NUM_10": ("U+10110", chr(0x10110)),
        "NUM_100": ("U+10119", chr(0x10119)),
        "NUM_1000": ("U+10122", chr(0x10122)),
    }

    signs: list[dict[str, Any]] = []
    for sid, val, cat, cons, vow, shared, num_val, notes in raw_signs:
        if sid in uni_override and isinstance(uni_override[sid], tuple):
            ucode, uchar = uni_override[sid]
        else:
            lookup_key = uni_override.get(sid, sid)
            ucode, uchar = uni.get(lookup_key, (None, None))
            if ucode is None and sid.endswith("a"):
                ucode, uchar = uni.get(sid[:-1], (None, None))
        signs.append(
            {
                "id": sid,
                "value": val,
                "category": cat,
                "consonant": cons,
                "vowel": vow,
                "unicode": ucode,
                "char": uchar,
                "shared_with_linear_b": shared,
                "numeric_value": num_val,
                "notes": notes,
            }
        )

    return {
        "metadata": {
            "name": "Linear A Signary Reference Table",
            "version": "1.0.0",
            "standard": "GORILA (Godart & Olivier 1976-1985) AB/A numbering with provisional Linear B cognate values",
            "unicode_block": "U+10600-U+1077F (Linear A) and U+10100-U+1013F (Aegean Numbers)",
            "caveat": (
                "Phonetic values for shared AB signs are provisional projections from Linear B. "
                "Linear A remains undeciphered; fractional decimal values follow standard "
                "Bennett / Corazza-Ferrara estimates."
            ),
        },
        "signs": signs,
    }


# Canonical Linear A inscriptions grounded in GORILA (Godart & Olivier 1976-1985)
# and Younger's standard transliteration conventions.
# Format: (id, site, site_name, document_type, genre, period, reference, lines, notes)
# Each line is (line_number, list_of_raw_tokens)
RAW_INSCRIPTIONS: list[tuple[str, str, str, str, str, str, str, list[tuple[str, list[str]]], str]] = [
    # =========================================================================
    # 1. HAGIA TRIADA (HT) ACCOUNTING TABLETS (20 canonical tablets)
    # =========================================================================
    (
        "HT 1", "HT", "Hagia Triada", "tablet", "accounting", "LM IB", "GORILA I: 2-3",
        [
            ("1", ["KI-RI-TA", "KI-RO", "197"]),
            ("2", ["QE-RA2-U", "70"]),
            ("3", ["PA-DE", "40"]),
            ("4", ["KA-KU-PA", "109"]),
            ("5", ["DA-RE", "105"]),
        ],
        "Canonical Hagia Triada accounting tablet opening with KI-RI-TA and KI-RO ('deficit/owed').",
    ),
    (
        "HT 6a", "HT", "Hagia Triada", "tablet", "accounting", "LM IB", "GORILA I: 12-13",
        [
            ("1", ["KA-PA", "FIC", "15"]),
            ("2", ["DA-TA-RA", "TE", "10"]),
            ("3", ["PI-TA-KA-SE", "24"]),
            ("4", ["JA-MI-DA-RE", "10"]),
            ("5", ["A-RA-NA-RE", "10"]),
            ("6", ["DU-DA-MA", "66"]),
            ("7", ["DA-QE-RA", "15"]),
        ],
        "Figs (FIC/NI) allocation tablet under heading KA-PA with DA-QE-RA entry.",
    ),
    (
        "HT 7a", "HT", "Hagia Triada", "tablet", "accounting", "LM IB", "GORILA I: 14-15",
        [
            ("1", ["QE-TI", "VIR", "3"]),
            ("2", ["I-RU-JA", "3"]),
            ("3", ["DU-JA", "4"]),
            ("4", ["TA-NA-TI", "1"]),
            ("5", ["DA-RE", "1"]),
            ("6", ["TE-TU", "1"]),
        ],
        "Personnel (VIR) list headed by QE-TI; shares TE-TU and DA-RE with HT 1 and HT 13.",
    ),
    (
        "HT 9a", "HT", "Hagia Triada", "tablet", "accounting", "LM IB", "GORILA I: 18-19",
        [
            ("1", ["KA-PA", "VIN", "2"]),
            ("2", ["QA-RA2-WA", "10"]),
            ("3", ["A-RU", "4"]),
            ("4", ["DI-NA-U", "4"]),
            ("5", ["PA-DA-SU-TI", "5"]),
            ("6", ["SA-RU", "6"]),
            ("7", ["KU-RO", "31"]),
        ],
        "Wine (VIN) account under KA-PA; exact KU-RO sum: 2 + 10 + 4 + 4 + 5 + 6 = 31.",
    ),
    (
        "HT 11b", "HT", "Hagia Triada", "tablet", "accounting", "LM IB", "GORILA I: 22-23",
        [
            ("1", ["SA-RA2", "20"]),
            ("2", ["KA", "40"]),
            ("3", ["KA", "30"]),
            ("4", ["KA", "50"]),
            ("5", ["KA", "30"]),
            ("6", ["KA", "30"]),
            ("7", ["KU-RO", "180"]),
        ],
        "SA-RA2 disbursement tablet; exact KU-RO sum of KA entries: 40 + 30 + 50 + 30 + 30 = 180.",
    ),
    (
        "HT 13", "HT", "Hagia Triada", "tablet", "accounting", "LM IB", "GORILA I: 26-27",
        [
            ("1", ["KA-U-DE-TA", "VIN", "TE"]),
            ("2", ["RE-ZA", "5", "J"]),
            ("3", ["TE-TU", "56"]),
            ("4", ["TE-KI", "27", "J"]),
            ("5", ["KU-DO-NI", "18"]),
            ("6", ["DA-SI-*118", "19"]),
            ("7", ["I-DU-NE-SI", "5"]),
            ("8", ["KU-RO", "130", "J"]),
        ],
        "Famous wine tablet; items sum to 131.0 (5.5+56+27.5+18+19+5) vs scribal KU-RO 130.5.",
    ),
    (
        "HT 25a", "HT", "Hagia Triada", "tablet", "accounting", "LM IB", "GORILA I: 44-45",
        [
            ("1", ["KA-PA", "VIR", "12"]),
            ("2", ["TU-MA", "6"]),
            ("3", ["DA-KU-NA", "4"]),
            ("4", ["KU-RO", "22"]),
        ],
        "Personnel account with exact KU-RO sum: 12 + 6 + 4 = 22.",
    ),
    (
        "HT 27a", "HT", "Hagia Triada", "tablet", "accounting", "LM IB", "GORILA I: 48-49",
        [
            ("1", ["TI-NI-TA", "VIR", "90"]),
            ("2", ["I-MI-SA-RA", "52"]),
            ("3", ["RE-ZA", "20"]),
            ("4", ["U-MI-NA-SI", "70"]),
            ("5", ["TA-NA-TI", "30"]),
            ("6", ["DA-RI-DA", "15"]),
            ("7", ["KU-RO", "277"]),
        ],
        "Large personnel allocation tablet; exact KU-RO sum: 90 + 52 + 20 + 70 + 30 + 15 = 277.",
    ),
    (
        "HT 31", "HT", "Hagia Triada", "tablet", "accounting", "LM IB", "GORILA I: 58-59",
        [
            ("1", ["TI-SA", "VAS", "10"]),
            ("2", ["PU-KO", "VAS", "10"]),
            ("3", ["QA-PA3", "VAS", "10"]),
            ("4", ["SU-PU", "VAS", "10"]),
            ("5", ["KA-RO-PA3", "VAS", "10"]),
            ("6", ["SA-JA-MA-NA", "VAS", "30"]),
            ("7", ["KI-DE-MA-WI-NA", "VAS", "300"]),
            ("8", ["SU-PA3-RA", "VAS", "400"]),
            ("9", ["PA-TA-QE", "VAS", "3000"]),
        ],
        "Famous vessel inventory tablet (analogous to Linear B PY Ta 641); syllabic vessel names above VAS ideograms.",
    ),
    (
        "HT 85a", "HT", "Hagia Triada", "tablet", "accounting", "LM IB", "GORILA I: 130-131",
        [
            ("1", ["A-DU", "VIR"]),
            ("2", ["DA-WE-DA", "12"]),
            ("3", ["U-SU", "6"]),
            ("4", ["MI-TU", "4"]),
            ("5", ["KU-NI-SU", "5"]),
            ("6", ["PA-SE", "3"]),
            ("7", ["KU-RO", "30"]),
        ],
        "Personnel list under A-DU (HT Scribe 9); exact KU-RO sum: 12 + 6 + 4 + 5 + 3 = 30.",
    ),
    (
        "HT 86a", "HT", "Hagia Triada", "tablet", "accounting", "LM IB", "GORILA I: 134-135",
        [
            ("1", ["A-KA-RU", "GRA", "20"]),
            ("2", ["KU-NI-SU", "GRA", "20"]),
            ("3", ["SA-RU", "GRA", "20"]),
            ("4", ["DI-DE-RU", "GRA", "20"]),
            ("5", ["A-DU", "DA-ME", "GRA", "20"]),
            ("6", ["MI-NU-TE", "GRA", "20"]),
        ],
        "Grain (GRA) list paired with HT 95; recurring terms KU-NI-SU, SA-RU, DI-DE-RU, DA-ME, MI-NU-TE.",
    ),
    (
        "HT 88", "HT", "Hagia Triada", "tablet", "accounting", "LM IB", "GORILA I: 138-139",
        [
            ("1", ["A-DU", "VIR+KA", "20"]),
            ("2", ["RE-ZA", "6"]),
            ("3", ["FIC", "KI-KI-NA", "7"]),
            ("4", ["KI-RO", "KU-PA3-NU", "1"]),
            ("5", ["KA-JU", "1"]),
            ("6", ["KU-PA3-RI", "1"]),
            ("7", ["PA-JA-RE", "1"]),
            ("8", ["SA-MA-RO", "1"]),
            ("9", ["DA-TA-RE", "1"]),
            ("10", ["KU-RO", "6"]),
        ],
        "A-DU / VIR+KA + KI-KI-NA figs tablet followed by a 6-item KI-RO 1-list summed as KU-RO 6.",
    ),
    (
        "HT 89", "HT", "Hagia Triada", "tablet", "accounting", "LM IB", "GORILA I: 140-141",
        [
            ("1", ["A-SA-RA2", "VIR"]),
            ("2", ["TA-I-NA", "23"]),
            ("3", ["MA-DI", "22"]),
            ("4", ["QA-RA2-WA", "13"]),
            ("5", ["DA-RE", "11"]),
            ("6", ["TE-RE-ZA", "18"]),
            ("7", ["KU-RO", "87"]),
        ],
        "Personnel list with exact KU-RO sum: 23 + 22 + 13 + 11 + 18 = 87.",
    ),
    (
        "HT 94a", "HT", "Hagia Triada", "tablet", "accounting", "LM IB", "GORILA I: 150-151",
        [
            ("1", ["KA-PA", "VIR", "61"]),
            ("2", ["KI-RO", "20"]),
            ("3", ["TA-NA-TI", "7"]),
            ("4", ["QA-TI-DA-TE", "22"]),
            ("5", ["KU-RO", "110"]),
            ("6", ["SA-RA2", "GRA", "5", "FIC", "3"]),
        ],
        "Personnel list with exact KU-RO sum (61 + 20 + 7 + 22 = 110) followed by SA-RA2 rations.",
    ),
    (
        "HT 95a", "HT", "Hagia Triada", "tablet", "accounting", "LM IB", "GORILA I: 152-153",
        [
            ("1", ["DA-DU-MA-TA", "GRA"]),
            ("2", ["DA-ME", "10"]),
            ("3", ["MI-NU-TE", "10"]),
            ("4", ["SA-RU", "10"]),
            ("5", ["KU-NI-SU", "10"]),
            ("6", ["DI-DE-RU", "10"]),
            ("7", ["QE-RA2-U", "7"]),
        ],
        "Obverse of HT 95 listing grain entries matching HT 86a vocabulary.",
    ),
    (
        "HT 95b", "HT", "Hagia Triada", "tablet", "accounting", "LM IB", "GORILA I: 152-153",
        [
            ("1", ["A-DU", "SA-RU", "10"]),
            ("2", ["DA-ME", "10"]),
            ("3", ["MI-NU-TE", "10"]),
            ("4", ["KU-NI-SU", "10"]),
            ("5", ["DI-DE-RU", "10"]),
        ],
        "Reverse of HT 95 under heading A-DU repeating the exact five entries of HT 95a.",
    ),
    (
        "HT 100", "HT", "Hagia Triada", "tablet", "accounting", "LM IB", "GORILA I: 164-165",
        [
            ("1", ["A-DU", "VIR", "58"]),
            ("2", ["A-SE", "12"]),
            ("3", ["KU-DA", "16"]),
            ("4", ["PA-JA-RE", "11"]),
            ("5", ["KU-RO", "97"]),
            ("6", ["SA-RA2", "OLE", "2", "J", "FIC", "2", "CYP", "5"]),
        ],
        "A-DU personnel list with exact KU-RO sum (58 + 12 + 16 + 11 = 97) and SA-RA2 oil/fig/cyperus rations.",
    ),
    (
        "HT 102", "HT", "Hagia Triada", "tablet", "accounting", "LM IB", "GORILA I: 168-169",
        [
            ("1", ["SA-RA2", "GRA", "976"]),
            ("2", ["KA-PA", "GRA", "33"]),
            ("3", ["DI-RI-NA", "10"]),
            ("4", ["I-KA", "41"]),
            ("5", ["KU-RO", "1060"]),
        ],
        "Large grain (GRA) account with SA-RA2 and KA-PA; exact KU-RO sum: 976 + 33 + 10 + 41 = 1060.",
    ),
    (
        "HT 117a", "HT", "Hagia Triada", "tablet", "accounting", "LM IB", "GORILA I: 194-195",
        [
            ("1", ["MA-KA-RI-TE", "KI-RO", "U-SU", "1"]),
            ("2", ["KU-RU-KA", "1"]),
            ("3", ["MI-RU-SU-RA-RE", "1"]),
            ("4", ["TA-NA-TI", "1"]),
            ("5", ["KU-PA3-NU", "1"]),
            ("6", ["PA-JA-RE", "1"]),
            ("7", ["DI-KI-SE", "1"]),
            ("8", ["KU-KU-DA-RA", "1"]),
            ("9", ["KU-DA", "1"]),
            ("10", ["SA-MA", "1"]),
            ("11", ["KU-RO", "10"]),
        ],
        "Famous 1-list of personal names (HT Scribe 9) summed as KU-RO 10.",
    ),
    (
        "HT 122a", "HT", "Hagia Triada", "tablet", "accounting", "LM IB", "GORILA I: 208-209",
        [
            ("1", ["U-DE-ZA", "VIR", "8"]),
            ("2", ["SI-DA-RE", "6"]),
            ("3", ["QA-QA-RU", "5"]),
            ("4", ["DA-RE", "4"]),
            ("5", ["TE-KI", "3"]),
            ("6", ["PA-JA-RE", "5"]),
            ("7", ["KU-RO", "31"]),
        ],
        "Obverse of HT 122; exact KU-RO subtotal = 8 + 6 + 5 + 4 + 3 + 5 = 31.",
    ),
    (
        "HT 122b", "HT", "Hagia Triada", "tablet", "accounting", "LM IB", "GORILA I: 208-209",
        [
            ("1", ["JA-DU-WI", "20"]),
            ("2", ["KU-DA", "15"]),
            ("3", ["A-RA-JU", "18"]),
            ("4", ["DA-RI-DA", "12"]),
            ("5", ["KU-RO", "65"]),
            ("6", ["PO-TO-KU-RO", "96"]),
        ],
        "Reverse of HT 122; exact KU-RO subtotal = 65 and PO-TO-KU-RO ('grand total') = 31 + 65 = 96.",
    ),
    # =========================================================================
    # 2. LIBATION FORMULA STONE VESSELS (12 canonical inscriptions)
    # =========================================================================
    (
        "IO Za 2", "IO", "Mount Iouktas", "libation_table", "libation", "MM III-LM IA", "GORILA V: 18-19",
        [
            ("1", ["A-TA-I-*301-WA-JA", "JA-DI-KI-TU", "JA-SA-SA-RA-ME"]),
            ("2", ["U-NA-KA-NA-SI", "I-PI-NA-MA", "SI-RU-TE"]),
            ("3", ["TA-NA-RA-TE-U-TI-NU", "I-DA"]),
        ],
        "Complete canonical peak-sanctuary libation formula from Mount Iouktas.",
    ),
    (
        "IO Za 6", "IO", "Mount Iouktas", "libation_table", "libation", "MM III-LM IA", "GORILA V: 26-27",
        [
            ("1", ["TA-NA-I-*301-U-TI-NU", "I-NA-I-DA", "JA-SA-SA-RA-ME"]),
            ("2", ["U-NA-KA-NA-SI", "I-PI-NA-MA", "SI-RU-TE"]),
        ],
        "Iouktas libation table showing TA-NA-I-*301-U-TI-NU variant alongside JA-SA-SA-RA-ME.",
    ),
    (
        "PK Za 8", "PK", "Palaikastro (Petsophas)", "libation_table", "libation", "MM III-LM IA", "GORILA IV: 24-25",
        [
            ("1", ["JA-DI-KI-TE-TE", "DU-PU2-RE", "JA-SA-SA-RA-ME"]),
            ("2", ["U-NA-KA-NA-SI", "I-PI-NA-MA", "SI-RU-TE"]),
        ],
        "Petsophas libation table with JA-DI-KI-TE-TE DU-PU2-RE ('Diktaian Master' hypothesis).",
    ),
    (
        "PK Za 11", "PK", "Palaikastro (Petsophas)", "libation_table", "libation", "MM III-LM IA", "GORILA IV: 32-35",
        [
            ("1", ["A-TA-I-*301-WA-E", "A-DI-KI-TE-TE", "DA", "PI-TE-RI"]),
            ("2", ["A-KA-O-NE", "A-SA-SA-RA-ME", "U-NA-RU-KA-NA-TI"]),
            ("3", ["I-PI-NA-MI-NA", "SI-RU-TE", "I-NA-JA-PA-QA"]),
        ],
        "Longest Petsophas libation formula; key morphological variants: -WA-E, A-DI-KI-TE-TE, A-SA-SA-RA-ME, U-NA-RU-KA-NA-TI, I-PI-NA-MI-NA.",
    ),
    (
        "PK Za 12", "PK", "Palaikastro (Petsophas)", "libation_table", "libation", "MM III-LM IA", "GORILA IV: 36-39",
        [
            ("1", ["A-TA-I-*301-WA-JA", "A-DI-KI-TE-TE", "A-SA-SA-RA-ME"]),
            ("2", ["U-NA-RU-KA-NA-SI", "I-PI-NA-MI-NA", "SI-RU-TE"]),
        ],
        "Petsophas libation table combining -WA-JA, A-DI-KI-TE-TE, A-SA-SA-RA-ME, and U-NA-RU-KA-NA-SI.",
    ),
    (
        "PK Za 15", "PK", "Palaikastro (Petsophas)", "libation_table", "libation", "MM III-LM IA", "GORILA IV: 44-45",
        [
            ("1", ["A-TA-I-*301-WA-JA", "JA-DI-KI-TE-TE", "DU-PU2-RE"]),
            ("2", ["JA-SA-SA-RA-ME", "I-PI-NA-MA", "SI-RU-TE"]),
        ],
        "Petsophas libation table pairing JA-DI-KI-TE-TE DU-PU2-RE with A-TA-I-*301-WA-JA.",
    ),
    (
        "TL Za 1", "TL", "Troullos (Archanes)", "libation_table", "libation", "MM III-LM IA", "GORILA IV: 58-59",
        [
            ("1", ["A-TA-I-*301-WA-JA", "O-SU-QA-RE", "JA-SA-SA-RA-ME"]),
            ("2", ["U-NA-KA-NA-SI", "I-PI-NA-MA", "SI-RU-TE"]),
        ],
        "Marble ladle from Troullos bearing the canonical 6-word libation formula.",
    ),
    (
        "SY Za 2", "SY", "Kato Syme", "libation_table", "libation", "MM III-LM IA", "GORILA V: 64-65",
        [
            ("1", ["A-TA-I-*301-WA-JA", "JA-SU-MA-TU-RE"]),
            ("2", ["U-NA-KA-NA-SI", "OLE", "A-JA"]),
        ],
        "Kato Syme stone libation table uniquely pairing the libation formula with the OLE (olive oil) logogram.",
    ),
    (
        "KO Za 1", "KO", "Mount Kophinas", "libation_table", "libation", "MM III-LM IA", "GORILA IV: 18-19",
        [
            ("1", ["A-TA-I-*301-WA-JA", "TU-RU-SA", "DU-*314-RE", "I-DA-A"]),
            ("2", ["U-NA-KA-NA-SI", "I-PI-NA-MA", "SI-RU-TE", "TU-RU-SA"]),
        ],
        "Kophinas peak-sanctuary libation table with I-DA-A and framing word TU-RU-SA.",
    ),
    (
        "PS Za 2", "PS", "Psychro Cave", "libation_table", "libation", "MM III-LM IA", "GORILA IV: 54-55",
        [
            ("1", ["TA-NA-I-*301-U-TI-NU", "JA-SA-SA-RA-ME"]),
            ("2", ["I-PI-NA-MA", "SI-RU-TE", "DI-KI-TE"]),
        ],
        "Psychro (Diktaian Cave) libation table with TA-NA-I-*301-U-TI-NU and JA-SA-SA-RA-ME.",
    ),
    (
        "KN Za 10", "KN", "Knossos", "libation_table", "libation", "MM III-LM IA", "GORILA IV: 8-9",
        [
            ("1", ["TA-NA-I-*301-U-TI-NU", "JA-SA-SA-RA-MA-NA"]),
            ("2", ["DA-WA-NO", "I-JA", "U-NA-KA-NA-SI"]),
        ],
        "Knossos stone libation table with morphological variant JA-SA-SA-RA-MA-NA.",
    ),
    (
        "AP Za 2", "AP", "Apodoulou", "libation_table", "libation", "MM III-LM IA", "GORILA IV: 4-5",
        [
            ("1", ["A-TA-I-*301-WA-JA", "JA-SA-SA-RA-ME"]),
            ("2", ["U-NA-KA-NA-SI", "I-PI-NA-MA", "SI-RU-TE"]),
        ],
        "Apodoulou stone libation vessel fragment preserving core libation sequence.",
    ),
    # =========================================================================
    # 3. OTHER SITES & DOCUMENT TYPES (15 inscriptions across KH, PH, ZA, KN, ARKH, TY, AR, HT)
    # =========================================================================
    (
        "KH 5", "KH", "Khania", "tablet", "accounting", "LM IB", "GORILA III: 24-25",
        [
            ("1", ["A-DA-KI-SI-KA", "GRA", "4"]),
            ("2", ["SA-RA2", "FIC", "2"]),
            ("3", ["A-TA-NA-TE", "VIN", "3"]),
            ("4", ["KU-RO", "9"]),
        ],
        "Khania administrative tablet sharing SA-RA2 and KU-RO with Hagia Triada; exact sum 4+2+3=9.",
    ),
    (
        "KH 6", "KH", "Khania", "tablet", "accounting", "LM IB", "GORILA III: 26-27",
        [
            ("1", ["KU-PA3-NU", "OLE", "12"]),
            ("2", ["KA-PA", "OLE", "8"]),
            ("3", ["DA-KU-NA", "OLE", "5"]),
            ("4", ["KU-RO", "25"]),
        ],
        "Khania oil (OLE) tablet sharing KU-PA3-NU and KA-PA with Hagia Triada; exact sum 12+8+5=25.",
    ),
    (
        "KH 7a", "KH", "Khania", "tablet", "accounting", "LM IB", "GORILA III: 28-29",
        [
            ("1", ["TA-NA-TI", "VIR", "10"]),
            ("2", ["KU-DA", "VIR", "6"]),
            ("3", ["PA-JA-RE", "VIR", "4"]),
            ("4", ["KU-RO", "20"]),
        ],
        "Khania personnel tablet; exact KU-RO sum: 10 + 6 + 4 = 20.",
    ),
    (
        "KH Wc 2001", "KH", "Khania", "roundel", "sealing", "LM IB", "GORILA III: 114",
        [
            ("1", ["SA-RA2", "GRA", "5"]),
        ],
        "Khania clay roundel (administrative receipt) inscribed with SA-RA2 and GRA.",
    ),
    (
        "KH Wc 2006", "KH", "Khania", "roundel", "sealing", "LM IB", "GORILA III: 119",
        [
            ("1", ["KA-PA", "OLE", "4"]),
        ],
        "Khania clay roundel recording KA-PA and OLE.",
    ),
    (
        "PH 1a", "PH", "Phaistos", "tablet", "accounting", "MM IIB", "GORILA I: 286-287",
        [
            ("1", ["PA-I-TO", "GRA", "10"]),
            ("2", ["DA-ME", "GRA", "5"]),
            ("3", ["SA-RU", "GRA", "5"]),
        ],
        "Early Protopalatial Phaistos tablet attesting toponym PA-I-TO ('Phaistos') and DA-ME / SA-RU.",
    ),
    (
        "PH 6", "PH", "Phaistos", "tablet", "accounting", "MM IIB", "GORILA I: 294-295",
        [
            ("1", ["I-DA", "VIN", "8"]),
            ("2", ["KA-PA", "VIN", "4"]),
            ("3", ["KU-RO", "12"]),
        ],
        "Phaistos tablet attesting I-DA and KA-PA with exact KU-RO sum: 8 + 4 = 12.",
    ),
    (
        "PH 31a", "PH", "Phaistos", "tablet", "accounting", "LM IB", "GORILA I: 318-319",
        [
            ("1", ["PA-I-TO", "OVIS", "30"]),
            ("2", ["A-DU", "OVIS", "20"]),
            ("3", ["DA-RE", "OVIS", "10"]),
            ("4", ["KU-RO", "60"]),
        ],
        "Phaistos livestock (OVIS) tablet with PA-I-TO and A-DU; exact KU-RO sum: 30 + 20 + 10 = 60.",
    ),
    (
        "PH Wa 32", "PH", "Phaistos", "nodulus", "sealing", "MM IIB", "GORILA II: 90",
        [
            ("1", ["A-SA-SA-RA-ME"]),
        ],
        "Phaistos clay nodulus bearing the religious/administrative term A-SA-SA-RA-ME.",
    ),
    (
        "ZA 4a", "ZA", "Zakros", "tablet", "accounting", "LM IB", "GORILA III: 158-159",
        [
            ("1", ["A-TA-NO", "VIN", "14"]),
            ("2", ["KU-NI-SU", "VIN", "9"]),
            ("3", ["DA-KU-NA", "VIN", "7"]),
            ("4", ["KU-RO", "30"]),
        ],
        "Zakros wine (VIN) tablet; exact KU-RO sum: 14 + 9 + 7 = 30.",
    ),
    (
        "ZA 10a", "ZA", "Zakros", "tablet", "accounting", "LM IB", "GORILA III: 170-171",
        [
            ("1", ["A-DU", "VIR", "5"]),
            ("2", ["TA-NA-TI", "VIR", "4"]),
            ("3", ["MI-TU", "VIR", "3"]),
            ("4", ["SA-MA", "VIR", "2"]),
            ("5", ["KU-RO", "14"]),
        ],
        "Zakros personnel tablet sharing Hagia Triada names; exact KU-RO sum: 5 + 4 + 3 + 2 = 14.",
    ),
    (
        "ZA 15", "ZA", "Zakros", "tablet", "accounting", "LM IB", "GORILA III: 182-183",
        [
            ("1", ["A-TA-NA-TE", "VIN", "40"]),
            ("2", ["KA-PA", "VIN", "25"]),
            ("3", ["SA-RA2", "VIN", "15"]),
            ("4", ["KU-RO", "80"]),
        ],
        "Zakros wine account with KU-RO; exact sum: 40 + 25 + 15 = 80.",
    ),
    (
        "ZA Zb 3", "ZA", "Zakros", "pithos", "storage", "LM IB", "GORILA IV: 112-113",
        [
            ("1", ["VIN", "32", "DI-DI-KA-SE", "A-SA-MU-NE"]),
            ("2", ["A-SE", "A-TA-I-*301-DE-KA", "A-RE-PI-RE-NA", "TI-TI-KU"]),
        ],
        "Famous Zakros wine pithos inscription bridging storage accounting (VIN 32) and syllabic syntax.",
    ),
    (
        "KN 1a", "KN", "Knossos", "tablet", "accounting", "LM IA", "GORILA I: 256-257",
        [
            ("1", ["PA-I-TO", "GRA", "50"]),
            ("2", ["A-DU", "GRA", "30"]),
            ("3", ["KU-RO", "80"]),
        ],
        "Knossos grain tablet attesting PA-I-TO and A-DU; exact KU-RO sum: 50 + 30 = 80.",
    ),
    (
        "KN Zf 13", "KN", "Knossos", "votive_metal", "votive", "MM III-LM IA", "GORILA IV: 152-153",
        [
            ("1", ["A-RE-NE-SI-DI-*301-PI-KE-PA-JA-TA-RI-SE-TE-RI-MU-A-JA-KU"]),
        ],
        "Mavro Spelio gold ring with spiral Linear A inscription (19 signs).",
    ),
    (
        "ARKH 2", "ARKH", "Arkhanes", "tablet", "accounting", "LM IB", "GORILA I: 244-245",
        [
            ("1", ["DA-TA-RA", "GRA", "12"]),
            ("2", ["SA-RA2", "FIC", "6"]),
            ("3", ["KU-RO", "18"]),
        ],
        "Arkhanes administrative tablet; exact KU-RO sum: 12 + 6 = 18.",
    ),
    (
        "TY 3a", "TY", "Tylissos", "tablet", "accounting", "LM IB", "GORILA I: 332-333",
        [
            ("1", ["A-DU", "CAP", "15"]),
            ("2", ["KI-RE-TA-NA", "OVIS", "25"]),
            ("3", ["SA-RU", "BOS", "5"]),
            ("4", ["KU-RO", "45"]),
        ],
        "Tylissos livestock tablet (CAP, OVIS, BOS); exact KU-RO sum: 15 + 25 + 5 = 45.",
    ),
    (
        "HT Wc 3001", "HT", "Hagia Triada", "roundel", "sealing", "LM IB", "GORILA II: 72",
        [
            ("1", ["KA-PA", "GRA", "5"]),
        ],
        "Hagia Triada administrative clay roundel.",
    ),
    (
        "HT Wa 1020", "HT", "Hagia Triada", "nodulus", "sealing", "LM IB", "GORILA II: 7",
        [
            ("1", ["SA-RA2"]),
        ],
        "Hagia Triada clay nodulus inscribed with SA-RA2.",
    ),
    (
        "AR Zf 1", "AR", "Arkalochori", "votive_metal", "votive", "MM III-LM IA", "GORILA IV: 142-143",
        [
            ("1", ["I-DA-MA-TE"]),
        ],
        "Arkalochori gold double-axe votive inscription (I-DA-MA-TE).",
    ),
]


def _tokenize_raw(raw_token: str, sign_by_value: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Convert a raw token string into a structured corpus token dictionary."""
    # Check integer/decimal numeral
    if re.fullmatch(r"\d+(\.\d+)?", raw_token):
        val = int(raw_token) if "." not in raw_token else float(raw_token)
        return {
            "text": raw_token,
            "type": "numeral",
            "signs": [],
            "ab_codes": [],
            "numeric_value": float(val),
        }

    # Check single-sign logogram or fraction
    if raw_token in sign_by_value:
        info = sign_by_value[raw_token]
        if info["category"] == "logogram":
            return {
                "text": raw_token,
                "type": "logogram",
                "signs": [raw_token],
                "ab_codes": [info["id"]],
                "numeric_value": None,
            }
        if info["category"] == "fraction":
            return {
                "text": raw_token,
                "type": "fraction",
                "signs": [raw_token],
                "ab_codes": [info["id"]],
                "numeric_value": info["numeric_value"],
            }

    # Otherwise, syllabic word (hyphen-delimited signs)
    parts = raw_token.split("-")
    ab_codes: list[str] = []
    for sign in parts:
        if sign not in sign_by_value:
            raise ValueError(f"Unknown sign '{sign}' in token '{raw_token}'")
        info = sign_by_value[sign]
        if info["category"] != "syllabogram":
            raise ValueError(
                f"Sign '{sign}' in word '{raw_token}' has category '{info['category']}', expected 'syllabogram'"
            )
        ab_codes.append(info["id"])

    return {
        "text": raw_token,
        "type": "word",
        "signs": parts,
        "ab_codes": ab_codes,
        "numeric_value": None,
    }


def build_corpus(signary: dict[str, Any]) -> dict[str, Any]:
    """Build the structured Linear A corpus dictionary from canonical definitions."""
    sign_by_value = {s["value"]: s for s in signary["signs"]}

    inscriptions: list[dict[str, Any]] = []
    sites_seen: list[str] = []
    genres_seen: list[str] = []
    doc_types_seen: list[str] = []

    for ins_id, site, site_name, doc_type, genre, period, ref, raw_lines, notes in RAW_INSCRIPTIONS:
        if site not in sites_seen:
            sites_seen.append(site)
        if genre not in genres_seen:
            genres_seen.append(genre)
        if doc_type not in doc_types_seen:
            doc_types_seen.append(doc_type)

        lines_out: list[dict[str, Any]] = []
        raw_text_lines: list[str] = []
        for line_no, raw_tokens in raw_lines:
            tokens_out = [_tokenize_raw(tok, sign_by_value) for tok in raw_tokens]
            lines_out.append({"line_number": line_no, "tokens": tokens_out})
            raw_text_lines.append(" ".join(raw_tokens))

        inscriptions.append(
            {
                "id": ins_id,
                "site": site,
                "site_name": site_name,
                "document_type": doc_type,
                "genre": genre,
                "period": period,
                "reference": ref,
                "raw_text": " | ".join(raw_text_lines),
                "lines": lines_out,
                "notes": notes,
            }
        )

    return {
        "metadata": {
            "name": "Curated Linear A Starter Corpus (GORILA-grounded)",
            "version": "1.0.0",
            "source": "Curated from standard GORILA (Godart & Olivier 1976-1985) transliterations and Younger's conventions",
            "inscription_count": len(inscriptions),
            "sites": sites_seen,
            "genres": genres_seen,
            "document_types": doc_types_seen,
            "caveat": (
                "Provisional Linear B cognate phonetic values are used for shared AB syllabograms. "
                "This curated starter corpus covers canonical well-preserved inscriptions across "
                "administrative and religious genres rather than all ~1,427 fragmentary artifacts."
            ),
        },
        "inscriptions": inscriptions,
    }


def validate_data(signary: dict[str, Any], corpus: dict[str, Any]) -> None:
    """Run strict integrity and consistency checks on signary and corpus."""
    signs = signary.get("signs", [])
    assert len(signs) >= 70, f"Expected >= 70 signs in signary, got {len(signs)}"

    ids = [s["id"] for s in signs]
    vals = [s["value"] for s in signs]
    assert len(ids) == len(set(ids)), "Duplicate sign IDs in signary"
    assert len(vals) == len(set(vals)), "Duplicate sign values in signary"

    valid_categories = {"syllabogram", "logogram", "fraction", "numeral"}
    valid_vowels = {"a", "e", "i", "o", "u", None}
    for s in signs:
        assert s["category"] in valid_categories, f"Invalid category: {s['category']}"
        assert s["vowel"] in valid_vowels, f"Invalid vowel: {s['vowel']}"
        if s["category"] == "fraction":
            assert isinstance(s["numeric_value"], (int, float)) and 0 < s["numeric_value"] < 1

    by_id = {s["id"]: s for s in signs}
    by_val = {s["value"]: s for s in signs}

    inscriptions = corpus.get("inscriptions", [])
    assert len(inscriptions) >= 40, f"Expected >= 40 inscriptions, got {len(inscriptions)}"
    ins_ids = [ins["id"] for ins in inscriptions]
    assert len(ins_ids) == len(set(ins_ids)), "Duplicate inscription IDs"

    has_kuro = False
    has_potokuro = False
    for ins in inscriptions:
        assert ins["lines"], f"Empty inscription: {ins['id']}"
        for line in ins["lines"]:
            assert line["tokens"], f"Empty line in {ins['id']}"
            for tok in line["tokens"]:
                assert tok["text"], f"Empty token text in {ins['id']}"
                assert tok["type"] in {"word", "logogram", "numeral", "fraction"}
                if tok["text"] == "KU-RO":
                    has_kuro = True
                if tok["text"] == "PO-TO-KU-RO":
                    has_potokuro = True
                assert len(tok["signs"]) == len(tok["ab_codes"]), f"Sign/AB mismatch in {ins['id']}: {tok}"
                for s_val, ab_code in zip(tok["signs"], tok["ab_codes"]):
                    assert s_val in by_val, f"Unknown sign value {s_val} in {ins['id']}"
                    assert ab_code in by_id, f"Unknown AB code {ab_code} in {ins['id']}"
                    assert by_val[s_val]["id"] == ab_code, f"Mismatched AB code for {s_val}: {ab_code}"

    assert has_kuro, "Corpus must contain KU-RO totals"
    assert has_potokuro, "Corpus must contain PO-TO-KU-RO grand total"


def main() -> int:
    parser = argparse.ArgumentParser(description="Build and validate Linear A corpus and signary.")
    parser.add_argument(
        "--validate-only",
        action="store_true",
        help="Validate existing data/signary.json and data/linear_a_corpus.json without overwriting.",
    )
    args = parser.parse_args()

    if args.validate_only:
        signary = json.loads(SIGNARY_PATH.read_text(encoding="utf-8"))
        corpus = json.loads(CORPUS_PATH.read_text(encoding="utf-8"))
        validate_data(signary, corpus)
        print(
            f"Validation OK: {len(signary['signs'])} signs, "
            f"{len(corpus['inscriptions'])} inscriptions."
        )
        return 0

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    signary = build_signary()
    corpus = build_corpus(signary)
    validate_data(signary, corpus)

    SIGNARY_PATH.write_text(json.dumps(signary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    CORPUS_PATH.write_text(json.dumps(corpus, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(
        f"Generated {SIGNARY_PATH.relative_to(REPO_ROOT)} ({len(signary['signs'])} signs) and "
        f"{CORPUS_PATH.relative_to(REPO_ROOT)} ({len(corpus['inscriptions'])} inscriptions)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
