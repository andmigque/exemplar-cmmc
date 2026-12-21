"""Regression tests for role cohesion, CLI entry points and docstrings."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

if __package__:
    from . import test_scripts
else:
    import test_scripts


class RoleChecksTest(unittest.TestCase):
    """Run the script checks against isolated modules."""

    def check_module(
        self, check: str, name: str, source: str, failures: int = 0, folder: str = "scripts"
    ) -> None:
        """Verify discovery and the expected failures for a temporary module.

        Args:
            check: Name of the rule test to run.
            name: Module path relative to its folder.
            source: Python source for the temporary module.
            failures: Expected number of rule violations.
            folder: Skill subdirectory in which to create the module.

        Returns:
            Nothing.

        Raises:
            AssertionError: If discovery or the rule result differs.
            OSError: If the temporary module cannot be created.
            test_scripts.ScriptReadError: If a script cannot be read or parsed.
        """
        with TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / folder / name
            path.parent.mkdir(parents=True)
            path.write_text(source, encoding="utf-8")
            case = test_scripts.ScriptRulesTest(check)
            case.scripts = test_scripts.ScriptReader(root).read_all()
            self.assertEqual(len(case.scripts), 0 if folder == "tests" else 1)
            with patch.object(test_scripts, "SKILL_ROOT", root):
                result = case.run()
            self.assertFalse(result.errors)
            self.assertEqual(len(result.failures), failures, result.failures)

    def test_no_argument_docstrings(self) -> None:
        """Require a summary and three populated sections even for main().

        Args:
            None.

        Returns:
            Nothing.

        Raises:
            AssertionError: If a valid docstring fails or an incomplete one passes.
        """
        source = '''def main():
    """Run the command.

    Args:
        None.
    Returns:
        The exit status.
    Raises:
        Nothing.
    """
    return 0
'''
        for folder in ("scripts", "generated"):
            with self.subTest(folder=folder):
                self.check_module("test_docstring_sections", "demo_cli.py", source, folder=folder)
                for omitted in ("Run the command.", "Args:", "None.", "Returns:", "Raises:"):
                    with self.subTest(omitted=omitted):
                        self.check_module(
                            "test_docstring_sections", "demo_cli.py", source.replace(omitted, ""),
                            failures=1, folder=folder,
                        )

    def test_helper_docstrings(self) -> None:
        """Apply the docstring rule alone to a private asynchronous test helper.

        Args:
            None.

        Returns:
            Nothing.

        Raises:
            AssertionError: If test helpers escape the check or script rules apply.
        """
        template = '''import subprocess

class Example:
    # Private because only this test case uses the helper.
    async def _invoke(self, command):
        """Launch a test command.

        {arguments}
            command: Arguments for the subprocess.
        {result}
            The completed process.
        Raises:
            OSError: If the command cannot start.
        """
        return subprocess.run(command)
'''
        name = "helpers/example.py"
        source = template.format(arguments="Args:", result="Returns:")
        self.check_module("test_no_text_pipeline", name, source, folder="tests")
        self.check_module("test_docstring_sections", name, source, folder="tests")
        for invalid in (
            template.format(arguments="See Args: in the guide.", result="Returns:"),
            template.format(arguments="Returns:", result="Args:"),
        ):
            self.check_module("test_docstring_sections", name, invalid, failures=1, folder="tests")

    def test_group_order_is_free(self) -> None:
        """Allow any ordering of contiguous declaration groups.

        Args:
            None.

        Returns:
            Nothing.

        Raises:
            AssertionError: If the checker rejects a valid group order.
        """
        self.check_module(
            "test_role_cohesion",
            "demo_cli.py",
            "def main(): pass\nclass A: pass\nclass B: pass\n"
            "class Problem(Exception): pass\n@dataclass\nclass Record: pass\n",
        )

    def test_interleaved_roles_fail_in_nested_module(self) -> None:
        """Detect a split class group inside a subpackage.

        Args:
            None.

        Returns:
            Nothing.

        Raises:
            AssertionError: If discovery or the cohesion check misses the split.
        """
        self.check_module(
            "test_role_cohesion",
            "classes/demo.py",
            "class A: pass\n@dataclass\nclass Record: pass\nclass B: pass\n",
            failures=1,
        )

    def test_helpers_need_no_entry_point(self) -> None:
        """Allow a helper module without a main function.

        Args:
            None.

        Returns:
            Nothing.

        Raises:
            AssertionError: If the entry point check rejects the helper.
        """
        self.check_module("test_cli_entry_point", "records.py", "class A: pass\n")

    def test_cli_requires_one_top_level_main(self) -> None:
        """Check zero, one and two entry points alongside a method named main.

        Args:
            None.

        Returns:
            Nothing.

        Raises:
            AssertionError: If the checker counts methods or accepts the wrong total.
        """
        for count in range(3):
            with self.subTest(count=count):
                self.check_module(
                    "test_cli_entry_point",
                    "demo_cli.py",
                    "class Demo:\n    def main(self): pass\n" + "def main(): pass\n" * count,
                    failures=0 if count == 1 else 1,
                )
