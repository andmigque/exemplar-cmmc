"""Regression tests for the import check in SPEC 5.6 and 5.9."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

if __package__:
    from . import test_scripts
else:
    import test_scripts


class DependencyChecksTest(unittest.TestCase):
    """Run the actual check on isolated example skills."""

    def check_skill(self, source: str, documentation: str) -> unittest.TestResult:
        """Run the import check against an isolated example skill.

        Args:
            source: Python source for the example script.
            documentation: Contents of the temporary SKILL.md.

        Returns:
            The test result, including any import violations.

        Raises:
            OSError: If the example files cannot be created.
            test_scripts.ScriptReadError: If a script cannot be read or parsed.
        """
        with TemporaryDirectory() as directory:
            root = Path(directory)
            scripts = root / "scripts"
            scripts.mkdir()
            (scripts / "helper.py").touch()
            (scripts / "example.py").write_text(source, encoding="utf-8")
            (root / "SKILL.md").write_text(documentation, encoding="utf-8")
            with patch.object(test_scripts, "SKILL_ROOT", root):
                case = test_scripts.ScriptRulesTest("test_imports_standard_library")
                case.scripts = test_scripts.ScriptReader(root).read_all()
                return case.run()

    def test_standard_and_local_imports(self) -> None:
        """Allow standard modules and a helper beside the script.

        Args:
            None.

        Returns:
            Nothing.

        Raises:
            AssertionError: If the checker flags a standard or local import.
        """
        result = self.check_skill("import json, helper; from pathlib import Path", "")
        self.assertTrue(result.wasSuccessful(), result.errors + result.failures)

    def test_documented_external_import(self) -> None:
        """Recognize an external package imported through a submodule.

        Args:
            None.

        Returns:
            Nothing.

        Raises:
            AssertionError: If the documented package triggers a failure.
        """
        result = self.check_skill(
            "from jsonschema.validators import Draft202012Validator as Validator",
            "Use `jsonschema` to validate rules against their schema. Exit 6 if missing.",
        )
        self.assertTrue(result.wasSuccessful(), result.errors + result.failures)

    def test_undeclared_import_in_mixed_list(self) -> None:
        """Check every name in a mixed import against whole package names.

        Args:
            None.

        Returns:
            Nothing.

        Raises:
            AssertionError: If the checker misses or misidentifies the package.
        """
        result = self.check_skill("import os, example_pkg as pkg", "example_pkg_extra")
        self.assertFalse(result.errors)
        self.assertEqual(len(result.failures), 1)
        self.assertIn("SPEC 5.9: document example_pkg", result.failures[0][1])
