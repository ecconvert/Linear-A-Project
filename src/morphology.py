"""Morphological, positional, and cross-site lexical analyses for Linear A.

Implements:
1. Positional sign profiles (word-initial, medial, final frequencies with exact
   conservation: initial + medial + final == total for every sign) and
   word-boundary asymmetry (initial vs. final Shannon entropy & Gini index,
   calibrated with a within-word permutation null baseline).
2. Prefix, suffix, and stem-alternation discovery across the full corpus and
   dedicated structural alignment of the Minoan libation formula variants.
3. Cross-site and cross-genre lexical overlap, explicitly contrasting Hagia
   Triada (HT) administrative vocabulary against peak-sanctuary libation
   vocabulary (word Jaccard/overlap + syllabogram cosine similarity & JSD).
"""

from __future__ import annotations

import math
import random
from collections import Counter, defaultdict
from typing import Any

from src.analysis import shannon_entropy
from src.corpus import LinearACorpus


# ---------------------------------------------------------------------------
# 1. Positional sign profiles & word-boundary asymmetry
# ---------------------------------------------------------------------------


def gini_coefficient(counts: dict[Any, int]) -> float:
    """Compute the Gini index of concentration in [0, 1) for positive counts."""
    vals = sorted(v for v in counts.values() if v > 0)
    n = len(vals)
    total = sum(vals)
    if n <= 1 or total == 0:
        return 0.0
    weighted_sum = sum((i + 1) * v for i, v in enumerate(vals))
    return (2.0 * weighted_sum) / (n * total) - (n + 1.0) / n


def _boundary_asymmetry(sequences: list[list[str]]) -> dict[str, float]:
    """Compute word-initial vs. word-final entropy and Gini for multi-sign words (len >= 2)."""
    multi = [seq for seq in sequences if len(seq) >= 2]
    init_counts = Counter(seq[0] for seq in multi)
    final_counts = Counter(seq[-1] for seq in multi)

    h_init = shannon_entropy(init_counts)
    h_final = shannon_entropy(final_counts)
    g_init = gini_coefficient(init_counts)
    g_final = gini_coefficient(final_counts)
    return {
        "multi_sign_words": float(len(multi)),
        "initial_unique_signs": float(len(init_counts)),
        "final_unique_signs": float(len(final_counts)),
        "initial_entropy_bits": h_init,
        "final_entropy_bits": h_final,
        "entropy_diff_init_minus_final": h_init - h_final,
        "initial_gini": g_init,
        "final_gini": g_final,
        "gini_diff_init_minus_final": g_init - g_final,
    }


