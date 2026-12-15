import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path

from turkish_asr_eval.cli import main


class CommandTests(unittest.TestCase):
    def test_compare(self):
        with redirect_stdout(io.StringIO()) as stream:
            main(["compare", "--reference", "-5", "--hypothesis", "5"])
        self.assertEqual(json.loads(stream.getvalue())["critical_errors"][0]["kind"], "number")

    def test_batch(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.csv"
            source.write_text("reference,hypothesis\n<script>,5\n", encoding="utf-8-sig")
            for ext in (".html", ".json"):
                output = source.with_suffix(ext)
                args = ["batch", "--raw", "--input", str(source), "--output", str(output)]
                main(args)
                text = output.read_text(encoding="utf-8")
                if ext == ".html":
                    self.assertIn("&lt;script&gt;", text)
                    self.assertNotIn("<script>", text)
                else:
                    self.assertEqual(json.loads(text)["wer"], 1)
                with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                    main(args)

    def test_bad_csv(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "bad.csv"
            source.write_text("reference,hypothesis\na\n", encoding="utf-8")
            with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                main(["batch", "--input", str(source), "--output", str(source.with_suffix(".json"))])
