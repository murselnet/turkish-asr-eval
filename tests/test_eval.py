import unittest

from turkish_asr_eval import evaluate, evaluate_batch, normalize_turkish


class TurkishTests(unittest.TestCase):
    def test_normalization(self):
        for source, expected in [
            ("IŞIK İZMİR’DE!", "ışık izmirde"),
            ("I\u0307stanbul'da", "istanbulda"),
            ("  Wi-Fi\t A_B ", "wi fi a b"),
            ("0 11 101 1000", "sıfır on bir yüz bir bin"),
            ("2005 001", "iki bin beş sıfır sıfır bir"),
            ("−5 +3", "eksi beş artı üç"),
            ("2,5 kilo", "iki virgül beş kilo"),
            ("TRT 1’i aç", "trt biri aç"),
            ("... ", ""),
        ]:
            with self.subTest(source=source):
                self.assertEqual(normalize_turkish(source), expected)
                self.assertEqual(normalize_turkish(expected), expected)

    def test_options(self):
        self.assertEqual(evaluate("kâr", "kar").wer, 1)
        self.assertEqual(evaluate("kâr", "kar", fold_circumflex=True).wer, 0)
        self.assertEqual(evaluate("İZMİR", "izmir", normalize=False).wer, 1)
        self.assertEqual(evaluate("5", "beş", normalize_numbers=False).wer, 1)

    def test_sign(self):
        self.assertEqual(evaluate("-5", "eksi beş").wer, 0)
        for expand in (True, False):
            self.assertGreater(evaluate("-5", "5", normalize_numbers=expand).wer, 0)

    def test_counts(self):
        r = evaluate("bir iki üç", "bir dört")
        self.assertEqual((r.hits, r.substitutions, r.deletions, r.insertions), (1, 1, 1, 0))
        self.assertAlmostEqual(r.wer, 2 / 3)
        self.assertAlmostEqual(evaluate("kar", "kal").cer, 1 / 3)

    def test_silence(self):
        for ref, hyp, expected in [("", "", 0), ("", "a b", 2), ("a b", "", 1)]:
            single = evaluate(ref, hyp)
            batch = evaluate_batch([ref], [hyp])
            self.assertEqual(single.wer, expected)
            self.assertEqual((batch.wer, batch.cer), (single.wer, single.cer))
        self.assertEqual(evaluate_batch([], []).results, ())

    def test_corpus(self):
        batch = evaluate_batch(iter(["a", "b c d"]), ["x", "b c d"])
        self.assertEqual(batch.wer, 0.25)
        self.assertAlmostEqual(batch.cer, 1 / 6)
        self.assertEqual(len(batch.results), 2)

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            evaluate_batch(["a"], [])
        with self.assertRaises(TypeError):
            evaluate_batch("a", "b")
        with self.assertRaises(TypeError):
            evaluate(None, "b")