def compute_positional_profiles(
    corpus: LinearACorpus,
    *,
    n_permutations: int = 200,
    seed: int = 42,
) -> dict[str, Any]:
    """Compute initial/medial/final sign counts and word-boundary asymmetry.

    Partition convention (ensuring initial + medial + final == total for every sign):
    - For a word of length 1: the sole sign is counted in `initial` (and also tracked
      separately in `singleton` for diagnostics).
    - For a word of length >= 2: index 0 -> `initial`, index -1 -> `final`,
      all intermediate indices -> `medial`.
    """
    sequences = corpus.all_word_sign_sequences()
    initial: Counter[str] = Counter()
    medial: Counter[str] = Counter()
    final: Counter[str] = Counter()
    singleton: Counter[str] = Counter()
    total_counts: Counter[str] = Counter()

    for seq in sequences:
        m = len(seq)
        if m == 0:
            continue
        if m == 1:
            s = seq[0]
            initial[s] += 1
            singleton[s] += 1
            total_counts[s] += 1
        else:
            initial[seq[0]] += 1
            total_counts[seq[0]] += 1
            for s in seq[1:-1]:
                medial[s] += 1
                total_counts[s] += 1
            final[seq[-1]] += 1
            total_counts[seq[-1]] += 1

    profiles: dict[str, dict[str, Any]] = {}
    for sign in sorted(total_counts.keys()):
        tot = total_counts[sign]
        i_cnt = initial[sign]
        m_cnt = medial[sign]
        f_cnt = final[sign]
        profiles[sign] = {
            "total": tot,
            "initial": i_cnt,
            "medial": m_cnt,
            "final": f_cnt,
            "singleton": singleton[sign],
            "p_initial": round(i_cnt / tot, 6) if tot else 0.0,
            "p_medial": round(m_cnt / tot, 6) if tot else 0.0,
            "p_final": round(f_cnt / tot, 6) if tot else 0.0,
        }

    # Pure vowel positional distribution (a classic Linear A/B signature: pure vowels
    # are strongly enriched in word-initial position)
    pv_counts = {"initial": 0, "medial": 0, "final": 0, "total": 0}
    for sign, prof in profiles.items():
        info = corpus.signary.get(sign)
        if info is not None and info.is_pure_vowel:
            pv_counts["initial"] += prof["initial"]
            pv_counts["medial"] += prof["medial"]
            pv_counts["final"] += prof["final"]
            pv_counts["total"] += prof["total"]

    # Word-boundary asymmetry with within-word shuffle null calibration
    obs_asym = _boundary_asymmetry(sequences)
    rng = random.Random(seed)
    null_diffs: list[float] = []
    for _ in range(n_permutations):
        perm_seqs = []
        for seq in sequences:
            copy = list(seq)
            if len(copy) > 1:
                rng.shuffle(copy)
            perm_seqs.append(copy)
        null_diffs.append(_boundary_asymmetry(perm_seqs)["entropy_diff_init_minus_final"])

    null_mean = (sum(null_diffs) / len(null_diffs)) if null_diffs else 0.0
    null_std = (
        math.sqrt(sum((x - null_mean) ** 2 for x in null_diffs) / len(null_diffs))
        if null_diffs
        else 0.0
    )
    obs_diff = obs_asym["entropy_diff_init_minus_final"]
    z_score = (obs_diff - null_mean) / null_std if null_std > 1e-12 else 0.0
    p_two_sided = (
        (1 + sum(1 for x in null_diffs if abs(x) >= abs(obs_diff))) / (len(null_diffs) + 1)
        if null_diffs
        else 1.0
    )

    top_initial = sorted(
        ((s, p["initial"], p["p_initial"], p["total"]) for s, p in profiles.items() if p["initial"] > 0),
        key=lambda x: (-x[1], -x[2], x[0]),
    )[:12]
    top_final = sorted(
        ((s, p["final"], p["p_final"], p["total"]) for s, p in profiles.items() if p["final"] > 0),
        key=lambda x: (-x[1], -x[2], x[0]),
    )[:12]
    top_medial = sorted(
        ((s, p["medial"], p["p_medial"], p["total"]) for s, p in profiles.items() if p["medial"] > 0),
        key=lambda x: (-x[1], -x[2], x[0]),
    )[:12]

    return {
        "totals": {
            "total_occurrences": sum(total_counts.values()),
            "initial_occurrences": sum(initial.values()),
            "medial_occurrences": sum(medial.values()),
            "final_occurrences": sum(final.values()),
            "singleton_occurrences": sum(singleton.values()),
        },
        "pure_vowel_positions": {
            **pv_counts,
            "p_initial": round(pv_counts["initial"] / pv_counts["total"], 6) if pv_counts["total"] else 0.0,
            "p_medial": round(pv_counts["medial"] / pv_counts["total"], 6) if pv_counts["total"] else 0.0,
            "p_final": round(pv_counts["final"] / pv_counts["total"], 6) if pv_counts["total"] else 0.0,
        },
        "word_boundary_asymmetry": {
            "multi_sign_words": int(obs_asym["multi_sign_words"]),
            "initial_unique_signs": int(obs_asym["initial_unique_signs"]),
            "final_unique_signs": int(obs_asym["final_unique_signs"]),
            "initial_entropy_bits": round(obs_asym["initial_entropy_bits"], 6),
            "final_entropy_bits": round(obs_asym["final_entropy_bits"], 6),
            "entropy_diff_init_minus_final": round(obs_diff, 6),
            "initial_gini": round(obs_asym["initial_gini"], 6),
            "final_gini": round(obs_asym["final_gini"], 6),
            "gini_diff_init_minus_final": round(obs_asym["gini_diff_init_minus_final"], 6),
            "null_mean_entropy_diff": round(null_mean, 6),
            "null_std_entropy_diff": round(null_std, 6),
            "z_score": round(z_score, 4),
            "p_value_two_sided": round(p_two_sided, 6),
        },
        "top_initial_signs": [
            {"sign": s, "count": c, "p_initial": p, "total": t} for s, c, p, t in top_initial
        ],
        "top_medial_signs": [
            {"sign": s, "count": c, "p_medial": p, "total": t} for s, c, p, t in top_medial
        ],
        "top_final_signs": [
            {"sign": s, "count": c, "p_final": p, "total": t} for s, c, p, t in top_final
        ],
        "profiles": profiles,
    }


