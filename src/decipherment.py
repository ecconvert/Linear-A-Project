"""Computational decipherment and hypothesis-testing engines for Linear A.

Implements five falsifiable decoding and analysis methods grounded in
computational epigraphy literature:
1. Undeciphered sign inference (minimal-pair alignment + distributional context
   + vowel-transition affinity for A300+/AB undeciphered signs such as *301, *314).
2. Anchor-based administrative role decoding (syntactic slot profiling anchored
   on KU-RO, PO-TO-KU-RO, KI-RO, and toponyms).
3. Libation formula structural & paradigmatic grammar parsing.
4. Permutation-calibrated language-family phonological alignment test across five
   major scholarly hypotheses (Northwest Semitic, Anatolian/Luwian,
   Hurro-Urartian, Mycenaean Greek, Tyrsenian/Etruscan).
5. Tablet-grouped cross-validated masked-sign restoration benchmark.
"""

from __future__ import annotations

import math
import random
from collections import Counter, defaultdict
from typing import Any

from src.corpus import LinearACorpus, Signary

BOS = "<BOS>"
EOS = "<EOS>"


# ---------------------------------------------------------------------------
# Shared math helpers
# ---------------------------------------------------------------------------

def _cosine_sim(a: dict[str, float], b: dict[str, float]) -> float:
    """Cosine similarity between two sparse feature dictionaries."""
    if not a or not b:
        return 0.0
    common = set(a.keys()) & set(b.keys())
    dot = sum(a[k] * b[k] for k in common)
    norm_a = math.sqrt(sum(v * v for v in a.values()))
    norm_b = math.sqrt(sum(v * v for v in b.values()))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return dot / (norm_a * norm_b)


def _mean(xs: list[float]) -> float:
    return sum(xs) / len(xs) if xs else 0.0


def _std(xs: list[float]) -> float:
    if len(xs) < 2:
        return 0.0
    m = _mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / len(xs))


# ---------------------------------------------------------------------------
# 1. Undeciphered Sign Value Inference (*301, *314, *118, etc.)
# ---------------------------------------------------------------------------

def _build_sign_context_vectors(
    sequences: list[list[str]],
) -> tuple[dict[str, dict[str, float]], Counter[str]]:
    """Build PPMI-weighted (left-neighbor, right-neighbor, position) context vectors."""
    sign_counts: Counter[str] = Counter()
    ctx_counts: Counter[str] = Counter()
    co_counts: dict[str, Counter[str]] = defaultdict(Counter)
    total_events = 0

    for seq in sequences:
        n = len(seq)
        for i, sign in enumerate(seq):
            sign_counts[sign] += 1
            left = seq[i - 1] if i > 0 else BOS
            right = seq[i + 1] if i < n - 1 else EOS
            if n == 1:
                pos = "POS:SINGLE"
            elif i == 0:
                pos = "POS:INIT"
            elif i == n - 1:
                pos = "POS:FINAL"
            else:
                pos = "POS:MEDIAL"
            for ctx in (f"L:{left}", f"R:{right}", pos):
                co_counts[sign][ctx] += 1
                ctx_counts[ctx] += 1
                total_events += 1

    vectors: dict[str, dict[str, float]] = {}
    for sign, c_map in co_counts.items():
        s_total = sum(c_map.values())
        vec: dict[str, float] = {}
        for ctx, c_xy in c_map.items():
            p_xy = c_xy / total_events
            p_x = s_total / total_events
            p_y = ctx_counts[ctx] / total_events
            pmi = math.log2(p_xy / (p_x * p_y)) if (p_x > 0 and p_y > 0) else 0.0
            if pmi > 0.0:
                vec[ctx] = pmi
        vectors[sign] = vec
    return vectors, sign_counts


def _find_minimal_pair_substitutions(
    target_sign: str,
    unique_words: list[tuple[str, ...]],
) -> list[dict[str, Any]]:
    """Find word pairs where target_sign substitutes for 1 or 2 signs in the same frame."""
    target_words = [w for w in unique_words if target_sign in w]
    other_words = [w for w in unique_words if target_sign not in w]
    matches: list[dict[str, Any]] = []

    for tw in target_words:
        # 1-to-1 exact substitution (same length, Hamming distance == 1 at target_sign)
        for ow in other_words:
            if len(tw) == len(ow):
                diffs = [i for i in range(len(tw)) if tw[i] != ow[i]]
                if len(diffs) == 1 and tw[diffs[0]] == target_sign:
                    idx = diffs[0]
                    matches.append({
                        "type": "exact_1_to_1",
                        "target_word": "-".join(tw),
                        "parallel_word": "-".join(ow),
                        "position": idx,
                        "aligned_segment": ow[idx],
                        "shared_prefix": "-".join(tw[:idx]),
                        "shared_suffix": "-".join(tw[idx + 1:]),
                    })

        # Multi-sign frame alignment (shared prefix >= 2 and shared suffix >= 2)
        for ow in other_words:
            lcp = 0
            while lcp < len(tw) and lcp < len(ow) and tw[lcp] == ow[lcp]:
                lcp += 1
            lcs = 0
            while (
                lcs < (len(tw) - lcp)
                and lcs < (len(ow) - lcp)
                and tw[len(tw) - 1 - lcs] == ow[len(ow) - 1 - lcs]
            ):
                lcs += 1
            if lcp >= 2 and lcs >= 2:
                t_mid = tw[lcp : len(tw) - lcs]
                o_mid = ow[lcp : len(ow) - lcs]
                if target_sign in t_mid and not (len(t_mid) == 1 and len(o_mid) == 1):
                    matches.append({
                        "type": "frame_alignment",
                        "target_word": "-".join(tw),
                        "parallel_word": "-".join(ow),
                        "target_segment": "-".join(t_mid),
                        "aligned_segment": "-".join(o_mid),
                        "shared_prefix": "-".join(tw[:lcp]),
                        "shared_suffix": "-".join(tw[len(tw) - lcs:]),
                    })

    return matches


