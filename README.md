# Turkish ASR Eval

[![PyPI](https://img.shields.io/pypi/v/turkish-asr-eval)](https://pypi.org/project/turkish-asr-eval/)
[![Tests](https://github.com/murselnet/turkish-asr-eval/actions/workflows/ci.yml/badge.svg)](https://github.com/murselnet/turkish-asr-eval/actions/workflows/ci.yml)
[![Demo](https://img.shields.io/badge/Hugging_Face-Spaces-ffca28)](https://huggingface.co/spaces/murselnet/turkish-asr-eval)
[![Downloads](https://img.shields.io/pypi/dm/turkish-asr-eval)](https://pypi.org/project/turkish-asr-eval/)

[Türkçe](https://github.com/murselnet/turkish-asr-eval/blob/main/README.tr.md) · [Changelog](https://github.com/murselnet/turkish-asr-eval/blob/main/CHANGELOG.md)

Score Turkish speech recognition transcripts offline with Python 3.10+ and jiwer 4.
The library takes text pairs. No audio, API key or model download is required.

[Live demo on Hugging Face Spaces](https://huggingface.co/spaces/murselnet/turkish-asr-eval) · [Python package on PyPI](https://pypi.org/project/turkish-asr-eval/) · [Report an issue](https://github.com/murselnet/turkish-asr-eval/issues)

## Try it in your browser

Open the [Hugging Face Space](https://huggingface.co/spaces/murselnet/turkish-asr-eval) and choose a sample or paste a reference transcript and your model's prediction.
Select **Değerlendir** (or **Evaluate** in English) to see word and character error rates, inspect word changes and download JSON or CSV results.

The demo processes text locally in JavaScript. Equally optimal word alignments can differ. Use the Python package for reproducible scores.

## Install from PyPI

Install the latest release of [turkish-asr-eval](https://pypi.org/project/turkish-asr-eval/) in your virtual environment.

```bash
python -m pip install turkish-asr-eval
```

To reproduce the [0.2.0 release](https://pypi.org/project/turkish-asr-eval/0.2.0/), use `python -m pip install turkish-asr-eval==0.2.0`.

## Quick start

```python
from turkish_asr_eval import evaluate, evaluate_batch, normalize_turkish

print(normalize_turkish("İZMİR’DE -5 derece!"))  # izmirde eksi beş derece
score = evaluate("Hava -5 derece", "Hava 5 derece")
print(score.wer, score.deletions)  # 0.25 1
print(score.reference, score.hypothesis)  # scored texts

batch = evaluate_batch(["İZMİR", "bir iki üç"], ["izmir", "bir iki dört"])
print(batch.wer)  # 0.25
print(batch.results[1].substitutions)  # 1
```

## Review flags

```python
from turkish_asr_eval import evaluate

result = evaluate("1500 TL gönder", "150 TL gönder", semantic=True)
print(result.numeric_errors[0].kind)  # money
print(result.critical_errors[0].hypothesis)  # yüz elli lira
```

Pass `semantic=True` to either Python function to add review flags to each pair.
WER and CER remain unchanged. The checks use the original strings even in raw mode.
`critical_errors` contains Finding objects with kind, reference and hypothesis.
An empty side means a missing expression. `numeric_errors` includes number and money flags.

| Kind | Example | Check |
| --- | --- | --- |
| number | −5 → 5, %25 → %26 | Signed numbers, percentages and Turkish number words |
| money | 1.250,50 TL → 125 TL | Lira and kuruş, USD, EUR and common symbols |
| date | 15.12.2026 → 16 Aralık 2026 | Day first with month names or numeric dates |
| time | 14:30 → 14:00 | 24-hour times and phrases starting with saat |
| negation | iptal etmeyin → iptal edin | Marker counts including değil, yok and selected verb forms |

These are prompts for human review. The rules compare expressions in order by kind,
without resolving their context, validating calendar dates or inferring intent.
Adjacent values can merge. Ambiguous words such as *bir* or *yüz* can trigger
false positives. Unrecognized verb forms and changes with equal negation counts
can be missed. Browser flags summarize each kind, Python reports changed spans.

## Command line

```bash
turkish-asr-eval compare --reference "Kartımı iptal etmeyin" --hypothesis "Kartımı iptal edin"
turkish-asr-eval batch --input examples/pairs.csv --output report.html
```

Compare prints JSON. Batch reads [UTF-8 CSV](https://github.com/murselnet/turkish-asr-eval/blob/main/examples/pairs.csv)
with reference and hypothesis columns and writes a new .html or .json file.
Flags are on by default in the CLI. Use `--no-semantic` to disable them or
`--raw` to skip Turkish normalization for error rates. Reports contain transcript text.

## Scoring policy

- WER and CER are fractions. Multiply by 100 for percentages. CER includes internal spaces.
  Batch scores use total edit counts and reference lengths across aligned pairs.
  Unequal input lengths raise ValueError. An empty batch returns zero rates.
- When all references are silent, jiwer 4 reports the insertion count as the rate.
  Scores can exceed one.
- Default normalization applies NFC, Turkish casing, apostrophe joining, punctuation
  cleanup and whitespace collapsing. Use `fold_circumflex=True` to equate kâr and kar.
- Signed integers through 999999 and simple decimal commas are expanded.
  Leading-zero and longer digit strings are read digit by digit.
  `normalize_numbers=False` preserves digits, signs and commas.
  Use `normalize=False` for jiwer's default preprocessing alone.
- Dates, grouped thousands, currency, abbreviations, suffix pronunciation and
  semantic equivalence (such as “iki buçuk” and “2,5”) are outside this version.
  Inspect the scored texts before interpreting results.

## Development

To install from a local checkout, run `python -m pip install .` in the repository root.
After installation run `python -m unittest discover -s tests -v`.
Build with `python -m build` using the build package.
