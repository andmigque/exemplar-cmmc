"""Verify CMMC lookups and CLI contracts without changing the bundled files."""

import json
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from scripts import cmmc_cli as cli


class PracticesTest(unittest.TestCase):
    """Exercise the data checks and the search examples."""

    @classmethod
    def setUpClass(cls):
        """Load and validate the practice fixture once for the search tests.

        Args:
            None.

        Returns:
            Nothing.

        Raises:
            cli.DataError: If either file is unreadable.
            ImportError: If the JSON Schema validator is unavailable.
            cli.SchemaError: If the bundled data fails validation.
        """
        cls.data = cli.PracticeData.read_json(cli.PRACTICES_FILE)
        cls.schema = cli.PracticeData.read_json(cli.SCHEMA_FILE)
        cli.SchemaValidator.validate(cls.data, cls.schema)

    def test_every_id_and_numeric_suffix(self):
        for practice in self.data["practices"]:
            practice_id = practice["id"]
            for term in (practice_id, practice_id.split("-")[-1]):
                with self.subTest(term=term):
                    result = cli.PracticeSearch.search(self.data, (term,))
                    self.assertEqual(result.count, 1)
                    self.assertEqual(len(result.matches), 1)
                    match = result.matches[0]
                    for field, value in practice.items():
                        self.assertEqual(getattr(match, field), value)

    def test_typo_preserves_match_order(self):
        for term in ("multifactr", "multifactor"):
            with self.subTest(term=term):
                result = cli.PracticeSearch.search(self.data, (term,))
                self.assertEqual(result.count, 2)
                self.assertEqual([p.id for p in result.matches], ["IA.L2-3.5.3", "MA.L2-3.7.5"])

    def test_duplicate_and_inconsistent_data(self):
        for group, field, value in (
            ("domains", "code", self.data["domains"][1]["code"]),
            ("practices", "id", self.data["practices"][1]["id"]),
            ("practices", "domain", "MP"),
            ("practices", "domain_name", "Media Protection"),
        ):
            with self.subTest(group=group, field=field):
                data = deepcopy(self.data)
                data[group][0][field] = value
                with self.assertRaises(cli.SchemaError):
                    cli.SchemaValidator.validate(data, self.schema)


class CommandTest(unittest.TestCase):
    """Check exit status and both output channels."""

    def invoke(self, *args, options=()):
        return subprocess.run(
            [sys.executable, *options, cli.__file__, *args], capture_output=True, check=False
        )

    def test_display_is_byte_exact(self):
        """Check that display preserves every byte of the practice file.

        Args:
            None.

        Returns:
            Nothing.

        Raises:
            AssertionError: If display fails or changes the file bytes.
        """
        result = self.invoke("show", "practices")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, cli.PRACTICES_FILE.read_bytes())
        self.assertFalse(result.stderr)

    def test_quick_start_search(self):
        result = self.invoke("search", "multifactor", "AC.L2-3.1.1", "Media Protection")
        self.assertEqual(result.returncode, 0, result.stderr)
        practices = json.loads(result.stdout)["practices"]
        self.assertEqual(practices["count"], 12)
        self.assertEqual(len(practices["matches"]), 12)
        self.assertFalse(result.stderr)

    def test_empty_search(self):
        """Reject a search with no terms after splitting the input.

        Args:
            None.

        Returns:
            Nothing.

        Raises:
            AssertionError: If the CLI accepts the query or misreports the error.
        """
        result = self.invoke("search", ",")
        self.assertEqual(result.returncode, 2)
        self.assertFalse(result.stdout)
        self.assertIn(b"search needs at least one term", result.stderr)

    def test_missing_dependency(self):
        with patch.dict("os.environ", {"PYTHONPATH": ""}):
            result = self.invoke("show", "practices", options=("-S",))
        self.assertEqual(result.returncode, 6)
        report = json.loads(result.stdout)
        self.assertEqual(report["status"], "failed")
        self.assertIn("jsonschema", report["error"])
        self.assertEqual(report["error"], result.stderr.decode().strip())

    def test_missing_and_invalid_data(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "practices.json"
            for expected, status in ((5, "failed"), (7, "invalid")):
                if expected == 7:
                    path.write_text("{}", encoding="utf-8")
                out, err = StringIO(), StringIO()
                with self.subTest(expected=expected), patch.object(cli, "PRACTICES_FILE", path), \
                        patch.object(sys, "argv", ["cmmc_cli.py", "search", "AC"]), \
                        redirect_stdout(out), redirect_stderr(err):
                    self.assertEqual(cli.main(), expected)
                    report = json.loads(out.getvalue())
                    self.assertEqual(report["status"], status)
                    self.assertEqual(report["error"], err.getvalue().strip())
                    self.assertNotIn("practices", report)