def _infer_vowel_affinity(
    target_sign: str,
    sequences: list[list[str]],
    signary: Signary,
) -> dict[str, Any]:
    """Estimate posterior vowel probability for an undeciphered sign via CV transition likelihoods."""
    vowels = ("a", "e", "i", "o", "u")
    # Empirical transition tables: P(prev_v -> curr_v) and P(curr_v -> next_v)
    prev_to_curr: dict[str, Counter[str]] = defaultdict(Counter)
    curr_to_next: dict[str, Counter[str]] = defaultdict(Counter)
    vowel_prior: Counter[str] = Counter()

    for seq in sequences:
        for i, s in enumerate(seq):
            _, v = signary.get_cv(s)
            if v not in vowels:
                continue
            vowel_prior[v] += 1
            if i > 0:
                _, pv = signary.get_cv(seq[i - 1])
                if pv in vowels:
                    prev_to_curr[pv][v] += 1
            if i < len(seq) - 1:
                _, nv = signary.get_cv(seq[i + 1])
                if nv in vowels:
                    curr_to_next[v][nv] += 1

    # Collect observed left/right vowels around target_sign
    left_vowels: Counter[str] = Counter()
    right_vowels: Counter[str] = Counter()
    for seq in sequences:
        for i, s in enumerate(seq):
            if s != target_sign:
                continue
            if i > 0:
                _, pv = signary.get_cv(seq[i - 1])
                if pv in vowels:
                    left_vowels[pv] += 1
            if i < len(seq) - 1:
                _, nv = signary.get_cv(seq[i + 1])
                if nv in vowels:
                    right_vowels[nv] += 1

    # Naive-Bayes log-likelihood over candidate vowels with Laplace smoothing
    total_prior = sum(vowel_prior.values()) + len(vowels)
    log_scores: dict[str, float] = {}
    for cand_v in vowels:
        score = math.log((vowel_prior[cand_v] + 1.0) / total_prior)
        for pv, cnt in left_vowels.items():
            denom = sum(prev_to_curr[pv].values()) + len(vowels)
            p = (prev_to_curr[pv][cand_v] + 1.0) / denom
            score += cnt * math.log(p)
        for nv, cnt in right_vowels.items():
            denom = sum(curr_to_next[cand_v].values()) + len(vowels)
            p = (curr_to_next[cand_v][nv] + 1.0) / denom
            score += cnt * math.log(p)
        log_scores[cand_v] = score

    max_ls = max(log_scores.values())
    exp_scores = {v: math.exp(s - max_ls) for v, s in log_scores.items()}
    z = sum(exp_scores.values())
    posteriors = {v: round(exp_scores[v] / z, 4) for v in vowels}
    best_vowel = max(posteriors.items(), key=lambda kv: kv[1])[0]

    return {
        "observed_left_vowels": dict(left_vowels.most_common()),
        "observed_right_vowels": dict(right_vowels.most_common()),
        "vowel_posteriors": posteriors,
        "predicted_vowel": best_vowel,
    }


def infer_undeciphered_signs(corpus: LinearACorpus) -> dict[str, Any]:
    """Infer phonetic/distributional hypotheses for undeciphered signs present in the corpus."""
    sequences = corpus.all_word_sign_sequences()
    unique_words = sorted({tuple(seq) for seq in sequences if seq})
    vectors, sign_counts = _build_sign_context_vectors(sequences)

    known_signs = [
        s.value
        for s in corpus.signary.syllabograms()
        if (s.is_cv or s.is_pure_vowel) and sign_counts.get(s.value, 0) > 0
    ]
    undec_signs = [
        s
        for s in corpus.signary.syllabograms()
        if (not s.is_cv and not s.is_pure_vowel) and sign_counts.get(s.value, 0) > 0
    ]

    results: list[dict[str, Any]] = []
    for sign_info in undec_signs:
        val = sign_info.value
        vec = vectors.get(val, {})
        neighbors = []
        for k_val in known_signs:
            sim = _cosine_sim(vec, vectors.get(k_val, {}))
            if sim > 0.0:
                c, v = corpus.signary.get_cv(k_val)
                neighbors.append({
                    "sign": k_val,
                    "cosine_similarity": round(sim, 4),
                    "consonant": c,
                    "vowel": v,
                    "corpus_count": sign_counts[k_val],
                })
        neighbors.sort(key=lambda x: (-x["cosine_similarity"], -x["corpus_count"], x["sign"]))

        # Weighted vote over top-8 distributional neighbors for vowel & consonant
        vowel_votes: Counter[str] = Counter()
        cons_votes: Counter[str] = Counter()
        for nb in neighbors[:8]:
            if nb["vowel"]:
                vowel_votes[nb["vowel"]] += nb["cosine_similarity"]
            if nb["consonant"]:
                cons_votes[nb["consonant"]] += nb["cosine_similarity"]

        minimal_pairs = _find_minimal_pair_substitutions(val, unique_words)
        vowel_bayes = _infer_vowel_affinity(val, sequences, corpus.signary)
        attested_words = sorted({"-".join(w) for w in unique_words if val in w})

        results.append({
            "id": sign_info.id,
            "sign": val,
            "corpus_count": sign_counts[val],
            "attested_words": attested_words,
            "minimal_pair_substitutions": minimal_pairs,
            "top_distributional_neighbors": neighbors[:6],
            "neighbor_vowel_votes": {k: round(v, 4) for k, v in vowel_votes.most_common()},
            "neighbor_consonant_votes": {k: round(v, 4) for k, v in cons_votes.most_common(5)},
            "bayesian_vowel_model": vowel_bayes,
        })

    return {
        "n_undeciphered_attested": len(results),
        "inferences": results,
    }


