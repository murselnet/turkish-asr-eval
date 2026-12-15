"""Word and character error rates for aligned utterance pairs."""

from dataclasses import dataclass
from typing import Iterable

import jiwer

from .normalization import normalize_turkish


@dataclass(frozen=True)
class Result:
    """Scored transcripts. Rates are fractions, counts are words."""

    reference: str
    hypothesis: str
    wer: float
    cer: float
    substitutions: int
    deletions: int
    insertions: int
    hits: int


@dataclass(frozen=True)
class BatchResult:
    """Corpus rates and individual results in input order."""

    wer: float
    cer: float
    results: tuple[Result, ...]


def evaluate(
    reference: str,
    hypothesis: str,
    *,
    normalize: bool = True,
    normalize_numbers: bool = True,
    fold_circumflex: bool = False,
) -> Result:
    """Score one pair. Set normalize=False to use jiwer's default transforms only."""
    if not isinstance(reference, str) or not isinstance(hypothesis, str):
        raise TypeError("Expected two strings")
    if normalize:
        options = dict(normalize_numbers=normalize_numbers, fold_circumflex=fold_circumflex)
        reference = normalize_turkish(reference, **options)
        hypothesis = normalize_turkish(hypothesis, **options)
    words = jiwer.process_words(reference, hypothesis)
    return Result(
        reference, hypothesis, words.wer, jiwer.cer(reference, hypothesis),
        words.substitutions, words.deletions, words.insertions, words.hits,
    )


def evaluate_batch(
    references: Iterable[str],
    hypotheses: Iterable[str],
    *,
    normalize: bool = True,
    normalize_numbers: bool = True,
    fold_circumflex: bool = False,
) -> BatchResult:
    """Score equal-length iterables without aligning across utterance boundaries."""
    if isinstance(references, str) or isinstance(hypotheses, str):
        raise TypeError("For individual strings use evaluate()")
    results = tuple(
        evaluate(
            ref, hyp, normalize=normalize, normalize_numbers=normalize_numbers,
            fold_circumflex=fold_circumflex,
        )
        for ref, hyp in zip(references, hypotheses, strict=True)
    )
    if not results:
        return BatchResult(0.0, 0.0, ())
    refs = [r.reference for r in results]
    hyps = [r.hypothesis for r in results]
    return BatchResult(jiwer.wer(refs, hyps), jiwer.cer(refs, hyps), results)
