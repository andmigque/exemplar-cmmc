"""Check a GitHub pull request against the repository template."""

import json
import os
import re
from dataclasses import dataclass
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parents[1] / "PULL_REQUEST_TEMPLATE.md"


@dataclass(frozen=True)
class PullRequest:
    """Keep the title and Markdown body together for validation."""

    title: str
    body: str

    def validate(self, template: str) -> None:
        """Require a complete title and content under both template headings.

        Args:
            template: The repository's Markdown pull request template.
        Returns:
            Completes when the title and all sections are present.
        Raises:
            ValueError: The title is split or a section is missing or incomplete.
        """
        title = self.title.strip()
        body = re.sub(r"<!--.*?-->", "", self.body, flags=re.DOTALL).strip()
        ellipses = ("...", "…")
        if not title or title.endswith(ellipses) or body.startswith(ellipses):
            raise ValueError("Put the complete title in the title field.")

        headings = [line for line in template.splitlines() if line.startswith("## ")]
        lines = "\n".join(line.rstrip() for line in body.splitlines())
        parts = re.split(r"^(## .+)$", lines, flags=re.MULTILINE)
        if not headings or parts[1::2] != headings:
            raise ValueError("Keep the template headings in order. See AGENTS.md.")
        for heading, content in zip(headings, parts[2::2], strict=True):
            if not content.strip() or any(
                line.strip() in ellipses for line in content.splitlines()
            ):
                raise ValueError(f"Replace the placeholder under {heading}.")


def main() -> int:
    """Check the pull request from the GitHub Actions event file.

    Args:
        No arguments.
    Returns:
        Zero for a complete submission or one for an incomplete submission.
    Raises:
        KeyError: The event path or required pull request fields are missing.
        OSError: The template or event file cannot be read.
        ValueError: The event contains invalid JSON.
    """
    event = json.loads(
        Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8")
    )
    request = event["pull_request"]
    pull_request = PullRequest(request["title"], request.get("body") or "")
    template = TEMPLATE.read_text(encoding="utf-8")
    try:
        pull_request.validate(template)
    except ValueError as error:
        print(f"::error::{error}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
