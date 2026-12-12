"""Data models and loading utilities for the curated Linear A corpus and signary."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

DEFAULT_DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DEFAULT_CORPUS_PATH = DEFAULT_DATA_DIR / "linear_a_corpus.json"
DEFAULT_SIGNARY_PATH = DEFAULT_DATA_DIR / "signary.json"


@dataclass(frozen=True)
class SignInfo:
    """Metadata for a single Linear A sign (syllabogram, logogram, fraction, or numeral)."""

    id: str
    value: str
    category: str
    consonant: str | None = None
    vowel: str | None = None
    unicode: str | None = None
    char: str | None = None
    shared_with_linear_b: bool = False
    numeric_value: float | None = None
    notes: str = ""

    @property
    def is_cv(self) -> bool:
        """True if this sign is a syllabogram with an assigned consonant and vowel."""
        return self.category == "syllabogram" and self.consonant is not None and self.vowel is not None

    @property
    def is_pure_vowel(self) -> bool:
        """True if this sign is a pure vowel syllabogram (A, E, I, O, U)."""
        return self.category == "syllabogram" and self.consonant is None and self.vowel is not None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SignInfo:
        return cls(
            id=data["id"],
            value=data["value"],
            category=data["category"],
            consonant=data.get("consonant"),
            vowel=data.get("vowel"),
            unicode=data.get("unicode"),
            char=data.get("char"),
            shared_with_linear_b=bool(data.get("shared_with_linear_b", False)),
            numeric_value=data.get("numeric_value"),
            notes=data.get("notes", ""),
        )


@dataclass(frozen=True)
class Token:
    """A single token on a Linear A inscription line."""

    text: str
    type: str  # "word" | "logogram" | "numeral" | "fraction"
    signs: tuple[str, ...] = field(default_factory=tuple)
    ab_codes: tuple[str, ...] = field(default_factory=tuple)
    numeric_value: float | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Token:
        return cls(
            text=data["text"],
            type=data["type"],
            signs=tuple(data.get("signs", ())),
            ab_codes=tuple(data.get("ab_codes", ())),
            numeric_value=data.get("numeric_value"),
        )


@dataclass(frozen=True)
class Line:
    """A single inscribed line within a Linear A document."""

    line_number: str
    tokens: tuple[Token, ...]

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Line:
        return cls(
            line_number=str(data["line_number"]),
            tokens=tuple(Token.from_dict(t) for t in data.get("tokens", ())),
        )


@dataclass(frozen=True)
class Inscription:
    """A structured Linear A inscription with provenance metadata and tokenized lines."""

    id: str
    site: str
    site_name: str
    document_type: str
    genre: str
    period: str
    reference: str
    raw_text: str
    lines: tuple[Line, ...]
    notes: str = ""

    def tokens(self, token_type: str | None = None) -> list[Token]:
        """Return all tokens in reading order, optionally filtered by token type."""
        out = [tok for line in self.lines for tok in line.tokens]
        if token_type is not None:
            return [tok for tok in out if tok.type == token_type]
        return out

    def words(self) -> list[str]:
        """Return all syllabic word token strings in reading order."""
        return [tok.text for tok in self.tokens("word")]

    def syllabogram_sequences(self) -> list[list[str]]:
        """Return each word's syllabogram sequence as a list of sign values."""
        return [list(tok.signs) for tok in self.tokens("word")]

    def syllabograms(self) -> list[str]:
        """Return all syllabogram sign values flattened across all words."""
        return [s for tok in self.tokens("word") for s in tok.signs]

    def logograms(self) -> list[str]:
        """Return all logogram sign values in reading order."""
        return [tok.text for tok in self.tokens("logogram")]

    def numerals(self) -> list[float]:
        """Return all numeral token values as floats."""
        return [float(tok.numeric_value) for tok in self.tokens("numeral") if tok.numeric_value is not None]

    def fractions(self) -> list[Token]:
        """Return all fraction tokens in reading order."""
        return self.tokens("fraction")

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Inscription:
        return cls(
            id=data["id"],
            site=data["site"],
            site_name=data["site_name"],
            document_type=data["document_type"],
            genre=data["genre"],
            period=data.get("period", ""),
            reference=data.get("reference", ""),
            raw_text=data.get("raw_text", ""),
            lines=tuple(Line.from_dict(ln) for ln in data.get("lines", ())),
            notes=data.get("notes", ""),
        )