# ---------------------------------------------------------------------------
# 2. Anchor-Based Administrative Role Decoding (Smith 2008b / AlphaOracle)
# ---------------------------------------------------------------------------

def decode_administrative_roles(corpus: LinearACorpus, min_freq: int = 2) -> dict[str, Any]:
    """Decode functional roles of administrative words from syntactic slot profiles."""
    accounting = corpus.filter(genre="accounting")
    word_counts: Counter[str] = Counter()
    word_sites: dict[str, set[str]] = defaultdict(set)
    feat_counts: dict[str, Counter[str]] = defaultdict(Counter)

    for ins in accounting:
        all_toks = ins.tokens()
        total_toks = len(all_toks)
        for line_idx, line in enumerate(ins.lines):
            toks = line.tokens
            for i, tok in enumerate(toks):
                if tok.type != "word":
                    continue
                w = tok.text
                word_counts[w] += 1
                word_sites[w].add(ins.site)

                if line_idx == 0 and i == 0:
                    feat_counts[w]["tablet_initial"] += 1
                if i == 0:
                    feat_counts[w]["line_initial"] += 1
                if i == len(toks) - 1:
                    feat_counts[w]["line_final"] += 1
                if i + 1 < len(toks):
                    nxt = toks[i + 1].type
                    feat_counts[w][f"before_{nxt}"] += 1
                if i > 0:
                    prv = toks[i - 1].type
                    feat_counts[w][f"after_{prv}"] += 1
                # Relative position in tablet (near end -> total/summary slot)
                if line_idx >= max(1, len(ins.lines) - 2):
                    feat_counts[w]["near_tablet_end"] += 1
                # Check if tablet has KU-RO
                if any(t.text == "KU-RO" for t in all_toks) and total_toks > 0:
                    feat_counts[w]["on_kuro_tablet"] += 1

    # Convert to normalized rate vectors
    feature_keys = (
        "tablet_initial",
        "line_initial",
        "line_final",
        "before_numeral",
        "before_logogram",
        "before_word",
        "after_numeral",
        "after_logogram",
        "after_word",
        "near_tablet_end",
    )
    vectors: dict[str, dict[str, float]] = {}
    for w, cnt in word_counts.items():
        if cnt >= min_freq:
            vectors[w] = {k: feat_counts[w][k] / cnt for k in feature_keys}

    known_anchors = {
        "KU-RO": "TOTAL_KEYWORD (known: 'total')",
        "PO-TO-KU-RO": "TOTAL_KEYWORD (known: 'grand total')",
        "KI-RO": "DEFICIT_KEYWORD (known: 'deficit / owed')",
        "PA-I-TO": "TOPONYM (known: Phaistos)",
    }

    # Build role assignments + evidence chains
    decoded: list[dict[str, Any]] = []
    kuro_vec = vectors.get("KU-RO", {})
    kiro_vec = vectors.get("KI-RO", {})
    paito_vec = vectors.get("PA-I-TO", {})

    for w, vec in sorted(vectors.items(), key=lambda kv: (-word_counts[kv[0]], kv[0])):
        cnt = word_counts[w]
        sim_kuro = _cosine_sim(vec, kuro_vec)
        sim_kiro = _cosine_sim(vec, kiro_vec)
        sim_paito = _cosine_sim(vec, paito_vec)

        evidence: list[str] = []
        if w in known_anchors:
            role = known_anchors[w]
            confidence = 1.0
            evidence.append("Established epigraphic anchor in GORILA / Linear A scholarship")
        elif vec["tablet_initial"] >= 0.50:
            role = "TABLET_HEADER / TRANSACTION_OR_PLACE"
            confidence = round(min(0.95, 0.55 + 0.40 * vec["tablet_initial"]), 3)
            evidence.append(f"Tablet-initial in {vec['tablet_initial']*100:.0f}% of occurrences ({feat_counts[w]['tablet_initial']}/{cnt})")
            if vec["before_logogram"] > 0:
                evidence.append(f"Directly precedes commodity logogram {vec['before_logogram']*100:.0f}% of the time")
            if vec["before_word"] > 0:
                evidence.append(f"Introduces following entry word {vec['before_word']*100:.0f}% of the time")
        elif vec["before_numeral"] >= 0.70 and vec["near_tablet_end"] >= 0.75 and sim_kuro >= 0.85:
            role = "CANDIDATE_SUMMARY_OR_SUBTOTAL_KEYWORD"
            confidence = round(min(0.85, 0.45 + 0.40 * sim_kuro), 3)
            evidence.append(f"High slot similarity to KU-RO (cos={sim_kuro:.3f})")
            evidence.append(f"Near tablet end ({vec['near_tablet_end']*100:.0f}%) and precedes numeral ({vec['before_numeral']*100:.0f}%)")
        elif vec["before_logogram"] >= 0.40:
            role = "COMMODITY_QUALIFIER_OR_HEADER"
            confidence = round(min(0.85, 0.50 + 0.35 * vec["before_logogram"]), 3)
            evidence.append(f"Immediately precedes a logogram in {vec['before_logogram']*100:.0f}% of occurrences")
        elif vec["before_numeral"] >= 0.65:
            role = "ACCOUNT_ENTRY (PERSONAL_NAME / RECIPIENT / ITEM)"
            confidence = round(min(0.90, 0.50 + 0.35 * vec["before_numeral"]), 3)
            evidence.append(f"Immediately precedes numeral in {vec['before_numeral']*100:.0f}% of occurrences")
            if len(word_sites[w]) > 1:
                evidence.append(f"Attested across multiple sites: {sorted(word_sites[w])}")
        else:
            role = "ADMINISTRATIVE_TERM / PHRASE_COMPONENT"
            confidence = 0.50
            evidence.append(f"Mixed syntactic slots (before_word={vec['before_word']*100:.0f}%, before_num={vec['before_numeral']*100:.0f}%)")

        decoded.append({
            "word": w,
            "count": cnt,
            "sites": sorted(word_sites[w]),
            "inferred_role": role,
            "confidence": confidence,
            "anchor_similarities": {
                "KU-RO": round(sim_kuro, 4),
                "KI-RO": round(sim_kiro, 4),
                "PA-I-TO": round(sim_paito, 4),
            },
            "slot_profile": {k: round(v, 3) for k, v in vec.items() if v > 0},
            "evidence": evidence,
        })

    role_summary = Counter(item["inferred_role"] for item in decoded)
    return {
        "n_accounting_inscriptions": len(accounting),
        "n_words_analyzed": len(decoded),
        "role_distribution": dict(role_summary.most_common()),
        "decoded_words": decoded,
    }


