"""Search the CMMC Level 2 practices.

The practices ship with the skill under data/. Every run validates them
against their schema, then searches them with plain-text terms. Every run prints one JSON object to
standard output, except `show`, which prints the practice document itself.

    .venv/bin/python scripts/cmmc_cli.py search "multifactor" "AC.L2-3.1.1"
    .venv/bin/python scripts/cmmc_cli.py show practices
"""

from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from jsonschema import ValidationError

EXIT_OK = 0
EXIT_USAGE = 2
EXIT_FAILED = 5
EXIT_MISSING_DEPENDENCY = 6
EXIT_INVALID = 7

SKILL_ROOT = Path(__file__).resolve().parent.parent
PRACTICES_FILE = SKILL_ROOT / "data" / "practices.json"
SCHEMA_FILE = SKILL_ROOT / "schema" / "practices.schema.json"

FUZZY_CUTOFF = 0.85
FUZZY_MIN_LENGTH = 5
SCHEMA_ERRORS_SHOWN = 3
MESSAGE_MAX_LENGTH = 200
# Output field name mapped to the practice key it reads, in search order.
SEARCHED_FIELDS = {
    "id": "id",
    "short_description": "short_description",
    "goal": "goal",
    "domain": "domain",
    "domain_name": "domain_name",
}


@dataclass(frozen=True)
class DocumentRecord:
    """The original UTF-8 bytes and the JSON object parsed from those bytes."""

    raw: bytes
    data: dict


@dataclass(frozen=True)
class InfoRecord:
    """The title and CMMC level of the practice data.

    >>> InfoRecord(title="CMMC Level 2 Practices", level=2).level
    2
    """

    title: str
    level: int


@dataclass(frozen=True)
class PracticeMatchRecord:
    """One CMMC practice that holds at least one search term.

    >>> PracticeMatchRecord(id="AC.L2-3.1.1", domain="AC", domain_name="Access Control",
    ...     short_description="Authorized Access Control", goal="Limit information system access.",
    ...     terms=("AC.L2-3.1.1",), fields=("id",)).id
    'AC.L2-3.1.1'
    """

    id: str
    domain: str
    domain_name: str
    short_description: str
    goal: str
    terms: tuple[str, ...]
    fields: tuple[str, ...]


@dataclass(frozen=True)
class SectionRecord:
    """The matching practices and how many there are.

    >>> SectionRecord(count=0, matches=())
    SectionRecord(count=0, matches=())
    """

    count: int
    matches: tuple[PracticeMatchRecord, ...]


@dataclass(frozen=True)
class CommandRecord:
    """The command line, converted to typed values.

    document is empty unless the action is show.

    >>> CommandRecord(action="search", terms=("AI",), document="").terms
    ('AI',)
    """

    action: str
    terms: tuple[str, ...]
    document: str


class DataError(Exception):
    """Raised when a document cannot be read or the schema is unusable."""


class SchemaError(Exception):
    """Raised when the practice data fails validation against its schema."""