# ---------------------------------------------------------------------------
# 2. Prefix/suffix & stem-alternation discovery + libation formula alignment
# ---------------------------------------------------------------------------


def _longest_common_prefix(a: tuple[str, ...], b: tuple[str, ...]) -> tuple[str, ...]:
    k = 0
    limit = min(len(a), len(b))
    while k < limit and a[k] == b[k]:
        k += 1
    return a[:k]


def _longest_common_suffix(a: tuple[str, ...], b: tuple[str, ...]) -> tuple[str, ...]:
    k = 0
    limit = min(len(a), len(b))
    while k < limit and a[len(a) - 1 - k] == b[len(b) - 1 - k]:
        k += 1
    return a[len(a) - k :] if k > 0 else ()


def analyze_libation_formula_variants(corpus: LinearACorpus) -> dict[str, Any]:
    """Align libation inscriptions into canonical formula slots and extract attested variants."""
    lib_inscriptions = corpus.filter(genre="libation")

    slot_matchers: list[tuple[str, Any]] = [
        ("slot_1_opening", lambda w: "*301" in w or w.startswith("A-TA-I") or w.startswith("TA-NA-I")),
        ("slot_2_dikte_or_epithet", lambda w: "DI-KI-T" in w or "I-DA" in w),
        ("slot_3_theonym", lambda w: "SA-SA-RA" in w),
        ("slot_4_unakana", lambda w: w.startswith("U-NA") and "KA-NA" in w),
        ("slot_5_ipinami", lambda w: w.startswith("I-PI-NA")),
        ("slot_6_sirute", lambda w: w == "SI-RU-TE"),
    ]

    slot_variants: dict[str, Counter[str]] = {name: Counter() for name, _ in slot_matchers}
    slot_sites: dict[str, dict[str, list[str]]] = {
        name: defaultdict(list) for name, _ in slot_matchers
    }
    aligned_inscriptions: list[dict[str, Any]] = []

    for ins in lib_inscriptions:
        words = ins.words()
        row: dict[str, Any] = {
            "id": ins.id,
            "site": ins.site,
            "site_name": ins.site_name,
            "slots": {},
            "other_words": [],
        }
        for w in words:
            matched = False
            for slot_name, fn in slot_matchers:
                if fn(w):
                    slot_variants[slot_name][w] += 1
                    if ins.id not in slot_sites[slot_name][w]:
                        slot_sites[slot_name][w].append(ins.id)
                    row["slots"].setdefault(slot_name, []).append(w)
                    matched = True
                    break
            if not matched:
                row["other_words"].append(w)
        aligned_inscriptions.append(row)

    slots_summary = {}
    for slot_name, _ in slot_matchers:
        variants_list = [
            {
                "form": form,
                "count": cnt,
                "inscriptions": slot_sites[slot_name][form],
            }
            for form, cnt in sorted(slot_variants[slot_name].items(), key=lambda kv: (-kv[1], kv[0]))
        ]
        slots_summary[slot_name] = {
            "num_variants": len(variants_list),
            "total_attestations": sum(slot_variants[slot_name].values()),
            "variants": variants_list,
        }

    return {
        "num_libation_inscriptions": len(lib_inscriptions),
        "slots": slots_summary,
        "aligned_inscriptions": aligned_inscriptions,
    }