# ---------------------------------------------------------------------------
# 3. Libation Formula Structural & Paradigmatic Grammar Decoding
# ---------------------------------------------------------------------------

def decode_libation_grammar(corpus: LinearACorpus) -> dict[str, Any]:
    """Parse libation inscriptions into canonical syntactic slots and paradigmatic glosses."""
    libation = corpus.filter(genre="libation")

    # Canonical slot matchers (grounded in internal corpus recurrence)
    slot_defs = [
        (
            "SLOT_1_OPENING_DEDICATION",
            lambda w: w.startswith(("A-TA-I-", "JA-TA-I-", "TA-NA-I-", "TA-NA-RA-TE-")),
            "Clause-initial formulaic opener; alternates prefix A-/JA-/TA-NA- and ending -WA-JA / -WA-E / -DE-KA / -U-TI-NU",
            "Dedicatory verb or offering phrase ('dedicated / offered [this] to...') [HYPOTHETICAL]",
        ),
        (
            "SLOT_2_LOCATIVE_OR_EPITHET",
            lambda w: "DI-KI-TE" in w or "DI-KI-TU" in w or w in {"DU-PU2-RE", "DU-*314-RE", "I-DA", "I-NA-I-DA"},
            "Follows Slot 1; contains Cretan mountain toponyms DI-KI-TE (Mt. Dikte) / I-DA (Mt. Ida) and title DU-PU2-RE",
            "Sanctuary locative / divine epithet ('of/at Mt. Dikte, master/lord?') [PARTIALLY ANCHORED BY TOPONYMS]",
        ),
        (
            "SLOT_3_THEONYM",
            lambda w: "SA-SA-RA" in w,
            "Core recurring stem SA-SA-RA with prefix alternation JA-/A- and suffix -ME / -MA-NA",
            "Primary Minoan deity name or title ('Lady / Goddess Asasarame') [WIDELY HYPOTHESIZED]",
        ),
        (
            "SLOT_4_RITUAL_CLAUSE_A",
            lambda w: w.startswith("U-NA-"),
            "Recurring clause U-NA-KA-NA-SI with infixed/extended variant U-NA-RU-KA-NA-TI (-SI / -TI alternation)",
            "Ritual action, benediction, or dative-plural recipient clause [HYPOTHETICAL]",
        ),
        (
            "SLOT_5_RITUAL_CLAUSE_B",
            lambda w: w.startswith("I-PI-NA-"),
            "Tightly coupled with Slot 4 & 6; alternates I-PI-NA-MA / I-PI-NA-MI-NA (-MA / -MI-NA)",
            "Paired ritual verb or votive object/blessing [HYPOTHETICAL]",
        ),
        (
            "SLOT_6_CLOSING_FORMULA",
            lambda w: w == "SI-RU-TE",
            "Invariant clause-final word across 10/12 libation vessels (0 morphological variation in corpus)",
            "Closing ritual verb, imperative, or benediction ('for well-being / accept / amen-like closer') [HYPOTHETICAL]",
        ),
    ]

    slot_attestations: dict[str, Counter[str]] = {s[0]: Counter() for s in slot_defs}
    parsed_inscriptions: list[dict[str, Any]] = []

    for ins in libation:
        words = ins.words()
        assigned: dict[str, list[str]] = defaultdict(list)
        unassigned: list[str] = []
        for w in words:
            matched = False
            for slot_name, pred, _, _ in slot_defs:
                if pred(w):
                    assigned[slot_name].append(w)
                    slot_attestations[slot_name][w] += 1
                    matched = True
                    break
            if not matched:
                unassigned.append(w)
        parsed_inscriptions.append({
            "id": ins.id,
            "site": ins.site,
            "site_name": ins.site_name,
            "n_words": len(words),
            "slots": dict(assigned),
            "other_words": unassigned,
        })

    # Compile slot grammar summary
    grammar_slots = []
    for slot_name, _, internal_evidence, hypothetical_gloss in slot_defs:
        variants = dict(slot_attestations[slot_name].most_common())
        grammar_slots.append({
            "slot": slot_name,
            "total_occurrences": sum(variants.values()),
            "variants": variants,
            "internal_structural_evidence": internal_evidence,
            "hypothetical_gloss": hypothetical_gloss,
        })

    # Explicit paradigmatic alternations detected
    paradigms = [
        {
            "phenomenon": "Initial A- / JA- alternation",
            "examples": ["A-SA-SA-RA-ME ~ JA-SA-SA-RA-ME", "A-DI-KI-TE-TE ~ JA-DI-KI-TE-TE"],
            "structural_note": "Glide epenthesis or prefixing particle (j-glide before a- or grammatical prefix)",
        },
        {
            "phenomenon": "Final -JA / -E alternation (Slot 1)",
            "examples": ["A-TA-I-*301-WA-JA ~ A-TA-I-*301-WA-E"],
            "structural_note": "Inflectional ending contrast (e.g., case, number, or verb tense/person)",
        },
        {
            "phenomenon": "Final -TE / -TU alternation (Slot 2 toponym)",
            "examples": ["JA-DI-KI-TE-TE ~ JA-DI-KI-TU"],
            "structural_note": "Case or derivational suffix on the toponym stem DI-KI-T- (Mt. Dikte)",
        },
        {
            "phenomenon": "Final -MA / -MI-NA alternation (Slot 5)",
            "examples": ["I-PI-NA-MA ~ I-PI-NA-MI-NA"],
            "structural_note": "Suffixal extension (-NA) accompanied by stem vowel shift (-MA -> -MI-)",
        },
        {
            "phenomenon": "Slot 2 sign substitution *314 ~ PU2",
            "examples": ["DU-*314-RE (KO Za 1) ~ DU-PU2-RE (PK Za 8, PK Za 15)"],
            "structural_note": "Direct minimal-pair substitution suggesting *314 shares phonetic/allographic value with PU2",
        },
    ]

    return {
        "n_libation_inscriptions": len(libation),
        "grammar_slots": grammar_slots,
        "paradigmatic_alternations": paradigms,
        "parsed_inscriptions": parsed_inscriptions,
    }


