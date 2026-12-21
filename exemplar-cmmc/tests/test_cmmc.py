"""Verify CMMC lookups and CLI contracts without changing the bundled files."""

import json
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from io import BytesIO, StringIO, TextIOWrapper
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from scripts import cmmc_cli as cli


class PracticesTest(unittest.TestCase):
    """Exercise the data checks and the search examples."""

    @classmethod
    def setUpClass(cls) -> None:
        """Load and validate the practice fixture once for the search tests.

        Args:
            None.

        Returns:
            Nothing.

        Raises:
            cli.DataError: If the files or schema are unusable.
            cli.SchemaError: If the bundled data fails validation.
        """
        cls.data = cli.PracticeData.read_json(cli.PRACTICES_FILE).data
        cls.schema = cli.PracticeData.read_json(cli.SCHEMA_FILE).data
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


class DocumentTest(unittest.TestCase):
    """Check both CLI actions against disposable documents."""

    def test_display_reads_and_validates_one_snapshot(self) -> None:
        """Display exactly the validated bytes, including CRLF and trailing whitespace.

        Args:
            None.

        Returns:
            Nothing.

        Raises:
            AssertionError: If the CLI reads twice or changes the document.
        """
        raw = cli.PRACTICES_FILE.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n") + b"  "
        with TemporaryDirectory() as folder:
            path = Path(folder) / "practices.json"
            path.write_bytes(raw)
            output = BytesIO()
            with (
                patch.object(cli, "PRACTICES_FILE", path),
                patch.object(Path, "open", autospec=True, side_effect=Path.open) as opened,
                patch.object(sys, "argv", ["cmmc_cli.py", "show", "practices"]),
                TextIOWrapper(output, encoding="utf-8", write_through=True) as out,
                redirect_stdout(out),
                redirect_stderr(StringIO()) as err,
            ):
                self.assertEqual(cli.main(), 0, err.getvalue())
                self.assertEqual(output.getvalue(), raw)
                self.assertEqual([call.args[0] for call in opened.call_args_list].count(path), 1)
                self.assertFalse(err.getvalue())

    def test_unreadable_practices(self) -> None:
        """Stop both commands before exposing information from an unreadable file.

        Args:
            None.

        Returns:
            Nothing.

        Raises:
            AssertionError: If a failure includes practice data.
        """
        with patch.object(Path, "read_bytes", side_effect=OSError("test read error")):
            self.assert_rejected(5, "failed")

    def test_unusable_schema(self) -> None:
        """Handle malformed JSON and an invalid Draft 2020-12 definition alike.

        Args:
            None.

        Returns:
            Nothing.

        Raises:
            AssertionError: If the schema error escapes the CLI contract.
        """
        with TemporaryDirectory() as folder:
            path = Path(folder) / "practices.schema.json"
            for definition in ("{", '{"type":"not_a_type"}'):
                with self.subTest(definition=definition), patch.object(cli, "SCHEMA_FILE", path):
                    path.write_text(definition, encoding="utf-8")
                    self.assert_rejected(5, "failed")

    def test_schema_error_keeps_the_original_cause(self) -> None:
        """Translate schema definition errors while preserving diagnostics for debugging.

        Args:
            None.

        Returns:
            Nothing.

        Raises:
            AssertionError: If the validator loses the original exception.
        """
        from jsonschema.exceptions import SchemaError as InvalidSchema

        with self.assertRaises(cli.DataError) as raised:
            cli.SchemaValidator.validate({}, {"type": "not_a_type"})
        self.assertIsInstance(raised.exception.__cause__, InvalidSchema)

    def test_invalid_practice_ids(self) -> None:
        """Reject impossible practice numbers and family assignments in a full bundle.

        Args:
            None.

        Returns:
            Nothing.

        Raises:
            AssertionError: If an invalid ID is accepted or quoted.
        """
        data = json.loads(cli.PRACTICES_FILE.read_bytes())
        with TemporaryDirectory() as folder:
            path = Path(folder) / "practices.json"
            for practice_id in ("AC.L2-3.99.99", "AC.L2-3.1.23", "AC.L2-3.2.1"):
                with self.subTest(practice_id=practice_id), patch.object(cli, "PRACTICES_FILE", path):
                    data["practices"][0]["id"] = practice_id
                    path.write_text(json.dumps(data), encoding="utf-8")
                    self.assert_rejected(7, "invalid")

    def assert_rejected(self, exit_code: int, status: str) -> None:
        """Check that both actions return only a short, structured diagnostic.

        Args:
            exit_code: Expected process exit status.
            status: Expected JSON status.

        Returns:
            Nothing.

        Raises:
            AssertionError: If either action leaks data or reports a different error.
        """
        for action, value in (("search", "3.1.1"), ("show", "practices")):
            output = BytesIO()
            with (
                self.subTest(action=action),
                patch.object(sys, "argv", ["cmmc_cli.py", action, value]),
                TextIOWrapper(output, encoding="utf-8", write_through=True) as out,
                redirect_stdout(out),
                redirect_stderr(StringIO()) as err,
            ):
                self.assertEqual(cli.main(), exit_code)
                report = json.loads(output.getvalue())
                self.assertEqual(report, {"command": action, "status": status, "error": report["error"]})
                self.assertTrue(report["error"])
                self.assertLessEqual(len(report["error"]), cli.MESSAGE_MAX_LENGTH)
                self.assertEqual(err.getvalue(), report["error"] + "\n")
                self.assertNotIn("Authorized Access Control", report["error"])