def discover_morphological_alternations(
    corpus: LinearACorpus,
    *,
    min_stem_length: int = 2,
) -> dict[str, Any]:
    """Discover prefix/suffix productivity, stem-alternation paradigms, and libation variants."""
    # Map unique word string -> tuple of signs
    word_to_seq: dict[str, tuple[str, ...]] = {}
    word_counts: Counter[str] = Counter()
    for tok in corpus.all_tokens("word"):
        word_counts[tok.text] += 1
        if tok.text not in word_to_seq and tok.signs:
            word_to_seq[tok.text] = tuple(tok.signs)

    unique_words = sorted(word_to_seq.keys())

    # 1. Suffix alternations: group words by maximal shared prefix of length >= min_stem_length
    prefix_groups: dict[tuple[str, ...], set[str]] = defaultdict(set)
    for i, w1 in enumerate(unique_words):
        s1 = word_to_seq[w1]
        for j in range(i + 1, len(unique_words)):
            w2 = unique_words[j]
            s2 = word_to_seq[w2]
            lcp = _longest_common_prefix(s1, s2)
            if len(lcp) >= min_stem_length:
                prefix_groups[lcp].add(w1)
                prefix_groups[lcp].add(w2)

    suffix_alternations: list[dict[str, Any]] = []
    for stem_tuple, members in sorted(
        prefix_groups.items(), key=lambda kv: (-len(kv[0]), -len(kv[1]), kv[0])
    ):
        stem_len = len(stem_tuple)
        forms = sorted(members)
        endings = sorted(
            {
                "-".join(word_to_seq[w][stem_len:]) if len(word_to_seq[w]) > stem_len else "∅"
                for w in forms
            }
        )
        suffix_alternations.append(
            {
                "stem": "-".join(stem_tuple),
                "stem_length": stem_len,
                "num_forms": len(forms),
                "forms": forms,
                "endings": endings,
            }
        )

    # 2. Prefix alternations: group words by maximal shared suffix of length >= min_stem_length
    suffix_groups: dict[tuple[str, ...], set[str]] = defaultdict(set)
    for i, w1 in enumerate(unique_words):
        s1 = word_to_seq[w1]
        for j in range(i + 1, len(unique_words)):
            w2 = unique_words[j]
            s2 = word_to_seq[w2]
            lcs = _longest_common_suffix(s1, s2)
            if len(lcs) >= min_stem_length:
                suffix_groups[lcs].add(w1)
                suffix_groups[lcs].add(w2)

    prefix_alternations: list[dict[str, Any]] = []
    for stem_tuple, members in sorted(
        suffix_groups.items(), key=lambda kv: (-len(kv[0]), -len(kv[1]), kv[0])
    ):
        stem_len = len(stem_tuple)
        forms = sorted(members)
        prefixes = sorted(
            {
                "-".join(word_to_seq[w][:-stem_len]) if len(word_to_seq[w]) > stem_len else "∅"
                for w in forms
            }
        )
        prefix_alternations.append(
            {
                "stem": "-".join(stem_tuple),
                "stem_length": stem_len,
                "num_forms": len(forms),
                "forms": forms,
                "prefixes": prefixes,
            }
        )

    # 3. Embedded/contiguous shared stems (length >= 2) capturing circumfix/infix families
    #    (e.g., SA-SA-RA, DI-KI-T*, KA-NA, I-PI-NA)
    subseq_to_words: dict[tuple[str, ...], set[str]] = defaultdict(set)
    for w, seq in word_to_seq.items():
        m = len(seq)
        for length in range(min_stem_length, m + 1):
            for start in range(m - length + 1):
                subseq_to_words[seq[start : start + length]].add(w)

    # Keep only maximal shared subsequences (prune sub-stems whose exact word set is
    # already covered by a strictly longer stem)
    candidate_stems = [
        (st, frozenset(ws)) for st, ws in subseq_to_words.items() if len(ws) >= 2
    ]
    candidate_stems.sort(key=lambda kv: (-len(kv[0]), -len(kv[1]), kv[0]))
    maximal_stems: list[dict[str, Any]] = []
    seen_wordsets: list[tuple[tuple[str, ...], frozenset[str]]] = []
    for st, ws in candidate_stems:
        # Skip if st is a contiguous sub-tuple of a longer stem with the exact same word set
        st_str = "-".join(st)
        is_sub = False
        for prev_st, prev_ws in seen_wordsets:
            if ws == prev_ws and st_str in "-".join(prev_st):
                is_sub = True
                break
        if not is_sub:
            seen_wordsets.append((st, ws))
            maximal_stems.append(
                {
                    "stem": st_str,
                    "stem_length": len(st),
                    "num_forms": len(ws),
                    "forms": sorted(ws),
                }
            )

    # 4. Candidate 1-sign and 2-sign prefixes & suffixes by type productivity (multi-sign words)
    prefix_1: Counter[str] = Counter()
    suffix_1: Counter[str] = Counter()
    prefix_2: Counter[str] = Counter()
    suffix_2: Counter[str] = Counter()
    for w, seq in word_to_seq.items():
        if len(seq) >= 2:
            prefix_1[seq[0]] += 1
            suffix_1[seq[-1]] += 1
        if len(seq) >= 3:
            prefix_2["-".join(seq[:2])] += 1
            suffix_2["-".join(seq[-2:])] += 1

    def _top_affixes(counter: Counter[str], limit: int = 12) -> list[dict[str, Any]]:
        return [
            {"affix": aff, "word_types": cnt}
            for aff, cnt in sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))[:limit]
        ]

    return {
        "unique_words_analyzed": len(unique_words),
        "candidate_prefixes_1sign": _top_affixes(prefix_1),
        "candidate_suffixes_1sign": _top_affixes(suffix_1),
        "candidate_prefixes_2sign": _top_affixes(prefix_2),
        "candidate_suffixes_2sign": _top_affixes(suffix_2),
        "suffix_alternations": suffix_alternations[:30],
        "prefix_alternations": prefix_alternations[:30],
        "shared_stem_families": maximal_stems[:30],
        "libation_formula_alignment": analyze_libation_formula_variants(corpus),
    }


