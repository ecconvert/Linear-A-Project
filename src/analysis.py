"""Statistical, information-theoretic, distributional, and accounting analyses for Linear A.

Implements:
1. Corpus summary statistics (site/genre breakdowns, vocabulary, TTR, hapax ratio).
2. Sign & word frequency distributions with log-log OLS Zipf's law fitting.
3. Information-theoretic metrics: unigram entropy H(X), conditional bigram entropy
   H(X_t | X_{t-1}), adjacent-sign mutual information I(X_{t-1}; X_t), within-word
   permutation null baselines, and vowel/consonant transition structure.
4. Ventris-style distributional sign-context analysis: left/right neighbor PPMI
   matrix, exact Jacobi SVD, cosine similarity matrices, and permutation-calibrated
   same-vowel / same-consonant clustering audits.
5. Accounting verification for KU-RO ("total") and PO-TO-KU-RO ("grand total")
   entries on administrative tablets, including fraction handling and recto/verso
   grand-total reconciliation.
"""

from __future__ import annotations

import math
import random
import re
from collections import Counter, defaultdict
from typing import Any

from src.corpus import Inscription, LinearACorpus, Signary, Token


# ---------------------------------------------------------------------------
# 1. Corpus summary statistics
# ---------------------------------------------------------------------------


def _lexical_stats(words: list[str], sequences: list[list[str]]) -> dict[str, Any]:
    """Compute token count, vocabulary size, TTR, hapax legomena, and word lengths."""
    n_tokens = len(words)
    counts = Counter(words)
    vocab_size = len(counts)
    hapax_count = sum(1 for c in counts.values() if c == 1)
    lengths = [len(seq) for seq in sequences]
    mean_len = (sum(lengths) / len(lengths)) if lengths else 0.0
    sorted_lens = sorted(lengths)
    if not sorted_lens:
        median_len = 0.0
    elif len(sorted_lens) % 2 == 1:
        median_len = float(sorted_lens[len(sorted_lens) // 2])
    else:
        mid = len(sorted_lens) // 2
        median_len = (sorted_lens[mid - 1] + sorted_lens[mid]) / 2.0

    return {
        "word_tokens": n_tokens,
        "vocabulary_size": vocab_size,
        "type_token_ratio": round(vocab_size / n_tokens, 6) if n_tokens else 0.0,
        "hapax_legomena_count": hapax_count,
        "hapax_to_vocab_ratio": round(hapax_count / vocab_size, 6) if vocab_size else 0.0,
        "hapax_to_token_ratio": round(hapax_count / n_tokens, 6) if n_tokens else 0.0,
        "mean_word_length_signs": round(mean_len, 4),
        "median_word_length_signs": median_len,
        "max_word_length_signs": max(lengths) if lengths else 0,
    }


def compute_corpus_summary(corpus: LinearACorpus) -> dict[str, Any]:
    """Compute comprehensive corpus summary statistics and subcorpus breakdowns."""
    by_site = Counter(ins.site for ins in corpus.inscriptions)
    by_genre = Counter(ins.genre for ins in corpus.inscriptions)
    by_doc_type = Counter(ins.document_type for ins in corpus.inscriptions)

    all_tokens = corpus.all_tokens()
    token_types = Counter(tok.type for tok in all_tokens)
    all_words = corpus.all_words()
    all_seqs = corpus.all_word_sign_sequences()
    all_syllabograms = corpus.all_syllabograms()
    all_logograms = corpus.all_logograms()

    # Subcorpus breakdowns to track HT/accounting vs. libation balance
    subcorpora: dict[str, Any] = {}
    for label, subset in [
        ("accounting", corpus.filter(genre="accounting")),
        ("libation", corpus.filter(genre="libation")),
        ("HT_administrative", corpus.filter(site="HT", genre="accounting")),
    ]:
        sub_words = [w for ins in subset for w in ins.words()]
        sub_seqs = [seq for ins in subset for seq in ins.syllabogram_sequences()]
        sub_syls = [s for ins in subset for s in ins.syllabograms()]
        subcorpora[label] = {
            "inscriptions": len(subset),
            "syllabogram_tokens": len(sub_syls),
            "unique_syllabograms": len(set(sub_syls)),
            **_lexical_stats(sub_words, sub_seqs),
        }

    return {
        "total_inscriptions": len(corpus),
        "total_sites": len(by_site),
        "total_genres": len(by_genre),
        "total_document_types": len(by_doc_type),
        "inscriptions_by_site": dict(sorted(by_site.items(), key=lambda kv: (-kv[1], kv[0]))),
        "inscriptions_by_genre": dict(sorted(by_genre.items(), key=lambda kv: (-kv[1], kv[0]))),
        "inscriptions_by_document_type": dict(
            sorted(by_doc_type.items(), key=lambda kv: (-kv[1], kv[0]))
        ),
        "total_tokens": len(all_tokens),
        "tokens_by_type": dict(sorted(token_types.items())),
        "syllabogram_tokens": len(all_syllabograms),
        "unique_syllabograms": len(set(all_syllabograms)),
        "logogram_tokens": len(all_logograms),
        "unique_logograms": len(set(all_logograms)),
        "lexical": _lexical_stats(all_words, all_seqs),
        "subcorpora": subcorpora,
    }


# ---------------------------------------------------------------------------
# 2. Sign frequency & Zipf's law fit
# ---------------------------------------------------------------------------


def fit_zipf(counts: dict[str, int]) -> dict[str, Any]:
    """Fit Zipf's law log10(f) = intercept - alpha * log10(rank) via OLS."""
    ranked = sorted(
        ((item, int(cnt)) for item, cnt in counts.items() if cnt > 0),
        key=lambda kv: (-kv[1], kv[0]),
    )
    total = sum(cnt for _, cnt in ranked)
    n = len(ranked)
    if n < 2 or total == 0:
        return {
            "alpha": 0.0,
            "intercept": 0.0,
            "r_squared": 0.0,
            "num_types": n,
            "total_tokens": total,
            "ranked_frequencies": [],
        }

    xs = [math.log10(rank) for rank in range(1, n + 1)]
    ys = [math.log10(cnt) for _, cnt in ranked]
    mean_x = sum(xs) / n
    mean_y = sum(ys) / n
    sxx = sum((x - mean_x) ** 2 for x in xs)
    sxy = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys))
    syy = sum((y - mean_y) ** 2 for y in ys)

    slope = (sxy / sxx) if sxx > 0 else 0.0
    intercept = mean_y - slope * mean_x
    alpha = -slope  # Zipf exponent is positive for decaying rank-frequency
    ss_res = sum((y - (intercept + slope * x)) ** 2 for x, y in zip(xs, ys))
    r_squared = (1.0 - ss_res / syy) if syy > 0 else 1.0

    cumulative = 0
    ranked_table = []
    for rank, (item, cnt) in enumerate(ranked, start=1):
        cumulative += cnt
        ranked_table.append(
            {
                "rank": rank,
                "item": item,
                "count": cnt,
                "relative_frequency": round(cnt / total, 6),
                "cumulative_coverage": round(cumulative / total, 6),
            }
        )

    return {
        "alpha": round(alpha, 6),
        "intercept": round(intercept, 6),
        "r_squared": round(r_squared, 6),
        "num_types": n,
        "total_tokens": total,
        "top_10_coverage": ranked_table[min(9, n - 1)]["cumulative_coverage"],
        "top_20_coverage": ranked_table[min(19, n - 1)]["cumulative_coverage"],
        "ranked_frequencies": ranked_table,
    }


