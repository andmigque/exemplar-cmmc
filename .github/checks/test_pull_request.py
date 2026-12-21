"""Exercise the repository template and its failure cases."""

import unittest

from pull_request import TEMPLATE, PullRequest


class PullRequestTest(unittest.TestCase):
    """Check proposed descriptions against the tracked template."""

    title = "Run the CMMC suite from the skill directory"
    template = TEMPLATE.read_text(encoding="utf-8")
    summary = "Corrected the test directory. All 37 tests passed on Python 3.12."
    complete = template.replace("...", summary, 1).replace("...", "None")

    def test_completed_template(self) -> None:
        """Accept explicit no-issue text and links with Windows line endings.

        Args:
            No arguments.
        Returns:
            Completes after both valid descriptions pass.
        Raises:
            ValueError: A completed submission fails validation.
        """
        PullRequest(self.title, self.complete).validate(self.template)
        linked = self.complete.replace("None", "Closes #10").replace("\n", "\r\n")
        PullRequest(self.title, linked).validate(self.template)

    def test_incomplete_sections(self) -> None:
        """Reject missing, reordered, blank and unchanged sections.

        Args:
            No arguments.
        Returns:
            Completes after each incomplete submission is checked.
        Raises:
            AssertionError: A defective submission passes validation.
        """
        first, second = self.complete.strip().split("\n\n## ")
        for body in (
            "",
            first,
            f"## {second}\n\n{first}",
            self.template,
            self.template.replace("...", self.summary, 1),
            self.complete.replace(self.summary, "  "),
            self.complete.replace("None", "<!-- pending -->"),
            self.complete.replace("None", "  …  "),
        ):
            with self.subTest(body=body), self.assertRaises(ValueError):
                PullRequest(self.title, body).validate(self.template)

    def test_split_title(self) -> None:
        """Reject a truncated title even when both headings are present.

        Args:
            No arguments.
        Returns:
            Completes after checking both forms of ellipsis.
        Raises:
            AssertionError: A title fragment passes validation.
        """
        for marker in ("…", "..."):
            with self.subTest(marker=marker), self.assertRaises(ValueError):
                PullRequest(f"Run the CMMC suite {marker}", self.complete).validate(
                    self.template
                )
            with self.subTest(marker=marker), self.assertRaises(ValueError):
                PullRequest(self.title, f"{marker}lookups\n{self.complete}").validate(
                    self.template
                )
