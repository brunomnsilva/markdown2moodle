"""Check process status for synthetic quizzes."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "md2moodle.py"


class TestExitStatus(unittest.TestCase):
    def run_cli(self, args, cwd):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            cwd=cwd,
            capture_output=True,
            text=True,
        )

    def test_missing_input_returns_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = self.run_cli(["missing.md"], tmp)
            self.assertNotEqual(output.returncode, 0)
            self.assertIn("Markdown file not found", output.stdout)

    def test_no_arguments_returns_usage_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = self.run_cli([], tmp)
            self.assertNotEqual(output.returncode, 0)
            self.assertIn("Usage", output.stderr)
            self.assertNotIn("Traceback", output.stderr)

    def test_extra_arguments_return_usage_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = self.run_cli(["quiz.md", "stdout", "extra"], tmp)
            self.assertNotEqual(output.returncode, 0)
            self.assertIn("Usage", output.stderr)

    def test_malformed_quiz_returns_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "invalid.md").write_text("Not a question or header\n", encoding="utf-8")
            output = self.run_cli(["invalid.md"], tmp)
            self.assertNotEqual(output.returncode, 0)
            self.assertIn("Error at line 1", output.stderr)
            self.assertFalse((root / "out").exists())

    def test_successful_quiz_returns_success(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "quiz.md").write_text(
                "# Demo\n\n---\nWhat is 2 + 2?\n\n- !4\n- 5\n",
                encoding="utf-8",
            )
            output = self.run_cli(["quiz.md"], tmp)
            self.assertEqual(output.returncode, 0, output.stdout + output.stderr)
            files = list((root / "out").glob("*.xml"))
            self.assertEqual(len(files), 1, output.stdout + output.stderr)
            self.assertIn("What is 2 + 2?", files[0].read_text())


if __name__ == "__main__":
    unittest.main()