def compute_sign_frequencies(corpus: LinearACorpus) -> dict[str, Any]:
    """Compute frequency tables and Zipf fits for syllabograms, words, and logograms."""
    syl_counts = Counter(corpus.all_syllabograms())
    word_counts = Counter(corpus.all_words())
    logo_counts = Counter(corpus.all_logograms())

    return {
        "syllabograms": fit_zipf(dict(syl_counts)),
        "words": fit_zipf(dict(word_counts)),
        "logograms": fit_zipf(dict(logo_counts)),
    }


# ---------------------------------------------------------------------------
# 3. Information-theoretic metrics & vowel/consonant transitions
# ---------------------------------------------------------------------------


def shannon_entropy(counts: dict[Any, int]) -> float:
    """Compute Shannon entropy H(X) in bits from a frequency dictionary."""
    total = sum(v for v in counts.values() if v > 0)
    if total <= 0:
        return 0.0
    h = 0.0
    for c in counts.values():
        if c > 0:
            p = c / total
            h -= p * math.log2(p)
    return h


def _bigram_stats(sequences: list[list[str]]) -> dict[str, float]:
    """Compute unigram, bigram joint, conditional entropy, and mutual information."""
    unigrams = Counter(s for seq in sequences for s in seq)
    bigrams: Counter[tuple[str, str]] = Counter()
    left_counts: Counter[str] = Counter()
    right_counts: Counter[str] = Counter()
    for seq in sequences:
        for i in range(len(seq) - 1):
            a, b = seq[i], seq[i + 1]
            bigrams[(a, b)] += 1
            left_counts[a] += 1
            right_counts[b] += 1

    h_unigram = shannon_entropy(unigrams)
    h_left = shannon_entropy(left_counts)
    h_right = shannon_entropy(right_counts)
    h_joint = shannon_entropy(bigrams)
    h_cond = max(0.0, h_joint - h_left)
    mi = max(0.0, h_left + h_right - h_joint)
    max_h = math.log2(len(unigrams)) if len(unigrams) > 1 else 0.0
    redundancy = (1.0 - h_unigram / max_h) if max_h > 0 else 0.0

    return {
        "unigram_entropy_bits": h_unigram,
        "max_entropy_bits": max_h,
        "unigram_redundancy": redundancy,
        "bigram_left_entropy_bits": h_left,
        "bigram_right_entropy_bits": h_right,
        "bigram_joint_entropy_bits": h_joint,
        "conditional_bigram_entropy_bits": h_cond,
        "adjacent_mutual_information_bits": mi,
        "bigram_tokens": float(sum(bigrams.values())),
        "unique_bigrams": float(len(bigrams)),
    }


