# Contributing

Open an issue with a short synthetic example, the actual output and your expected result.
Do not include personal transcripts or credentials.

Install with `python -m pip install -e .` in a virtual environment. Run
`python -m unittest discover -s tests` and `node tests/browser.cjs` from the repository root.
For rule changes, add a positive example and a counterexample to `tests/cases.json`
and check both Python and browser implementations. Test fixtures use
`[reference, hypothesis, expected_flag_kinds]`.
