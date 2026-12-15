"""Offline evaluation of Turkish ASR transcripts."""

from .metrics import BatchResult, Result, evaluate, evaluate_batch
from .normalization import normalize_turkish

__all__ = ["BatchResult", "Result", "evaluate", "evaluate_batch", "normalize_turkish"]