def _cv_transition_metrics(
    sequences: list[list[str]],
    signary: Signary,
    *,
    n_permutations: int = 200,
    seed: int = 42,
) -> dict[str, Any]:
    """Analyze adjacent vowel-to-vowel, consonant-to-consonant, and V/CV transitions."""

    def _extract_cv_transitions(seqs: list[list[str]]) -> dict[str, Any]:
        v_pairs: Counter[tuple[str, str]] = Counter()
        c_pairs: Counter[tuple[str, str]] = Counter()
        type_pairs: Counter[tuple[str, str]] = Counter()
        v_left: Counter[str] = Counter()
        v_right: Counter[str] = Counter()
        c_left: Counter[str] = Counter()
        c_right: Counter[str] = Counter()

        for seq in seqs:
            for i in range(len(seq) - 1):
                s1, s2 = seq[i], seq[i + 1]
                info1, info2 = signary.get(s1), signary.get(s2)
                c1, v1 = signary.get_cv(s1)
                c2, v2 = signary.get_cv(s2)

                t1 = "V" if (info1 and info1.is_pure_vowel) else ("CV" if (info1 and info1.is_cv) else "OTHER")
                t2 = "V" if (info2 and info2.is_pure_vowel) else ("CV" if (info2 and info2.is_cv) else "OTHER")
                type_pairs[(t1, t2)] += 1

                if v1 is not None and v2 is not None:
                    v_pairs[(v1, v2)] += 1
                    v_left[v1] += 1
                    v_right[v2] += 1
                if c1 is not None and c2 is not None:
                    c_pairs[(c1, c2)] += 1
                    c_left[c1] += 1
                    c_right[c2] += 1

        v_total = sum(v_pairs.values())
        c_total = sum(c_pairs.values())
        same_v = sum(cnt for (a, b), cnt in v_pairs.items() if a == b)
        same_c = sum(cnt for (a, b), cnt in c_pairs.items() if a == b)

        hv_left = shannon_entropy(v_left)
        hv_right = shannon_entropy(v_right)
        hv_joint = shannon_entropy(v_pairs)
        hv_cond = max(0.0, hv_joint - hv_left)
        v_mi = max(0.0, hv_left + hv_right - hv_joint)

        hc_left = shannon_entropy(c_left)
        hc_right = shannon_entropy(c_right)
        hc_joint = shannon_entropy(c_pairs)
        hc_cond = max(0.0, hc_joint - hc_left)
        c_mi = max(0.0, hc_left + hc_right - hc_joint)

        return {
            "v_pairs": v_pairs,
            "c_pairs": c_pairs,
            "type_pairs": type_pairs,
            "v_total": v_total,
            "c_total": c_total,
            "same_v_rate": (same_v / v_total) if v_total else 0.0,
            "same_c_rate": (same_c / c_total) if c_total else 0.0,
            "hv_cond": hv_cond,
            "v_mi": v_mi,
            "hc_cond": hc_cond,
            "c_mi": c_mi,
        }

    obs = _extract_cv_transitions(sequences)

    # Within-word permutation null baseline for vowel/consonant continuity & MI
    rng = random.Random(seed)
    null_same_v: list[float] = []
    null_same_c: list[float] = []
    null_v_mi: list[float] = []
    null_c_mi: list[float] = []
    for _ in range(n_permutations):
        perm_seqs = []
        for seq in sequences:
            copy = list(seq)
            if len(copy) > 1:
                rng.shuffle(copy)
            perm_seqs.append(copy)
        res = _extract_cv_transitions(perm_seqs)
        null_same_v.append(res["same_v_rate"])
        null_same_c.append(res["same_c_rate"])
        null_v_mi.append(res["v_mi"])
        null_c_mi.append(res["c_mi"])

    def _summarize_null(observed: float, samples: list[float], direction: str = "greater") -> dict[str, float]:
        if not samples:
            return {"observed": round(observed, 6), "null_mean": 0.0, "null_std": 0.0, "z_score": 0.0, "p_value": 1.0}
        mean = sum(samples) / len(samples)
        var = sum((x - mean) ** 2 for x in samples) / len(samples)
        std = math.sqrt(var)
        z = (observed - mean) / std if std > 1e-12 else 0.0
        if direction == "greater":
            p = (1 + sum(1 for x in samples if x >= observed)) / (len(samples) + 1)
        else:
            p = (1 + sum(1 for x in samples if x <= observed)) / (len(samples) + 1)
        return {
            "observed": round(observed, 6),
            "null_mean": round(mean, 6),
            "null_std": round(std, 6),
            "z_score": round(z, 4),
            "p_value": round(p, 6),
        }

    # Format vowel transition matrix as nested dict
    vowels = sorted({v for pair in obs["v_pairs"] for v in pair})
    v_matrix: dict[str, dict[str, int]] = {
        v1: {v2: obs["v_pairs"].get((v1, v2), 0) for v2 in vowels} for v1 in vowels
    }
    type_transition_counts = {f"{a}->{b}": cnt for (a, b), cnt in sorted(obs["type_pairs"].items())}

    return {
        "vowel_transitions": {
            "total_pairs": obs["v_total"],
            "conditional_entropy_bits": round(obs["hv_cond"], 6),
            "mutual_information_bits": _summarize_null(obs["v_mi"], null_v_mi, "greater"),
            "same_vowel_continuation_rate": _summarize_null(obs["same_v_rate"], null_same_v, "greater"),
            "matrix": v_matrix,
        },
        "consonant_transitions": {
            "total_pairs": obs["c_total"],
            "conditional_entropy_bits": round(obs["hc_cond"], 6),
            "mutual_information_bits": _summarize_null(obs["c_mi"], null_c_mi, "greater"),
            "same_consonant_continuation_rate": _summarize_null(obs["same_c_rate"], null_same_c, "greater"),
        },
        "syllable_type_transitions": type_transition_counts,
    }