@dataclass
class Signary:
    """Reference table of Linear A signs with O(1) lookup by ID or phonetic value."""

    signs: list[SignInfo]
    metadata: dict[str, Any] = field(default_factory=dict)
    by_id: dict[str, SignInfo] = field(init=False)
    by_value: dict[str, SignInfo] = field(init=False)

    def __post_init__(self) -> None:
        self.by_id = {s.id: s for s in self.signs}
        self.by_value = {s.value: s for s in self.signs}

    def get(self, key: str) -> SignInfo | None:
        """Look up a sign by its phonetic/logographic value or AB/A code."""
        return self.by_value.get(key) or self.by_id.get(key)

    def get_cv(self, sign_value: str) -> tuple[str | None, str | None]:
        """Return (consonant, vowel) decomposition for a sign value or ID."""
        info = self.get(sign_value)
        if info is None:
            return (None, None)
        return (info.consonant, info.vowel)

    def syllabograms(self) -> list[SignInfo]:
        """Return all syllabogram signs."""
        return [s for s in self.signs if s.category == "syllabogram"]

    def cv_signs(self) -> list[SignInfo]:
        """Return all CV syllabograms (those with both consonant and vowel)."""
        return [s for s in self.signs if s.is_cv]

    def logograms(self) -> list[SignInfo]:
        """Return all logogram signs."""
        return [s for s in self.signs if s.category == "logogram"]

    def fractions(self) -> list[SignInfo]:
        """Return all fractional signs."""
        return [s for s in self.signs if s.category == "fraction"]

    def numerals(self) -> list[SignInfo]:
        """Return all numeral signs."""
        return [s for s in self.signs if s.category == "numeral"]


@dataclass
class LinearACorpus:
    """Container for the Linear A inscription corpus paired with its signary."""

    inscriptions: list[Inscription]
    signary: Signary
    metadata: dict[str, Any] = field(default_factory=dict)
    _by_id: dict[str, Inscription] = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self._by_id = {ins.id: ins for ins in self.inscriptions}

    def __len__(self) -> int:
        return len(self.inscriptions)

    def get_inscription(self, inscription_id: str) -> Inscription | None:
        """Retrieve a single inscription by ID (e.g., 'HT 13', 'IO Za 2')."""
        return self._by_id.get(inscription_id)

    def filter(
        self,
        *,
        site: str | None = None,
        genre: str | None = None,
        document_type: str | None = None,
    ) -> list[Inscription]:
        """Filter inscriptions by site code, genre, and/or document type."""
        result = self.inscriptions
        if site is not None:
            result = [ins for ins in result if ins.site == site]
        if genre is not None:
            result = [ins for ins in result if ins.genre == genre]
        if document_type is not None:
            result = [ins for ins in result if ins.document_type == document_type]
        return result

    def sites(self) -> list[str]:
        """Return sorted unique site codes present in the corpus."""
        return sorted({ins.site for ins in self.inscriptions})

    def genres(self) -> list[str]:
        """Return sorted unique genres present in the corpus."""
        return sorted({ins.genre for ins in self.inscriptions})

    def document_types(self) -> list[str]:
        """Return sorted unique document types present in the corpus."""
        return sorted({ins.document_type for ins in self.inscriptions})

    def all_tokens(self, token_type: str | None = None) -> list[Token]:
        """Return all tokens across the entire corpus, optionally filtered by type."""
        return [tok for ins in self.inscriptions for tok in ins.tokens(token_type)]

    def all_words(self) -> list[str]:
        """Return all syllabic word tokens across the corpus."""
        return [w for ins in self.inscriptions for w in ins.words()]

    def all_word_sign_sequences(self) -> list[list[str]]:
        """Return all word-level syllabogram sequences across the corpus."""
        return [seq for ins in self.inscriptions for seq in ins.syllabogram_sequences()]

    def all_syllabograms(self) -> list[str]:
        """Return all syllabogram occurrences across the corpus."""
        return [s for ins in self.inscriptions for s in ins.syllabograms()]

    def all_logograms(self) -> list[str]:
        """Return all logogram occurrences across the corpus."""
        return [lg for ins in self.inscriptions for lg in ins.logograms()]

    def all_numerals(self) -> list[float]:
        """Return all numeral values across the corpus."""
        return [n for ins in self.inscriptions for n in ins.numerals()]


def load_signary(path: Path | str | None = None) -> Signary:
    """Load the Linear A signary reference table from JSON."""
    target = Path(path) if path is not None else DEFAULT_SIGNARY_PATH
    payload = json.loads(target.read_text(encoding="utf-8"))
    signs = [SignInfo.from_dict(entry) for entry in payload.get("signs", [])]
    return Signary(signs=signs, metadata=payload.get("metadata", {}))


def load_corpus(
    corpus_path: Path | str | None = None,
    signary_path: Path | str | None = None,
) -> LinearACorpus:
    """Load the Linear A corpus and signary from JSON files."""
    c_path = Path(corpus_path) if corpus_path is not None else DEFAULT_CORPUS_PATH
    payload = json.loads(c_path.read_text(encoding="utf-8"))
    signary = load_signary(signary_path)
    inscriptions = [Inscription.from_dict(entry) for entry in payload.get("inscriptions", [])]
    return LinearACorpus(
        inscriptions=inscriptions,
        signary=signary,
        metadata=payload.get("metadata", {}),
    )
