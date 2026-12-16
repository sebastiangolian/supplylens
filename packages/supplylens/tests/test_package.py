"""Installation and entry-point smoke tests."""

from __future__ import annotations

import unittest

from supplylens import __version__
from supplylens.cli import build_parser


class PackageSmokeTests(unittest.TestCase):
    def test_package_exposes_version(self) -> None:
        self.assertEqual(__version__, "0.1.0")

    def test_cli_parser_has_stable_program_name(self) -> None:
        self.assertEqual(build_parser().prog, "supplylens")


if __name__ == "__main__":
    unittest.main()