def compute_entropy_metrics(
    corpus: LinearACorpus,
    *,
    n_permutations: int = 200,
    seed: int = 42,
) -> dict[str, Any]:
    """Compute sign-level entropy, conditional entropy, MI, null baselines, and CV transitions."""
    sequences = corpus.all_word_sign_sequences()
    obs = _bigram_stats(sequences)

    # Within-word shuffled null baseline (Raghavendra 2026 / Zhang & Sheng 2026 calibration)
    rng = random.Random(seed)
    null_h_cond: list[float] = []
    null_mi: list[float] = []
    for _ in range(n_permutations):
        perm_seqs = []
        for seq in sequences:
            copy = list(seq)
            if len(copy) > 1:
                rng.shuffle(copy)
            perm_seqs.append(copy)
        res = _bigram_stats(perm_seqs)
        null_h_cond.append(res["conditional_bigram_entropy_bits"])
        null_mi.append(res["adjacent_mutual_information_bits"])

    def _null_summary(observed: float, samples: list[float], direction: str) -> dict[str, float]:
        if not samples:
            return {"observed": round(observed, 6), "null_mean": 0.0, "null_std": 0.0, "z_score": 0.0, "p_value": 1.0}
        mean = sum(samples) / len(samples)
        std = math.sqrt(sum((x - mean) ** 2 for x in samples) / len(samples))
        z = (observed - mean) / std if std > 1e-12 else 0.0
        if direction == "less":
            p = (1 + sum(1 for x in samples if x <= observed)) / (len(samples) + 1)
        else:
            p = (1 + sum(1 for x in samples if x >= observed)) / (len(samples) + 1)
        return {
            "observed": round(observed, 6),
            "null_mean": round(mean, 6),
            "null_std": round(std, 6),
            "z_score": round(z, 4),
            "p_value": round(p, 6),
        }

    # Subcorpus entropy check (accounting vs. libation)
    subcorpus_entropy: dict[str, Any] = {}
    for genre in ("accounting", "libation"):
        sub_seqs = [seq for ins in corpus.filter(genre=genre) for seq in ins.syllabogram_sequences()]
        sub_res = _bigram_stats(sub_seqs)
        subcorpus_entropy[genre] = {
            "unigram_entropy_bits": round(sub_res["unigram_entropy_bits"], 6),
            "conditional_bigram_entropy_bits": round(sub_res["conditional_bigram_entropy_bits"], 6),
            "adjacent_mutual_information_bits": round(sub_res["adjacent_mutual_information_bits"], 6),
            "max_entropy_bits": round(sub_res["max_entropy_bits"], 6),
            "bigram_tokens": int(sub_res["bigram_tokens"]),
        }

    return {
        "unigram_entropy_bits": round(obs["unigram_entropy_bits"], 6),
        "max_entropy_bits": round(obs["max_entropy_bits"], 6),
        "unigram_redundancy": round(obs["unigram_redundancy"], 6),
        "bigram_left_entropy_bits": round(obs["bigram_left_entropy_bits"], 6),
        "bigram_right_entropy_bits": round(obs["bigram_right_entropy_bits"], 6),
        "bigram_joint_entropy_bits": round(obs["bigram_joint_entropy_bits"], 6),
        "conditional_bigram_entropy_bits": round(obs["conditional_bigram_entropy_bits"], 6),
        "adjacent_mutual_information_bits": round(obs["adjacent_mutual_information_bits"], 6),
        "bigram_tokens": int(obs["bigram_tokens"]),
        "unique_bigrams": int(obs["unique_bigrams"]),
        "null_model_within_word_shuffle": {
            "n_permutations": n_permutations,
            "seed": seed,
            "conditional_bigram_entropy_bits": _null_summary(
                obs["conditional_bigram_entropy_bits"], null_h_cond, "less"
            ),
            "adjacent_mutual_information_bits": _null_summary(
                obs["adjacent_mutual_information_bits"], null_mi, "greater"
            ),
        },
        "subcorpus_entropy": subcorpus_entropy,
        "cv_transitions": _cv_transition_metrics(
            sequences, corpus.signary, n_permutations=n_permutations, seed=seed
        ),
    }


