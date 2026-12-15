import json
import unittest
from pathlib import Path

from turkish_asr_eval import evaluate, evaluate_batch


class SemanticTests(unittest.TestCase):
    def test_opt_in_preserves_metrics(self):
        before = evaluate("1500 TL", "150 TL")
        after = evaluate("1500 TL", "150 TL", semantic=True)
        self.assertFalse(before.critical_errors)
        self.assertEqual((before.wer, before.cer), (after.wer, after.cer))
        self.assertEqual(after.numeric_errors[0].hypothesis, "yüz elli lira")

    def test_batch(self):
        result = evaluate_batch(["5", "gitme"], ["", "git"], semantic=True)
        self.assertEqual(result.results[0].numeric_errors[0].hypothesis, "")
        self.assertFalse(result.results[1].numeric_errors)
        self.assertEqual(result.results[1].critical_errors[0].kind, "negation")


def make_case(ref, hyp, expected):
    def test(self):
        findings = evaluate(ref, hyp, semantic=True).critical_errors
        self.assertEqual([f.kind for f in findings], expected, (ref, hyp, findings))
    return test


cases = json.loads(Path(__file__).with_name("cases.json").read_text(encoding="utf-8"))
for i, case in enumerate(cases):
    setattr(SemanticTests, f"test_{i:03}_{case[0].replace(' ', '_')}", make_case(*case))