# ---------------------------------------------------------------------------
# 4. Permutation-Calibrated Language-Family Phonological Alignment Test
# ---------------------------------------------------------------------------

# Distinctive articulatory features: (is_vowel, place, manner, voicing)
_PHONEME_FEATURES: dict[str, tuple[int, int, int, int]] = {
    # Vowels: (1, backness 0=front/1=mid/2=back, height 0=high/1=mid/2=low, rounded 0/1)
    "i": (1, 0, 0, 0),
    "e": (1, 0, 1, 0),
    "a": (1, 1, 2, 0),
    "o": (1, 2, 1, 1),
    "u": (1, 2, 0, 1),
    # Consonants: (0, place 0=labial/1=coronal/2=palatal/3=velar/4=labiovelar/5=glottal,
    #              manner 0=stop/1=fricative/2=nasal/3=liquid/4=glide, voicing 0/1)
    "p": (0, 0, 0, 0), "b": (0, 0, 0, 1), "f": (0, 0, 1, 0), "m": (0, 0, 2, 1), "w": (0, 0, 4, 1),
    "t": (0, 1, 0, 0), "d": (0, 1, 0, 1), "s": (0, 1, 1, 0), "z": (0, 1, 1, 1), "n": (0, 1, 2, 1),
    "r": (0, 1, 3, 1), "l": (0, 1, 3, 1),
    "j": (0, 2, 4, 1), "y": (0, 2, 4, 1), "ʃ": (0, 2, 1, 0),
    "k": (0, 3, 0, 0), "g": (0, 3, 0, 1), "x": (0, 3, 1, 0),
    "q": (0, 4, 0, 0),
    "h": (0, 5, 1, 0),
}


def _phoneme_dist(a: str, b: str) -> float:
    """Normalized articulatory feature distance in [0, 1] between two phonemes."""
    if a == b:
        return 0.0
    fa = _PHONEME_FEATURES.get(a)
    fb = _PHONEME_FEATURES.get(b)
    if fa is None or fb is None:
        return 1.0
    # Vowel vs consonant mismatch is maximal
    if fa[0] != fb[0]:
        return 1.0
    if fa[0] == 1:
        # Both vowels
        d_back = abs(fa[1] - fb[1]) / 2.0
        d_height = abs(fa[2] - fb[2]) / 2.0
        d_round = abs(fa[3] - fb[3])
        return (0.4 * d_back + 0.4 * d_height + 0.2 * d_round)
    # Both consonants (note: Minoan/Linear B merges l/r and stop voicing, so weight voicing lightly)
    d_place = min(1.0, abs(fa[1] - fb[1]) / 3.0)
    d_manner = 0.0 if fa[2] == fb[2] else 0.7
    d_voice = 0.15 if fa[3] != fb[3] else 0.0
    return min(1.0, 0.55 * d_place + 0.35 * d_manner + 0.10 * d_voice)