# ---------------------------------------------------------------------------
# 3. Cross-site & cross-genre lexical overlap
# ---------------------------------------------------------------------------


def _vocab_overlap_stats(set_a: set[str], set_b: set[str]) -> dict[str, Any]:
    inter = sorted(set_a & set_b)
    union = set_a | set_b
    min_len = min(len(set_a), len(set_b))
    return {
        "vocab_a_size": len(set_a),
        "vocab_b_size": len(set_b),
        "shared_count": len(inter),
        "shared_words": inter,
        "jaccard": round(len(inter) / len(union), 6) if union else 0.0,
        "overlap_coefficient": round(len(inter) / min_len, 6) if min_len else 0.0,
    }


def _distribution_similarity(counts_a: Counter[str], counts_b: Counter[str]) -> dict[str, float]:
    """Compute cosine similarity and Jensen-Shannon divergence (bits) between two sign distributions."""
    keys = sorted(set(counts_a.keys()) | set(counts_b.keys()))
    tot_a = sum(counts_a.values())
    tot_b = sum(counts_b.values())
    if tot_a == 0 or tot_b == 0:
        return {"cosine_similarity": 0.0, "js_divergence_bits": 0.0}

    p = [counts_a.get(k, 0) / tot_a for k in keys]
    q = [counts_b.get(k, 0) / tot_b for k in keys]
    dot = sum(a * b for a, b in zip(p, q))
    norm_p = math.sqrt(sum(a * a for a in p))
    norm_q = math.sqrt(sum(b * b for b in q))
    cos = (dot / (norm_p * norm_q)) if (norm_p > 0 and norm_q > 0) else 0.0

    jsd = 0.0
    for pi, qi in zip(p, q):
        mi = 0.5 * (pi + qi)
        if pi > 0 and mi > 0:
            jsd += 0.5 * pi * math.log2(pi / mi)
        if qi > 0 and mi > 0:
            jsd += 0.5 * qi * math.log2(qi / mi)

    return {
        "cosine_similarity": round(cos, 6),
        "js_divergence_bits": round(jsd, 6),
    }