# ---------------------------------------------------------------------------
# 4. Distributional sign-context analysis (PPMI + Jacobi SVD + Ventris audit)
# ---------------------------------------------------------------------------


def _jacobi_eigen_symmetric(matrix: list[list[float]], max_sweeps: int = 80, tol: float = 1e-10) -> tuple[list[float], list[list[float]]]:
    """Compute eigenvalues and eigenvectors of a real symmetric matrix via Jacobi rotations.

    Returns (eigenvalues_descending, eigenvectors_columns_as_rows) where
    eigenvectors[k] is the unit eigenvector corresponding to eigenvalues[k].
    """
    n = len(matrix)
    if n == 0:
        return [], []
    a = [row[:] for row in matrix]
    v = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]

    for _ in range(max_sweeps):
        max_off = 0.0
        for p in range(n):
            for q in range(p + 1, n):
                val = abs(a[p][q])
                if val > max_off:
                    max_off = val
        if max_off < tol:
            break

        for p in range(n):
            for q in range(p + 1, n):
                apq = a[p][q]
                if abs(apq) < tol:
                    continue
                app = a[p][p]
                aqq = a[q][q]
                tau = (aqq - app) / (2.0 * apq)
                t = (1.0 / (tau + math.sqrt(1.0 + tau * tau))) if tau >= 0 else (-1.0 / (-tau + math.sqrt(1.0 + tau * tau)))
                c = 1.0 / math.sqrt(1.0 + t * t)
                s = t * c

                a[p][p] = app - t * apq
                a[q][q] = aqq + t * apq
                a[p][q] = 0.0
                a[q][p] = 0.0

                for r in range(n):
                    if r != p and r != q:
                        arp = a[r][p]
                        arq = a[r][q]
                        a[r][p] = c * arp - s * arq
                        a[p][r] = a[r][p]
                        a[r][q] = s * arp + c * arq
                        a[q][r] = a[r][q]

                for r in range(n):
                    vrp = v[r][p]
                    vrq = v[r][q]
                    v[r][p] = c * vrp - s * vrq
                    v[r][q] = s * vrp + c * vrq

    order = sorted(range(n), key=lambda i: a[i][i], reverse=True)
    evals = [a[i][i] for i in order]
    evecs = [[v[r][i] for r in range(n)] for i in order]
    return evals, evecs


def _cosine_similarity_matrix(vectors: list[list[float]]) -> list[list[float]]:
    """Compute a symmetric cosine similarity matrix with values clamped to [-1, 1]."""
    n = len(vectors)
    norms = [math.sqrt(sum(x * x for x in vec)) for vec in vectors]
    sim = [[0.0] * n for _ in range(n)]
    for i in range(n):
        sim[i][i] = 1.0 if norms[i] > 1e-12 else 0.0
        for j in range(i + 1, n):
            if norms[i] > 1e-12 and norms[j] > 1e-12:
                dot = sum(a * b for a, b in zip(vectors[i], vectors[j]))
                val = max(-1.0, min(1.0, dot / (norms[i] * norms[j])))
            else:
                val = 0.0
            sim[i][j] = val
            sim[j][i] = val
    return sim


def _clustering_audit(
    signs: list[str],
    sim_matrix: list[list[float]],
    labels: dict[str, str | None],
    *,
    n_permutations: int = 200,
    seed: int = 42,
) -> dict[str, Any]:
    """Compare within-group vs. between-group cosine similarity with permutation p-value."""
    labeled_indices = [i for i, s in enumerate(signs) if labels.get(s) is not None]
    if len(labeled_indices) < 4:
        return {
            "labeled_signs": len(labeled_indices),
            "within_mean_similarity": 0.0,
            "between_mean_similarity": 0.0,
            "difference": 0.0,
            "within_pairs": 0,
            "between_pairs": 0,
            "null_mean_difference": 0.0,
            "null_std_difference": 0.0,
            "z_score": 0.0,
            "p_value": 1.0,
        }

    def _diff(idx_labels: list[str]) -> tuple[float, float, float, int, int]:
        w_sum = 0.0
        w_cnt = 0
        b_sum = 0.0
        b_cnt = 0
        m = len(labeled_indices)
        for a in range(m):
            ia = labeled_indices[a]
            la = idx_labels[a]
            for b in range(a + 1, m):
                ib = labeled_indices[b]
                val = sim_matrix[ia][ib]
                if la == idx_labels[b]:
                    w_sum += val
                    w_cnt += 1
                else:
                    b_sum += val
                    b_cnt += 1
        w_mean = (w_sum / w_cnt) if w_cnt else 0.0
        b_mean = (b_sum / b_cnt) if b_cnt else 0.0
        return w_mean, b_mean, w_mean - b_mean, w_cnt, b_cnt

    obs_labels = [str(labels[signs[i]]) for i in labeled_indices]
    w_mean, b_mean, obs_diff, w_cnt, b_cnt = _diff(obs_labels)

    rng = random.Random(seed)
    null_diffs: list[float] = []
    for _ in range(n_permutations):
        perm = obs_labels[:]
        rng.shuffle(perm)
        _, _, d, _, _ = _diff(perm)
        null_diffs.append(d)

    null_mean = sum(null_diffs) / len(null_diffs)
    null_std = math.sqrt(sum((x - null_mean) ** 2 for x in null_diffs) / len(null_diffs))
    z = (obs_diff - null_mean) / null_std if null_std > 1e-12 else 0.0
    p_val = (1 + sum(1 for x in null_diffs if x >= obs_diff)) / (len(null_diffs) + 1)

    return {
        "labeled_signs": len(labeled_indices),
        "within_mean_similarity": round(w_mean, 6),
        "between_mean_similarity": round(b_mean, 6),
        "difference": round(obs_diff, 6),
        "within_pairs": w_cnt,
        "between_pairs": b_cnt,
        "null_mean_difference": round(null_mean, 6),
        "null_std_difference": round(null_std, 6),
        "z_score": round(z, 4),
        "p_value": round(p_val, 6),
    }


