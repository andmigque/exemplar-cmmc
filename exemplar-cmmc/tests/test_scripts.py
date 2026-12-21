"""Check scripts and generated code against the rules, including docstrings in tests.

Run from the skill folder with: .venv/bin/python -m unittest
"""

import ast
import re
import sys
import unittest
from dataclasses import dataclass
from itertools import groupby
from pathlib import Path

# The skill folder is the parent of this tests/ folder.
SKILL_ROOT = Path(__file__).resolve().parent.parent

# scripts/ holds the reference scripts; generated/ holds the scripts an eval produces.
SCRIPT_FOLDERS = ("scripts", "generated")

# rules.md 1.6.1 sets the line limit.
LINE_LIMIT = 1000


@dataclass(frozen=True)
class ScriptRecord:
    """One script, as the tests read it.

    >>> ScriptRecord(name="demo.py", lines=("x = 1",), tree=ast.parse("x = 1")).name
    'demo.py'
    """

    name: str
    lines: tuple[str, ...]
    tree: ast.Module


class ScriptReadError(Exception):
    """Raised when a script cannot be read or parsed."""


class ScriptReader:
    """Read the scripts in the skill folder into ScriptRecords."""

    def __init__(self, root: Path) -> None:
        """Store the skill folder to read.

        Args:
            root: The skill folder, which holds scripts/ and generated/.

        Returns:
            Nothing.

        Raises:
            Nothing.
        """
        self._root = root

    def read_all(self, folders: tuple[str, ...] = SCRIPT_FOLDERS) -> tuple[ScriptRecord, ...]:
        """Return a record for every Python file under the selected folders.

        Args:
            folders: Skill subdirectories to inspect, normally scripts/ and generated/.

        Returns:
            One ScriptRecord per script, sorted by path.

        Raises:
            ScriptReadError: If a script cannot be read or parsed. The
                original error is chained as the cause.
        """
        paths = sorted(
            path
            for folder in folders
            for path in (self._root / folder).rglob("*.py")
        )
        return tuple(self._read(path) for path in paths)

    # Private: it serves read_all() alone, one path at a time.
    def _read(self, path: Path) -> ScriptRecord:
        """Read and parse one script.

        Args:
            path: The script to read.

        Returns:
            A ScriptRecord for the script.

        Raises:
            ScriptReadError: If the script cannot be read or parsed.
        """
        try:
            text = path.read_text(encoding="utf-8")
            tree = ast.parse(text)
        except (OSError, SyntaxError) as error:
            raise ScriptReadError(f"Cannot read {path}: {error}") from error
        name = str(path.relative_to(self._root))
        return ScriptRecord(name=name, lines=tuple(text.splitlines()), tree=tree)


def external_imports(tree: ast.Module, folder: Path) -> list[str]:
    """Find external import roots without loading the script.

    Args:
        tree: The parsed Python module.
        folder: The script directory to check for local modules.

    Returns:
        Sorted, distinct package names that need documentation.

    Raises:
        OSError: If a local module path cannot be inspected.
    """
    roots = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            roots.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and not node.level and node.module:
            roots.add(node.module.split(".")[0])
    return sorted(
        name for name in roots - sys.stdlib_module_names
        if not (folder / f"{name}.py").is_file()
        and not (folder / name / "__init__.py").is_file()
    )