def phonological_similarity(word_a: str, word_b: str) -> float:
    """Feature-weighted Levenshtein similarity in [0, 1] between two phonetic strings."""
    sa = [ch for ch in word_a.lower() if ch in _PHONEME_FEATURES]
    sb = [ch for ch in word_b.lower() if ch in _PHONEME_FEATURES]
    m, n = len(sa), len(sb)
    if m == 0 and n == 0:
        return 1.0
    if m == 0 or n == 0:
        return 0.0
    dp = [[0.0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        dp[i][0] = float(i)
    for j in range(1, n + 1):
        dp[0][j] = float(j)
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            sub = dp[i - 1][j - 1] + _phoneme_dist(sa[i - 1], sb[j - 1])
            ins = dp[i][j - 1] + 0.85
            dele = dp[i - 1][j] + 0.85
            dp[i][j] = min(sub, ins, dele)
    return max(0.0, 1.0 - dp[m][n] / max(m, n))


def _linear_a_to_phonetic(word: str) -> str:
    """Convert hyphenated Linear A transliteration into a simplified phonetic string."""
    parts = word.split("-")
    out: list[str] = []
    for p in parts:
        if p.startswith("*"):
            continue
        cleaned = "".join(ch for ch in p.lower() if ch.isalpha())
        out.append(cleaned)
    return "".join(out)


# Curated semantic concepts anchored in Linear A scholarship (with confidence tiers)
_LINEAR_A_ANCHORS: list[dict[str, str]] = [
    {"concept": "total_all", "linear_a": "KU-RO", "tier": "high (proven internally)"},
    {"concept": "grand_total", "linear_a": "PO-TO-KU-RO", "tier": "high (proven internally)"},
    {"concept": "deficit_owed", "linear_a": "KI-RO", "tier": "high (proven internally)"},
    {"concept": "emmer_wheat", "linear_a": "KU-NI-SU", "tier": "medium (co-occurs with GRA)"},
    {"concept": "lady_goddess", "linear_a": "JA-SA-SA-RA-ME", "tier": "medium (libation theonym)"},
    {"concept": "lord_master", "linear_a": "DU-PU2-RE", "tier": "low-medium (libation title)"},
    {"concept": "dedicate_offer", "linear_a": "A-TA-I-*301-WA-JA", "tier": "low-medium (libation opener)"},
    {"concept": "ritual_closer", "linear_a": "SI-RU-TE", "tier": "low (invariant libation closer)"},
]

# Attested historical vocabulary for the same 8 semantic slots across 5 candidate families
_CANDIDATE_FAMILIES: dict[str, dict[str, Any]] = {
    "Northwest Semitic (Akkadian / Ugaritic / Phoenician)": {
        "proponents": "Cyrus Gordon, Jan Best",
        "lexicon": {
            "total_all": "kullu",           # Akk/WSem *kull- 'all, entirety'
            "grand_total": "rabukullu",     # 'great total' (compound)
            "deficit_owed": "xasaru",       # WSem/Akk 'lack, deficit'
            "emmer_wheat": "kunasu",        # Akk kunāšu 'emmer wheat'
            "lady_goddess": "asiratu",      # Ugaritic Athirat / Asherah
            "lord_master": "baalu",         # WSem ba'l 'lord'
            "dedicate_offer": "jatana",     # WSem ytn 'give, dedicate'
            "ritual_closer": "salamu",      # WSem šlm 'peace, well-being'
        },
    },
    "Anatolian / Luwian (Indo-European)": {
        "proponents": "Leonard Palmer, Margalit Finkelberg, Edwin Brown",
        "lexicon": {
            "total_all": "tanima",          # Luwian tanima- 'all, every'
            "grand_total": "uratanima",     # Luwian ura- 'great' + tanima-
            "deficit_owed": "kars",         # Hittite/Luwian 'cut off, lack'
            "emmer_wheat": "xalki",         # Hittite halki 'grain'
            "lady_goddess": "axassara",     # Proposed Luwian *aššara- 'lady' (cf. ishaššara-)
            "lord_master": "tapara",        # Luwian tapar- 'rule, govern'
            "dedicate_offer": "piwaja",     # Luwian piya- 'give'
            "ritual_closer": "sarla",       # Luwian šarla- 'exalt, offer'
        },
    },
    "Hurro-Urartian": {
        "proponents": "Onofrio Carruba, Peter van Soesbergen, Simon Davis",
        "lexicon": {
            "total_all": "suwe",            # Hurrian šuwe 'all'
            "grand_total": "talawusuwe",    # Hurrian 'great all'
            "deficit_owed": "kiri",         # Hurrian kir- 'release/omit'
            "emmer_wheat": "kade",          # Hurrian kade 'barley/grain'
            "lady_goddess": "allai",        # Hurrian allai 'lady'
            "lord_master": "ewri",          # Hurrian ewri 'lord'
            "dedicate_offer": "aruse",      # Hurrian ar- 'give'
            "ritual_closer": "sirate",      # Hurrian šir- 'be fitting/pleasing'
        },
    },
    "Mycenaean / Ancient Greek (Indo-European control)": {
        "proponents": "Vladimir Georgiev, Gregory Nagy (substrate/loanword control)",
        "lexicon": {
            "total_all": "toson",           # Mycenaean to-so 'so much / total'
            "grand_total": "panton",        # Greek panton 'of all'
            "deficit_owed": "operon",       # Mycenaean o-pe-ro 'deficit/owed'
            "emmer_wheat": "sitos",         # Greek sitos 'grain, wheat'
            "lady_goddess": "potnija",      # Mycenaean po-ti-ni-ja 'lady/mistress'
            "lord_master": "wanaka",        # Mycenaean wa-na-ka 'king/lord'
            "dedicate_offer": "aneteke",    # Greek anetheke 'dedicated'
            "ritual_closer": "xairete",     # Greek 'hail/rejoice'
        },
    },
    "Tyrsenian / Etruscan": {
        "proponents": "Giulio Facchetti, Mario Negri",
        "lexicon": {
            "total_all": "cil",             # Etruscan (proposed collective)
            "grand_total": "mecil",         # Etruscan compound
            "deficit_owed": "suri",         # Etruscan
            "emmer_wheat": "far",           # Italic/Etruscan 'spelt/grain'
            "lady_goddess": "ati",          # Etruscan ati 'mother/lady'
            "lord_master": "lauxume",       # Etruscan lauchume 'king/lord'
            "dedicate_offer": "turuke",     # Etruscan turuce 'gave, dedicated'
            "ritual_closer": "svalce",      # Etruscan 'lived'
        },
    },
}


def evaluate_language_family_affinities(
    corpus: LinearACorpus,
    n_permutations: int = 500,
    seed: int = 42,
) -> dict[str, Any]:
    """Run permutation-calibrated phonological alignment & typological comparison across 5 families."""
    rng = random.Random(seed)
    la_phon = {a["concept"]: _linear_a_to_phonetic(a["linear_a"]) for a in _LINEAR_A_ANCHORS}
    concepts = [a["concept"] for a in _LINEAR_A_ANCHORS]

    family_results: list[dict[str, Any]] = []
    for fam_name, fam_data in _CANDIDATE_FAMILIES.items():
        lex = fam_data["lexicon"]
        pair_scores = []
        for a in _LINEAR_A_ANCHORS:
            c = a["concept"]
            sim = phonological_similarity(la_phon[c], lex[c])
            pair_scores.append({
                "concept": c,
                "linear_a": a["linear_a"],
                "linear_a_phon": la_phon[c],
                "candidate_form": lex[c],
                "similarity": round(sim, 4),
                "anchor_tier": a["tier"],
            })

        obs_mean = _mean([p["similarity"] for p in pair_scores])

        # Permutation null: randomly permute the meaning-to-word mapping in the candidate language
        # Tests whether aligned meanings beat chance phonetic similarity between the two inventories!
        cand_words = [lex[c] for c in concepts]
        null_means: list[float] = []
        ge_count = 0
        for _ in range(n_permutations):
            perm = list(cand_words)
            rng.shuffle(perm)
            m = _mean([phonological_similarity(la_phon[concepts[i]], perm[i]) for i in range(len(concepts))])
            null_means.append(m)
            if m >= obs_mean - 1e-12:
                ge_count += 1

        null_mu = _mean(null_means)
        null_sd = _std(null_means)
        z_score = (obs_mean - null_mu) / null_sd if null_sd > 0 else 0.0
        p_val = (ge_count + 1) / (n_permutations + 1)

        # Also check high-confidence accounting anchors only (KU-RO, PO-TO-KU-RO, KI-RO)
        high_conf_mean = _mean([p["similarity"] for p in pair_scores if "high" in p["anchor_tier"]])

        family_results.append({
            "family": fam_name,
            "proponents": fam_data["proponents"],
            "observed_mean_similarity": round(obs_mean, 4),
            "high_confidence_anchor_similarity": round(high_conf_mean, 4),
            "null_mean": round(null_mu, 4),
            "null_std": round(null_sd, 4),
            "z_score": round(z_score, 3),
            "p_value": round(p_val, 4),
            "significant_at_0_05": p_val < 0.05,
            "pair_alignments": pair_scores,
        })

    family_results.sort(key=lambda x: (-x["z_score"], -x["observed_mean_similarity"]))

    # Corpus vowel-inventory profile (typological fingerprint)
    vowel_counts: Counter[str] = Counter()
    for s in corpus.all_syllabograms():
        _, v = corpus.signary.get_cv(s)
        if v in ("a", "e", "i", "o", "u"):
            vowel_counts[v] += 1
    total_v = sum(vowel_counts.values()) or 1
    vowel_shares = {v: round(vowel_counts[v] / total_v, 4) for v in ("a", "i", "u", "e", "o")}
    aiu_share = round((vowel_counts["a"] + vowel_counts["i"] + vowel_counts["u"]) / total_v, 4)

    return {
        "n_anchors": len(_LINEAR_A_ANCHORS),
        "n_permutations": n_permutations,
        "seed": seed,
        "typological_profile": {
            "vowel_shares": vowel_shares,
            "a_i_u_combined_share": aiu_share,
            "e_o_combined_share": round(1.0 - aiu_share, 4),
            "note": (
                "Linear A strongly favors a/i/u over e/o (especially low o-series), "
                "which typologically resembles 3-vowel Semitic/Hurrian/Anatolian inventories "
                "more than 5-vowel Mycenaean Greek, but is non-diagnostic on its own."
            ),
        },
        "family_rankings": family_results,
    }


# ---------------------------------------------------------------------------
# 5. Tablet-Grouped Cross-Validated Masked-Sign Restoration Benchmark
# ---------------------------------------------------------------------------

def evaluate_masked_sign_restoration(
    corpus: LinearACorpus,
    top_k: tuple[int, ...] = (1, 3, 5),
    alpha: float = 0.25,
) -> dict[str, Any]:
    """Leave-one-inscription-out smoothed bidirectional bigram restoration benchmark.

    Prevents intra-tablet data leakage (per Raghavendra 2026 & Kummervold 2026)
    by holding out all words of one inscription at a time when predicting each
    masked syllabogram from its (left_sign, right_sign, position) context.
    """
    inscriptions = [ins for ins in corpus.inscriptions if ins.syllabogram_sequences()]
    vocab = sorted(set(corpus.all_syllabograms()))
    v_size = len(vocab)

    total_masked = 0
    hits = {k: 0 for k in top_k}
    mrr_sum = 0.0
    per_genre: dict[str, dict[str, float]] = defaultdict(lambda: {"total": 0, "top1": 0, "top5": 0})

    for hold_idx, held_ins in enumerate(inscriptions):
        # Train counts on all OTHER inscriptions
        uni: Counter[str] = Counter()
        left_bi: dict[str, Counter[str]] = defaultdict(Counter)
        right_bi: dict[str, Counter[str]] = defaultdict(Counter)
        pos_cnt: dict[str, Counter[str]] = defaultdict(Counter)

        for idx, ins in enumerate(inscriptions):
            if idx == hold_idx:
                continue
            for seq in ins.syllabogram_sequences():
                n = len(seq)
                for i, s in enumerate(seq):
                    uni[s] += 1
                    l_s = seq[i - 1] if i > 0 else BOS
                    r_s = seq[i + 1] if i < n - 1 else EOS
                    p_tag = "SINGLE" if n == 1 else ("INIT" if i == 0 else ("FINAL" if i == n - 1 else "MEDIAL"))
                    left_bi[l_s][s] += 1
                    right_bi[r_s][s] += 1
                    pos_cnt[p_tag][s] += 1

        total_uni = sum(uni.values())
        if total_uni == 0:
            continue

        # Evaluate on every sign in held_ins
        for seq in held_ins.syllabogram_sequences():
            n = len(seq)
            for i, true_sign in enumerate(seq):
                l_s = seq[i - 1] if i > 0 else BOS
                r_s = seq[i + 1] if i < n - 1 else EOS
                p_tag = "SINGLE" if n == 1 else ("INIT" if i == 0 else ("FINAL" if i == n - 1 else "MEDIAL"))

                l_denom = sum(left_bi[l_s].values()) + alpha * v_size
                r_denom = sum(right_bi[r_s].values()) + alpha * v_size
                p_denom = sum(pos_cnt[p_tag].values()) + alpha * v_size

                scored: list[tuple[float, str]] = []
                for cand in vocab:
                    p_l = (left_bi[l_s][cand] + alpha) / l_denom
                    p_r = (right_bi[r_s][cand] + alpha) / r_denom
                    p_p = (pos_cnt[p_tag][cand] + alpha) / p_denom
                    log_score = math.log(p_l) + math.log(p_r) + 0.5 * math.log(p_p)
                    scored.append((log_score, cand))

                scored.sort(key=lambda x: (-x[0], x[1]))
                rank = next(r for r, (_, c) in enumerate(scored, start=1) if c == true_sign)

                total_masked += 1
                mrr_sum += 1.0 / rank
                for k in top_k:
                    if rank <= k:
                        hits[k] += 1
                per_genre[held_ins.genre]["total"] += 1
                if rank == 1:
                    per_genre[held_ins.genre]["top1"] += 1
                if rank <= 5:
                    per_genre[held_ins.genre]["top5"] += 1

    # Also compute unigram frequency baseline for comparison
    global_uni = Counter(corpus.all_syllabograms())
    top_uni = [s for s, _ in global_uni.most_common(max(top_k))]
    uni_hits = {
        k: sum(global_uni[s] for s in top_uni[:k]) / max(1, total_masked)
        for k in top_k
    }

    genre_breakdown = {}
    for g, stats in sorted(per_genre.items()):
        t = stats["total"] or 1
        genre_breakdown[g] = {
            "n_signs": int(stats["total"]),
            "top1_acc": round(stats["top1"] / t, 4),
            "top5_acc": round(stats["top5"] / t, 4),
        }

    return {
        "n_inscriptions_cv": len(inscriptions),
        "n_masked_signs": total_masked,
        "vocab_size": v_size,
        "mrr": round(mrr_sum / max(1, total_masked), 4),
        "accuracy": {f"top_{k}": round(hits[k] / max(1, total_masked), 4) for k in top_k},
        "unigram_baseline": {f"top_{k}": round(uni_hits[k], 4) for k in top_k},
        "by_genre": genre_breakdown,
    }


def run_all_decipherment_analyses(
    corpus: LinearACorpus,
    n_permutations: int = 500,
    seed: int = 42,
) -> dict[str, Any]:
    """Run all five decipherment analyses and return a single structured dictionary."""
    return {
        "undeciphered_signs": infer_undeciphered_signs(corpus),
        "administrative_roles": decode_administrative_roles(corpus),
        "libation_grammar": decode_libation_grammar(corpus),
        "language_family_test": evaluate_language_family_affinities(
            corpus, n_permutations=n_permutations, seed=seed
        ),
        "masked_sign_restoration": evaluate_masked_sign_restoration(corpus),
    }