def compute_distributional_analysis(
    corpus: LinearACorpus,
    *,
    min_count: int = 3,
    svd_dims: int = 8,
    n_permutations: int = 200,
    seed: int = 42,
) -> dict[str, Any]:
    """Build left/right context PPMI matrix, SVD embeddings, cosine similarity, and Ventris grid audit."""
    sequences = corpus.all_word_sign_sequences()
    syl_counts = Counter(s for seq in sequences for s in seq)
    vocab = sorted(s for s, cnt in syl_counts.items() if cnt >= min_count)
    vocab_set = set(vocab)
    n_signs = len(vocab)

    if n_signs < 2:
        return {
            "min_count": min_count,
            "num_signs": n_signs,
            "signs": vocab,
            "contexts_count": 0,
            "singular_values": [],
            "explained_variance_ratio": [],
            "ppmi_cosine_matrix": [],
            "svd_cosine_matrix": [],
            "ventris_grid_audit": {},
            "top_similar_pairs": [],
        }

    # Count (sign, left/right context) co-occurrences
    cooc: Counter[tuple[str, str]] = Counter()
    sign_totals: Counter[str] = Counter()
    ctx_totals: Counter[str] = Counter()
    for seq in sequences:
        m = len(seq)
        for i, s in enumerate(seq):
            if s not in vocab_set:
                continue
            left_ctx = f"L:{seq[i - 1]}" if i > 0 else "L:#"
            right_ctx = f"R:{seq[i + 1]}" if i < m - 1 else "R:#"
            for ctx in (left_ctx, right_ctx):
                cooc[(s, ctx)] += 1
                sign_totals[s] += 1
                ctx_totals[ctx] += 1

    contexts = sorted(ctx_totals.keys())
    total_cooc = sum(cooc.values())

    # Construct PPMI matrix (n_signs x n_contexts)
    ppmi: list[list[float]] = []
    for s in vocab:
        row: list[float] = []
        p_s = sign_totals[s] / total_cooc
        for ctx in contexts:
            c_sc = cooc.get((s, ctx), 0)
            if c_sc == 0:
                row.append(0.0)
            else:
                p_sc = c_sc / total_cooc
                p_c = ctx_totals[ctx] / total_cooc
                pmi = math.log2(p_sc / (p_s * p_c))
                row.append(pmi if pmi > 0.0 else 0.0)
        ppmi.append(row)

    # Gram matrix G = M M^T (n_signs x n_signs) -> exact eigendecomposition gives SVD
    gram = [[0.0] * n_signs for _ in range(n_signs)]
    for i in range(n_signs):
        ri = ppmi[i]
        for j in range(i, n_signs):
            rj = ppmi[j]
            dot = sum(a * b for a, b in zip(ri, rj))
            gram[i][j] = dot
            gram[j][i] = dot

    evals, evecs = _jacobi_eigen_symmetric(gram)
    pos_evals = [max(0.0, ev) for ev in evals]
    total_var = sum(pos_evals)
    k = min(svd_dims, n_signs)
    singular_values = [math.sqrt(pos_evals[i]) for i in range(k)]
    explained_var = [(pos_evals[i] / total_var) if total_var > 1e-12 else 0.0 for i in range(k)]

    # SVD embeddings: U_k * Sigma_k (n_signs x k)
    svd_vectors = [
        [evecs[d][i] * singular_values[d] for d in range(k)]
        for i in range(n_signs)
    ]

    ppmi_cos = _cosine_similarity_matrix(ppmi)
    svd_cos = _cosine_similarity_matrix(svd_vectors)

    # Ventris-style vowel & consonant clustering audit in both PPMI and SVD spaces
    vowel_labels = {s: corpus.signary.get_cv(s)[1] for s in vocab}
    consonant_labels = {s: corpus.signary.get_cv(s)[0] for s in vocab}

    ventris_audit = {
        "ppmi_space": {
            "vowel_clustering": _clustering_audit(
                vocab, ppmi_cos, vowel_labels, n_permutations=n_permutations, seed=seed
            ),
            "consonant_clustering": _clustering_audit(
                vocab, ppmi_cos, consonant_labels, n_permutations=n_permutations, seed=seed + 1
            ),
        },
        "svd_space": {
            "dims": k,
            "vowel_clustering": _clustering_audit(
                vocab, svd_cos, vowel_labels, n_permutations=n_permutations, seed=seed
            ),
            "consonant_clustering": _clustering_audit(
                vocab, svd_cos, consonant_labels, n_permutations=n_permutations, seed=seed + 1
            ),
        },
    }

    # Top most similar sign pairs (in PPMI space, annotated with CV metadata)
    pair_records = []
    for i in range(n_signs):
        for j in range(i + 1, n_signs):
            s1, s2 = vocab[i], vocab[j]
            c1, v1 = corpus.signary.get_cv(s1)
            c2, v2 = corpus.signary.get_cv(s2)
            pair_records.append(
                {
                    "sign_1": s1,
                    "sign_2": s2,
                    "ppmi_cosine": round(ppmi_cos[i][j], 6),
                    "svd_cosine": round(svd_cos[i][j], 6),
                    "shared_vowel": (v1 is not None and v1 == v2),
                    "shared_consonant": (c1 is not None and c1 == c2),
                }
            )
    pair_records.sort(key=lambda r: (-r["ppmi_cosine"], r["sign_1"], r["sign_2"]))

    return {
        "min_count": min_count,
        "num_signs": n_signs,
        "signs": vocab,
        "contexts_count": len(contexts),
        "singular_values": [round(sv, 6) for sv in singular_values],
        "explained_variance_ratio": [round(ev, 6) for ev in explained_var],
        "cumulative_explained_variance": round(sum(explained_var), 6),
        "ppmi_cosine_matrix": [[round(x, 6) for x in row] for row in ppmi_cos],
        "svd_cosine_matrix": [[round(x, 6) for x in row] for row in svd_cos],
        "ventris_grid_audit": ventris_audit,
        "top_similar_pairs": pair_records[:20],
    }