def compute_lexical_overlap(corpus: LinearACorpus) -> dict[str, Any]:
    """Compare vocabularies across sites and between HT administrative vs. libation subcorpora."""
    ht_admin_ins = corpus.filter(site="HT", genre="accounting")
    all_admin_ins = corpus.filter(genre="accounting")
    libation_ins = corpus.filter(genre="libation")

    ht_admin_vocab = {w for ins in ht_admin_ins for w in ins.words()}
    all_admin_vocab = {w for ins in all_admin_ins for w in ins.words()}
    libation_vocab = {w for ins in libation_ins for w in ins.words()}

    ht_admin_syls = Counter(s for ins in ht_admin_ins for s in ins.syllabograms())
    all_admin_syls = Counter(s for ins in all_admin_ins for s in ins.syllabograms())
    libation_syls = Counter(s for ins in libation_ins for s in ins.syllabograms())

    # Site-level vocabularies and multi-site words
    site_vocab: dict[str, set[str]] = defaultdict(set)
    word_sites: dict[str, set[str]] = defaultdict(set)
    word_genres: dict[str, set[str]] = defaultdict(set)
    for ins in corpus.inscriptions:
        for w in ins.words():
            site_vocab[ins.site].add(w)
            word_sites[w].add(ins.site)
            word_genres[w].add(ins.genre)

    sites_sorted = sorted(site_vocab.keys())
    pairwise_site_overlap: list[dict[str, Any]] = []
    for i, s1 in enumerate(sites_sorted):
        for j in range(i + 1, len(sites_sorted)):
            s2 = sites_sorted[j]
            ov = _vocab_overlap_stats(site_vocab[s1], site_vocab[s2])
            if ov["shared_count"] > 0:
                pairwise_site_overlap.append({"site_1": s1, "site_2": s2, **ov})
    pairwise_site_overlap.sort(key=lambda r: (-r["shared_count"], -r["jaccard"], r["site_1"], r["site_2"]))

    multi_site_words = [
        {
            "word": w,
            "num_sites": len(sites),
            "sites": sorted(sites),
            "genres": sorted(word_genres[w]),
        }
        for w, sites in word_sites.items()
        if len(sites) >= 2
    ]
    multi_site_words.sort(key=lambda r: (-r["num_sites"], r["word"]))

    return {
        "ht_administrative_vs_libation": {
            "word_overlap": _vocab_overlap_stats(ht_admin_vocab, libation_vocab),
            "sign_inventory_overlap": _vocab_overlap_stats(
                set(ht_admin_syls.keys()), set(libation_syls.keys())
            ),
            "sign_distribution_similarity": _distribution_similarity(ht_admin_syls, libation_syls),
        },
        "all_accounting_vs_libation": {
            "word_overlap": _vocab_overlap_stats(all_admin_vocab, libation_vocab),
            "sign_inventory_overlap": _vocab_overlap_stats(
                set(all_admin_syls.keys()), set(libation_syls.keys())
            ),
            "sign_distribution_similarity": _distribution_similarity(all_admin_syls, libation_syls),
        },
        "site_vocabulary_sizes": {s: len(site_vocab[s]) for s in sites_sorted},
        "pairwise_site_overlap": pairwise_site_overlap[:25],
        "multi_site_words": multi_site_words,
    }
