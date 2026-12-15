"""CLI for individual comparisons and UTF-8 CSV reports."""

import argparse
import csv
import html
import json
from dataclasses import asdict
from pathlib import Path

from .metrics import evaluate, evaluate_batch


def _report(result):
    rows = []
    for item in result.results:
        findings = "; ".join(
            f"{f.kind}: {f.reference or '∅'} → {f.hypothesis or '∅'}"
            for f in item.critical_errors
        )
        cells = [item.reference, item.hypothesis, f"{item.wer:.2%}", f"{item.cer:.2%}", findings]
        rows.append("<tr>" + "".join(f"<td>{html.escape(c)}</td>" for c in cells) + "</tr>")
    return (
        '<!doctype html><meta charset="utf-8"><title>Turkish ASR Eval</title>'
        '<style>body{font:16px system-ui;margin:4%;color:#182847}'
        'td,th{padding:10px;border-bottom:1px solid #ddd;text-align:left}</style>'
        f"<h1>Turkish ASR Eval</h1><p>WER {result.wer:.2%} · CER {result.cer:.2%}</p>"
        "<table><tr><th>Reference</th><th>Hypothesis</th><th>WER</th>"
        "<th>CER</th><th>Review flags</th></tr>" + "".join(rows) + "</table>"
    )


def main(argv=None):
    parser = argparse.ArgumentParser(prog="turkish-asr-eval")
    commands = parser.add_subparsers(dest="command", required=True)
    single = commands.add_parser("compare", help="Score a pair and print JSON")
    single.add_argument("--reference", required=True)
    single.add_argument("--hypothesis", required=True)
    batch = commands.add_parser("batch", help="Score CSV with reference,hypothesis columns")
    batch.add_argument("--input", type=Path, required=True)
    batch.add_argument("--output", type=Path, required=True, help="New .json or .html file")
    for cmd in (single, batch):
        cmd.add_argument("--raw", action="store_true", help="Disable normalization for WER/CER")
        cmd.add_argument("--no-semantic", action="store_true", help="Disable review flags")
    args = parser.parse_args(argv)
    options = dict(semantic=not args.no_semantic, normalize=not args.raw)
    if args.command == "compare":
        result = evaluate(args.reference, args.hypothesis, **options)
        print(json.dumps(asdict(result), indent=2))
        return

    try:
        if args.output.suffix not in {".json", ".html"}:
            parser.error("Output must end in .json or .html")
        with args.input.open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream, strict=True)
            if not {"reference", "hypothesis"}.issubset(reader.fieldnames or []):
                parser.error("Expected reference,hypothesis headers")
            refs, hyps = [], []
            for row in reader:
                if None in row or None in row.values():
                    parser.error(f"Invalid CSV row {reader.line_num}")
                refs.append(row["reference"])
                hyps.append(row["hypothesis"])
        result = evaluate_batch(refs, hyps, **options)
        content = _report(result) if args.output.suffix == ".html" else json.dumps(
            asdict(result), ensure_ascii=False, indent=2
        )
        with args.output.open("x", encoding="utf-8") as stream:
            stream.write(content)
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