# ---------------------------------------------------------------------------
# 5. Accounting verification (KU-RO & PO-TO-KU-RO)
# ---------------------------------------------------------------------------


def _parse_numeric_entries(tokens: list[Token]) -> list[dict[str, Any]]:
    """Collapse numeral + trailing fraction tokens into unified numeric items while tracking keywords."""
    items: list[dict[str, Any]] = []
    i = 0
    n = len(tokens)
    while i < n:
        tok = tokens[i]
        if tok.type == "numeral" and tok.numeric_value is not None:
            val = float(tok.numeric_value)
            raw_parts = [tok.text]
            j = i + 1
            while j < n and tokens[j].type == "fraction" and tokens[j].numeric_value is not None:
                val += float(tokens[j].numeric_value)
                raw_parts.append(tokens[j].text)
                j += 1
            items.append({"kind": "quantity", "value": val, "raw": " ".join(raw_parts)})
            i = j
        elif tok.type == "fraction" and tok.numeric_value is not None:
            items.append({"kind": "quantity", "value": float(tok.numeric_value), "raw": tok.text})
            i += 1
        elif tok.type == "word":
            items.append({"kind": "word", "text": tok.text})
            i += 1
        else:
            items.append({"kind": tok.type, "text": tok.text})
            i += 1
    return items