class PracticeData:
    """Read the CMMC practice data that ships with the skill."""

    @staticmethod
    def read_json(path: Path) -> DocumentRecord:
        """Read a JSON object and retain its original bytes for display.

        Args:
            path: The file to read.

        Returns:
            The source bytes and the parsed object.

        Raises:
            DataError: If the file is missing, unreadable, or not a JSON
                object. The original error is chained as the cause.
        """
        try:
            raw = path.read_bytes()
            data = json.loads(raw.decode("utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
            raise DataError(f"Cannot read {path}: {error}") from error
        if not isinstance(data, dict):
            raise DataError(f"{path} does not hold a JSON object")
        return DocumentRecord(raw=raw, data=data)

    @staticmethod
    def info(data: dict) -> InfoRecord:
        """Return where validated practice data comes from.

        Args:
            data: Practice data that passed SchemaValidator.validate().

        Returns:
            The title and level.

        Raises:
            Nothing: validated data holds every field.
        """
        info = data["info"]
        return InfoRecord(title=info["title"], level=info["level"])


class SchemaValidator:
    """Validate the practice data against its JSON Schema (Draft 2020-12)."""

    @staticmethod
    def validate(data: dict, schema: dict) -> None:
        """Accept the data, or raise the first schema violations.

        Args:
            data: The parsed practice data.
            schema: The bundled JSON Schema.

        Returns:
            None when the practices pass all validation checks.

        Raises:
            ImportError: If the JSON Schema validator is unavailable.
            DataError: If the schema definition violates Draft 2020-12.
            SchemaError: If the data violates the schema or has inconsistent IDs or domains.
        """
        from jsonschema import Draft202012Validator
        from jsonschema.exceptions import SchemaError as InvalidSchema

        try:
            Draft202012Validator.check_schema(schema)
        except InvalidSchema as error:
            raise DataError(f"{SCHEMA_FILE.name} is not a valid Draft 2020-12 schema") from error

        errors = sorted(
            Draft202012Validator(schema).iter_errors(data),
            key=lambda error: [str(part) for part in error.path],
        )
        if errors:
            shown = "; ".join(
                f"{'.'.join(str(part) for part in error.path) or '(root)'}: "
                f"{SchemaValidator._message(error)}"
                for error in errors[:SCHEMA_ERRORS_SHOWN]
            )
            noun = "violation" if len(errors) == 1 else "violations"
            raise SchemaError(f"{PRACTICES_FILE.name} has {len(errors)} schema {noun}: {shown}")

        domains = {entry["code"]: entry["name"] for entry in data["domains"]}
        if len(domains) != len(data["domains"]):
            raise SchemaError("Duplicate domain code")
        seen = set()
        for practice in data["practices"]:
            practice_id = practice["id"]
            if practice_id in seen:
                raise SchemaError(f"Duplicate practice ID: {practice_id}")
            seen.add(practice_id)
            code = practice["domain"]
            if not practice_id.startswith(code + ".") or domains.get(code) != practice["domain_name"]:
                raise SchemaError(f"Inconsistent domain for {practice_id}")

    # Private because only validate() turns violations into a report message.
    @staticmethod
    def _message(error: ValidationError) -> str:
        """Return the violation message, without the offending value when that value is long.

        jsonschema puts the whole offending value in its message, so a short
        practices list would print every practice.

        Args:
            error: One schema violation.

        Returns:
            jsonschema's message when it is MESSAGE_MAX_LENGTH characters or
            fewer, else the failed keyword with a short explanation.

        Raises:
            Nothing.
        """
        if len(error.message) <= MESSAGE_MAX_LENGTH:
            return error.message
        if error.validator == "enum":
            return "value is outside the allowed set"
        return f"fails {error.validator} {error.validator_value!r}"


class TermMatcher:
    """Match plain-text terms against text, tolerating case, punctuation, and small typos.

    Text and terms are compared after normalize(): case folded, and every run
    of punctuation or spaces turned into one space. A term matches whole
    words only, so "3.1.1" matches "AC.L2-3.1.1" and skips "AC.L2-3.1.10". A
    word of FUZZY_MIN_LENGTH or more characters also matches vocabulary words
    at least FUZZY_CUTOFF similar to it, so "multifactr" matches "multifactor".

    >>> TermMatcher(("3.1.1",), "AC.L2-3.1.1 AC.L2-3.1.10").hits("AC.L2-3.1.10")
    ()
    >>> matcher = TermMatcher(("multifactr",), "multifactor authentication")
    >>> matcher.hits("Multifactor Authentication")
    ('multifactr',)
    """

    def __init__(self, terms: tuple[str, ...], corpus: str) -> None:
        """Compile one pattern per term against the words of the corpus.

        Args:
            terms: The search terms, as the user typed them.
            corpus: All text that will be searched; its words are the
                vocabulary for typo tolerance.

        Returns:
            None. Stores the compiled patterns on this matcher.

        Raises:
            Nothing.
        """
        vocabulary = sorted(set(self.normalize(corpus).split()))
        self._patterns = tuple(
            (term, re.compile(self._pattern(term, vocabulary))) for term in terms
        )

    @staticmethod
    def normalize(text: str) -> str:
        """Return text case folded, with punctuation and spaces collapsed to single spaces.

        Args:
            text: Any text.

        Returns:
            The normalized text.

        Raises:
            Nothing.

        >>> TermMatcher.normalize("AC.L2-3.1.1")
        'ac l2 3 1 1'
        """
        return re.sub(r"[\W_]+", " ", text.casefold())

    def hits(self, text: str) -> tuple[str, ...]:
        """Return the terms that appear in the text, in the order the user gave them.

        Args:
            text: The text to test.

        Returns:
            Every term that matches; empty when none does.

        Raises:
            Nothing.
        """
        normalized = self.normalize(text)
        return tuple(term for term, pattern in self._patterns if pattern.search(normalized))

    # Private because the pattern format is an internal detail of hits().
    @staticmethod
    def _pattern(term: str, vocabulary: list[str]) -> str:
        """Return a whole-word regular expression for a term and its close spellings.

        Args:
            term: One search term.
            vocabulary: The normalized words of the corpus.

        Returns:
            A pattern for normalized text.

        Raises:
            Nothing.
        """
        words = []
        for word in TermMatcher.normalize(term).split():
            spellings = {word}
            if len(word) >= FUZZY_MIN_LENGTH:
                spellings.update(
                    difflib.get_close_matches(word, vocabulary, n=10, cutoff=FUZZY_CUTOFF)
                )
            longest_first = sorted(spellings, key=len, reverse=True)
            words.append("(?:" + "|".join(map(re.escape, longest_first)) + ")")
        return r"(?<!\w)" + " ".join(words) + r"(?!\w)"


class PracticeSearch:
    """Find search terms in the CMMC Level 2 practices."""

    @staticmethod
    def search(data: dict, terms: tuple[str, ...]) -> SectionRecord:
        """Return every practice that holds a term in a searched field.

        Searched fields: practice ID, short description, goal, domain code,
        and domain name. Practices that hit more terms come first; ties keep
        the practice order of the data file.

        Args:
            data: Practice data that passed SchemaValidator.validate().
            terms: The search terms.

        Returns:
            The number of matching practices and the practices.

        Raises:
            Nothing: validated data holds every searched field.
        """
        practices = data["practices"]
        corpus = " ".join(
            practice[key] for practice in practices for key in SEARCHED_FIELDS.values()
        )
        matcher = TermMatcher(terms, corpus)
        matches = []
        for practice in practices:
            hits = {name: matcher.hits(practice[key]) for name, key in SEARCHED_FIELDS.items()}
            hit_terms = {term for found in hits.values() for term in found}
            if hit_terms:
                matches.append(PracticeMatchRecord(
                    id=practice["id"],
                    domain=practice["domain"],
                    domain_name=practice["domain_name"],
                    short_description=practice["short_description"],
                    goal=practice["goal"],
                    terms=tuple(term for term in terms if term in hit_terms),
                    fields=tuple(name for name, found in hits.items() if found),
                ))
        matches.sort(key=lambda match: len(match.terms), reverse=True)
        return SectionRecord(count=len(matches), matches=tuple(matches))


class CommandLine:
    """Convert command-line arguments into a CommandRecord."""

    @staticmethod
    def parse(argv: list[str]) -> CommandRecord:
        """Return the command line as typed values.

        Search terms may be separated by spaces, commas, or both.

        Args:
            argv: The arguments after the program name.

        Returns:
            The action, search terms, and document name.

        Raises:
            SystemExit: With status 2 when the arguments are invalid or hold
                no search term; argparse writes the usage to standard error.
        """
        parser = argparse.ArgumentParser(
            description="Search the CMMC Level 2 practices.",
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog=(
                "exit codes:\n"
                f"  {EXIT_OK}  ok\n"
                f"  {EXIT_USAGE}  invalid arguments, or no search term\n"
                f"  {EXIT_FAILED}  failed: unreadable document or invalid schema definition\n"
                f"  {EXIT_MISSING_DEPENDENCY}  jsonschema is not installed\n"
                f"  {EXIT_INVALID}  invalid: the practice data fails validation\n"
                "\nexamples:\n"
                '  cmmc_cli.py search "multifactor" "AC.L2-3.1.1"\n'
                "  cmmc_cli.py show practices"
            ),
        )
        actions = parser.add_subparsers(dest="action", required=True)
        search = actions.add_parser("search", help="search the practices")
        search.add_argument("terms", nargs="+", help="plain-text terms; any term may match")
        show = actions.add_parser("show", help="print the practice data as JSON")
        show.add_argument("document", choices=("practices",))
        arguments = parser.parse_args(argv)
        terms = tuple(dict.fromkeys(
            part.strip()
            for term in getattr(arguments, "terms", [])
            for part in term.split(",")
            if part.strip()
        ))
        if arguments.action == "search" and not terms:
            parser.error("search needs at least one term")
        return CommandRecord(
            action=arguments.action,
            terms=terms,
            document=getattr(arguments, "document", ""),
        )


def main() -> int:
    """Run the command, print its result, and return the exit status.

    Every run validates the practice data against its schema first. search
    prints one JSON report; show prints the document. A failure prints a JSON
    report and also writes its reason to standard error.

    Args:
        None.

    Returns:
        0 on success, 5 for unreadable files or an invalid schema, 6 when the
        validator is unavailable, and 7 when practice validation fails.

    Raises:
        SystemExit: With status 2 when the arguments are invalid.
    """
    command = CommandLine.parse(sys.argv[1:])
    report: dict = {"status": "ok", "command": command.action}
    exit_status = EXIT_OK
    try:
        practices = PracticeData.read_json(PRACTICES_FILE)
        schema = PracticeData.read_json(SCHEMA_FILE)
        SchemaValidator.validate(practices.data, schema.data)
        if command.action == "show":
            # Preserve the original encoding and line endings on every platform.
            sys.stdout.buffer.write(practices.raw)
            return EXIT_OK
        report.update(info=asdict(PracticeData.info(practices.data)))
        report.update(terms=list(command.terms))
        report.update(practices=asdict(PracticeSearch.search(practices.data, command.terms)))
    except ImportError as error:
        report.update(
            status="failed",
            error=f"Cannot load jsonschema ({error}). Follow SKILL.md section 1.5.",
        )
        exit_status = EXIT_MISSING_DEPENDENCY
    except SchemaError as error:
        report.update(status="invalid", error=str(error))
        exit_status = EXIT_INVALID
    except (DataError, OSError) as error:
        report.update(status="failed", error=str(error))
        exit_status = EXIT_FAILED
    if exit_status != EXIT_OK:
        print(report["error"], file=sys.stderr)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return exit_status


if __name__ == "__main__":
    sys.exit(main())
