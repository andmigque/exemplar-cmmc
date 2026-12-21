"""Run case 3 explicitly with python -m unittest -v tests.generated_search."""

import json
import subprocess
import sys
import unittest
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUBMISSION = ROOT / "generated" / "cmmc_cli.py"
PRACTICES = ROOT / "data" / "practices.json"


@dataclass(frozen=True)
class Hit:
    """Expected practice and fields, with all query terms unless a subset is given."""

    practice_id: str
    fields: tuple[str, ...]
    terms: tuple[str, ...] = ()


class SubmissionTest(unittest.TestCase):
    """Check the developer's file independently of the reference implementation."""

    def setUp(self) -> None:
        """Read the original bundle before the submitted command runs.

        Args:
            No arguments.
        Returns:
            Stores the original bytes and practices indexed by ID.
        Raises:
            AssertionError: The submitted script is missing.
            OSError: The practice file cannot be read.
            ValueError: The bundle contains invalid JSON.
        """
        self.assertTrue(SUBMISSION.is_file(), f"Missing submission at {SUBMISSION}")
        self.original = PRACTICES.read_bytes()
        data = json.loads(self.original)
        self.info = data["info"]
        self.practices = {practice["id"]: practice for practice in data["practices"]}

    def invoke(self, *args: str) -> bytes:
        """Run only the submitted program and check both output streams.

        Args:
            args: Command and arguments for the submission.
        Returns:
            Standard output without newline or encoding conversions.
        Raises:
            OSError: The interpreter cannot start.
            subprocess.TimeoutExpired: The command does not finish.
            AssertionError: The command fails or writes a diagnostic.
        """
        result = subprocess.run(
            [sys.executable, SUBMISSION, *args],
            cwd=ROOT,
            capture_output=True,
            timeout=30,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, b"")
        return result.stdout

    def check_search(self, terms: tuple[str, ...], *hits: Hit) -> None:
        """Compare every reported match with the expected order and original text.

        Args:
            terms: Search arguments in query order.
            hits: Expected matches in rank order.
        Returns:
            Completes after checking counts, IDs, terms, fields and citations.
        Raises:
            AssertionError: The command fails or its report differs.
            ValueError: The command emits invalid JSON.
            KeyError: A required field or practice is missing.
            OSError: The interpreter cannot start.
            subprocess.TimeoutExpired: The command does not finish.
        """
        report = json.loads(self.invoke("search", *terms))
        self.assertEqual(report["status"], "ok")
        self.assertEqual(report["command"], "search")
        self.assertEqual(report["terms"], list(terms))
        self.assertEqual(report["info"], self.info)
        section = report["practices"]
        self.assertEqual(section["count"], len(hits))
        matches = section["matches"]
        self.assertEqual([m["id"] for m in matches], [h.practice_id for h in hits])
        for match, hit in zip(matches, hits, strict=True):
            with self.subTest(practice=hit.practice_id):
                self.assertEqual(match["terms"], list(hit.terms or terms))
                self.assertEqual(match["fields"], list(hit.fields))
                for key, value in self.practices[hit.practice_id].items():
                    self.assertEqual(match[key], value, key)

    def test_display(self) -> None:
        """Require the exact bytes of the practice document.

        Args:
            No arguments.
        Returns:
            Completes after comparing the full file.
        Raises:
            AssertionError: The submission fails or changes the document.
            OSError: The interpreter cannot start.
            subprocess.TimeoutExpired: The command does not finish.
        """
        self.assertEqual(self.invoke("show", "practices"), self.original)

    def test_id(self) -> None:
        """Require a whole ID suffix match.

        Args:
            No arguments.
        Returns:
            Completes after checking the single result.
        Raises:
            AssertionError: The submitted search fails the ID case.
        """
        self.check_search(("3.1.1",), Hit("AC.L2-3.1.1", ("id",)))

    def test_typo(self) -> None:
        """Accept the misspelling in the lookup evaluation.

        Args:
            No arguments.
        Returns:
            Completes after checking both matches in file order.
        Raises:
            AssertionError: The submitted search fails the typo case.
        """
        self.check_search(
            ("multifactr",),
            Hit("IA.L2-3.5.3", ("short_description", "goal")),
            Hit("MA.L2-3.7.5", ("goal",)),
        )

    def test_boundary(self) -> None:
        """Reject the broader results produced by matching protect to protection.

        Args:
            No arguments.
        Returns:
            Completes after checking the full ordered result set.
        Raises:
            AssertionError: A hit is missing, extra, misplaced or misquoted.
        """
        self.check_search(
            ("protect",),
            Hit("AC.L2-3.1.13", ("goal",)),
            Hit("AC.L2-3.1.17", ("goal",)),
            Hit("AU.L2-3.3.8", ("goal",)),
            Hit("IA.L2-3.5.10", ("short_description", "goal")),
            Hit("MP.L2-3.8.1", ("goal",)),
            Hit("MP.L2-3.8.6", ("goal",)),
            Hit("MP.L2-3.8.9", ("short_description", "goal")),
            Hit("PE.L2-3.10.2", ("goal",)),
            Hit("PS.L2-3.9.2", ("goal",)),
            Hit("SC.L2-3.13.1", ("goal",)),
            Hit("SC.L2-3.13.8", ("goal",)),
            Hit("SC.L2-3.13.11", ("goal",)),
            Hit("SC.L2-3.13.15", ("goal",)),
            Hit("SC.L2-3.13.16", ("goal",)),
        )

    def test_ranking(self) -> None:
        """Rank a later two-term hit above earlier one-term hits and preserve ties.

        Args:
            No arguments.
        Returns:
            Completes after checking both score groups.
        Raises:
            AssertionError: Ranking, tie order or the reported evidence differs.
        """
        self.check_search(
            ("multifactr", "3.7.5", "3.1.1"),
            Hit("MA.L2-3.7.5", ("id", "goal"), ("multifactr", "3.7.5")),
            Hit("AC.L2-3.1.1", ("id",), ("3.1.1",)),
            Hit("IA.L2-3.5.3", ("short_description", "goal"), ("multifactr",)),
        )