def check_tablet_accounting(
    inscription: Inscription,
    companion_ku_ro_totals: dict[str, float] | None = None,
) -> list[dict[str, Any]]:
    """Check KU-RO and PO-TO-KU-RO arithmetic consistency on a single inscription."""
    items = _parse_numeric_entries(inscription.tokens())
    records: list[dict[str, Any]] = []
    preceding_quantities: list[dict[str, Any]] = []
    section_markers: list[tuple[int, str]] = []  # (index_in_preceding_quantities, word)
    local_ku_ro_totals: list[float] = []

    idx = 0
    while idx < len(items):
        item = items[idx]
        if item["kind"] == "word" and item["text"] == "KI-RO":
            section_markers.append((len(preceding_quantities), "KI-RO"))
            idx += 1
        elif item["kind"] == "word" and item["text"] in ("KU-RO", "PO-TO-KU-RO"):
            keyword = item["text"]
            declared: float | None = None
            declared_raw: str | None = None
            if idx + 1 < len(items) and items[idx + 1]["kind"] == "quantity":
                declared = float(items[idx + 1]["value"])
                declared_raw = str(items[idx + 1]["raw"])
                idx += 2
            else:
                idx += 1

            if keyword == "KU-RO":
                values = [q["value"] for q in preceding_quantities]
                computed = round(sum(values), 6)
                if declared is None:
                    status = "missing_total"
                    diff = None
                    matched_subset = None
                    note = "KU-RO present without following numeral."
                elif abs(computed - declared) < 1e-6:
                    status = "exact_match"
                    diff = 0.0
                    matched_subset = values
                    note = "Exact arithmetic match across all preceding entries."
                else:
                    # Check if a subsection (e.g., starting at KI-RO) matches exactly
                    matched_subset = None
                    matched_marker = None
                    for start_idx, marker in reversed(section_markers):
                        sub_vals = values[start_idx:]
                        if sub_vals and abs(sum(sub_vals) - declared) < 1e-6:
                            matched_subset = sub_vals
                            matched_marker = marker
                            break
                    if matched_subset is not None:
                        status = "subsection_match"
                        diff = 0.0
                        note = (
                            f"Exact match over {matched_marker} subsection "
                            f"({len(matched_subset)} entries summing to {declared:g}; "
                            f"full preceding sum was {computed:g})."
                        )
                    else:
                        status = "discrepancy"
                        diff = round(declared - computed, 6)
                        note = (
                            f"Declared total ({declared:g}) differs from sum of preceding "
                            f"entries ({computed:g}) by {diff:+g}."
                        )

                if declared is not None:
                    local_ku_ro_totals.append(declared)

                records.append(
                    {
                        "inscription_id": inscription.id,
                        "site": inscription.site,
                        "keyword": keyword,
                        "declared_total": declared,
                        "declared_raw": declared_raw,
                        "computed_sum": computed,
                        "difference": diff,
                        "num_preceding_entries": len(values),
                        "preceding_entries": values,
                        "status": status,
                        "note": note,
                    }
                )
                # Reset accumulator for any subsequent section on the same face
                preceding_quantities = []
                section_markers = []
            else:
                # PO-TO-KU-RO ("grand total"): sum companion sides' KU-RO + local KU-RO
                components: dict[str, float] = {}
                if companion_ku_ro_totals:
                    components.update(companion_ku_ro_totals)
                if local_ku_ro_totals:
                    components[inscription.id] = sum(local_ku_ro_totals)
                grand_computed = round(sum(components.values()), 6)
                if declared is None:
                    status = "missing_total"
                    diff = None
                    note = "PO-TO-KU-RO present without following numeral."
                elif components and abs(grand_computed - declared) < 1e-6:
                    status = "exact_match"
                    diff = 0.0
                    note = f"Exact grand-total match across faces: {components}."
                else:
                    status = "discrepancy"
                    diff = round(declared - grand_computed, 6)
                    note = (
                        f"Declared grand total ({declared:g}) vs. component KU-RO sum "
                        f"({grand_computed:g}), components={components}."
                    )
                records.append(
                    {
                        "inscription_id": inscription.id,
                        "site": inscription.site,
                        "keyword": keyword,
                        "declared_total": declared,
                        "declared_raw": declared_raw,
                        "computed_sum": grand_computed,
                        "difference": diff,
                        "components": components,
                        "status": status,
                        "note": note,
                    }
                )
        elif item["kind"] == "quantity":
            preceding_quantities.append(item)
            idx += 1
        else:
            idx += 1

    return records


def _base_tablet_id(inscription_id: str) -> str:
    """Strip trailing recto/verso face letter (e.g., 'HT 122b' -> 'HT 122')."""
    return re.sub(r"[a-z]$", "", inscription_id.strip())


def verify_accounting_totals(corpus: LinearACorpus) -> dict[str, Any]:
    """Detect and verify all KU-RO and PO-TO-KU-RO entries across the corpus."""
    # First pass: collect KU-RO totals per inscription for cross-face PO-TO-KU-RO reconciliation
    ku_ro_by_inscription: dict[str, float] = {}
    ku_ro_by_base: dict[str, dict[str, float]] = defaultdict(dict)
    for ins in corpus.inscriptions:
        prelim = check_tablet_accounting(ins)
        for rec in prelim:
            if rec["keyword"] == "KU-RO" and rec["declared_total"] is not None:
                ku_ro_by_inscription[ins.id] = ku_ro_by_inscription.get(ins.id, 0.0) + float(
                    rec["declared_total"]
                )
        if ins.id in ku_ro_by_inscription:
            ku_ro_by_base[_base_tablet_id(ins.id)][ins.id] = ku_ro_by_inscription[ins.id]

    all_entries: list[dict[str, Any]] = []
    for ins in corpus.inscriptions:
        base = _base_tablet_id(ins.id)
        companions = {
            cid: val for cid, val in ku_ro_by_base.get(base, {}).items() if cid != ins.id
        }
        entries = check_tablet_accounting(ins, companion_ku_ro_totals=companions)
        all_entries.extend(entries)

    status_counts = Counter(e["status"] for e in all_entries)
    ku_ro_entries = [e for e in all_entries if e["keyword"] == "KU-RO"]
    po_to_entries = [e for e in all_entries if e["keyword"] == "PO-TO-KU-RO"]
    consistent = sum(1 for e in all_entries if e["status"] in ("exact_match", "subsection_match"))
    total_checked = len(all_entries)

    return {
        "total_entries_checked": total_checked,
        "ku_ro_count": len(ku_ro_entries),
        "po_to_ku_ro_count": len(po_to_entries),
        "consistent_count": consistent,
        "consistency_rate": round(consistent / total_checked, 6) if total_checked else 0.0,
        "status_counts": dict(sorted(status_counts.items())),
        "entries": all_entries,
    }