class ScriptRulesTest(unittest.TestCase):
    """Each test checks one rule against every script."""

    @classmethod
    def setUpClass(cls) -> None:
        """Read every script once for all the tests.

        Args:
            None.

        Returns:
            Nothing.

        Raises:
            ScriptReadError: If a script cannot be read or parsed.
        """
        cls.scripts = ScriptReader(SKILL_ROOT).read_all()

    def test_imports_standard_library(self) -> None:
        """SPEC 5.6 prefers stdlib. Check the package-name part of 5.9.

        Review the reason for reuse and missing-package exit status in SKILL.md
        manually. The specification does not prescribe a disclosure format.

        Args:
            None.

        Returns:
            Nothing.

        Raises:
            AssertionError: If SKILL.md omits an external package.
            OSError: If SKILL.md cannot be read.
        """
        skill = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        for script in self.scripts:
            folder = (SKILL_ROOT / script.name).parent
            for module in external_imports(script.tree, folder):
                with self.subTest(script=script.name, module=module):
                    self.assertRegex(
                        skill,
                        rf"(?i)(?<![\w-]){re.escape(module)}(?![\w-])",
                        f"SPEC 5.9: document {module}, why it is needed, and "
                        "the exit status when missing in SKILL.md.",
                    )

    def test_never_assigns_none(self) -> None:
        """rules.md 1.7.1: Never assign `None`. Default arguments count as assignments.

        Args:
            None.

        Returns:
            Nothing.

        Raises:
            AssertionError: If a variable or parameter defaults to None.
        """
        for script in self.scripts:
            for node in ast.walk(script.tree):
                if isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign, ast.NamedExpr)):
                    values = [node.value]
                elif isinstance(node, ast.arguments):
                    values = node.defaults + node.kw_defaults
                else:
                    continue
                for value in values:
                    with self.subTest(script=script.name, line=getattr(value, "lineno", 0)):
                        self.assertFalse(
                            isinstance(value, ast.Constant) and value.value is None
                        )

    def test_role_cohesion(self) -> None:
        """rules.md 1.6.2: each role forms one group, in any order.

        Args:
            None.

        Returns:
            Nothing.

        Raises:
            AssertionError: If a role appears in separate groups.
        """
        for script in self.scripts:
            roles = (self._role(node) for node in script.tree.body)
            groups = [role for role, _ in groupby(r for r in roles if r != "other")]
            with self.subTest(script=script.name):
                self.assertEqual(len(groups), len(set(groups)), f"Split role groups: {groups}")

    def test_cli_entry_point(self) -> None:
        """rules.md 1.4.2: each CLI defines exactly one top-level main.

        Args:
            None.

        Returns:
            Nothing.

        Raises:
            AssertionError: If a CLI has zero or multiple entry points.
        """
        for script in self.scripts:
            if script.name.endswith("_cli.py"):
                with self.subTest(script=script.name):
                    mains = sum(self._role(node) == "main" for node in script.tree.body)
                    self.assertEqual(mains, 1, "Expected exactly one top-level main()")

    def test_records_are_frozen(self) -> None:
        """SKILL.md 3.1: a record is an immutable dataclass.

        Args:
            None.

        Returns:
            Nothing.

        Raises:
            AssertionError: If a record can be mutated.
        """
        for script in self.scripts:
            for node in script.tree.body:
                if not isinstance(node, ast.ClassDef):
                    continue
                for decorator in node.decorator_list:
                    if self._decorator_name(decorator) == "dataclass":
                        with self.subTest(script=script.name, record=node.name):
                            self.assertTrue(self._is_frozen(decorator))

    def test_print_only_in_main(self) -> None:
        """rules.md 1.1.1: Do not use print statements outside the main method.

        Args:
            None.

        Returns:
            Nothing.

        Raises:
            AssertionError: If a script calls print outside main.
        """
        for script in self.scripts:
            for node in script.tree.body:
                if isinstance(node, ast.FunctionDef) and node.name == "main":
                    continue
                for call in ast.walk(node):
                    if (
                        isinstance(call, ast.Call)
                        and isinstance(call.func, ast.Name)
                        and call.func.id == "print"
                    ):
                        with self.subTest(script=script.name, line=call.lineno):
                            self.fail("print is called outside main")

    def test_docstring_sections(self) -> None:
        """Check rules 2.1.1 and 2.1.2 on scripts, tests and their helpers.

        Args:
            None.

        Returns:
            Nothing.

        Raises:
            AssertionError: If a summary or section is missing, empty or misplaced.
            ScriptReadError: If a test file cannot be read or parsed.
        """
        tests = ScriptReader(SKILL_ROOT).read_all(("tests",))
        sections = ["Args:", "Returns:", "Raises:"]
        for script in (*self.scripts, *tests):
            for node in ast.walk(script.tree):
                if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                docstring = ast.get_docstring(node) or ""
                lines = [line.rstrip() for line in docstring.splitlines() if line.strip()]
                with self.subTest(script=script.name, function=node.name, line=node.lineno):
                    self.assertTrue(lines, "Missing docstring")
                    self.assertNotIn(lines[0], sections, "Missing summary")
                    self.assertEqual([line for line in lines if line in sections], sections)
                    for section in sections:
                        start = lines.index(section) + 1
                        self.assertLess(start, len(lines), f"Empty {section}")
                        self.assertNotIn(lines[start], sections, f"Empty {section}")

    def test_private_methods_commented(self) -> None:
        """rules.md 1.3.1: Add a comment above each private method stating why it is private.

        Args:
            None.

        Returns:
            Nothing.

        Raises:
            AssertionError: If a private method lacks a preceding comment.
        """
        for script in self.scripts:
            for node in ast.walk(script.tree):
                if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                if not node.name.startswith("_") or node.name.startswith("__"):
                    continue
                first_line = min(
                    [node.lineno] + [decorator.lineno for decorator in node.decorator_list]
                )
                above = script.lines[first_line - 2].strip()
                with self.subTest(script=script.name, method=node.name):
                    self.assertTrue(above.startswith("#"))

    def test_line_limit(self) -> None:
        """rules.md 1.6.1: Keep every file at 1,000 lines or fewer.

        Args:
            None.

        Returns:
            Nothing.

        Raises:
            AssertionError: If a script exceeds the line limit.
        """
        for script in self.scripts:
            with self.subTest(script=script.name):
                self.assertLessEqual(len(script.lines), LINE_LIMIT)

    def test_no_text_pipeline(self) -> None:
        """rules.md 1.1.3: Do not build a unix text processing pipeline. No script runs subprocesses.

        Args:
            None.

        Returns:
            Nothing.

        Raises:
            AssertionError: If a script imports subprocess.
        """
        for script in self.scripts:
            for node in ast.walk(script.tree):
                if isinstance(node, ast.Import):
                    names = [alias.name for alias in node.names]
                elif isinstance(node, ast.ImportFrom):
                    names = [node.module or ""]
                else:
                    continue
                with self.subTest(script=script.name, line=node.lineno):
                    self.assertNotIn("subprocess", names)

    # Private: only the cohesion and entry point checks classify declarations.
    @classmethod
    def _role(cls, node: ast.stmt) -> str:
        """Name the architecture role of a top-level statement.

        Args:
            node: A statement from the module body.

        Returns:
            "record", "exception", "class", "main", or "other".

        Raises:
            Nothing.
        """
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            return "main" if node.name == "main" else "other"
        if not isinstance(node, ast.ClassDef):
            return "other"
        if any(cls._decorator_name(item) == "dataclass" for item in node.decorator_list):
            return "record"
        bases = [ast.unparse(base) for base in node.bases]
        if any(base.endswith(("Exception", "Error")) for base in bases):
            return "exception"
        return "class"

    # Private: it serves the record and role tests alone.
    @staticmethod
    def _decorator_name(decorator: ast.expr) -> str:
        """Return the bare name of a decorator, without its call arguments.

        Args:
            decorator: A decorator expression.

        Returns:
            The name, such as "dataclass" for @dataclass(frozen=True).

        Raises:
            Nothing.
        """
        target = decorator.func if isinstance(decorator, ast.Call) else decorator
        return ast.unparse(target).split(".")[-1]

    # Private: it serves test_records_are_frozen() alone.
    @staticmethod
    def _is_frozen(decorator: ast.expr) -> bool:
        """Return whether a dataclass decorator passes frozen=True.

        Args:
            decorator: A dataclass decorator expression.

        Returns:
            True when the decorator is called with frozen=True.

        Raises:
            Nothing.
        """
        if not isinstance(decorator, ast.Call):
            return False
        return any(
            keyword.arg == "frozen"
            and isinstance(keyword.value, ast.Constant)
            and keyword.value.value is True
            for keyword in decorator.keywords
        )


if __name__ == "__main__":
    unittest.main()
