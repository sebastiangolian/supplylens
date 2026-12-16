"""Package and command-line smoke tests."""

from __future__ import annotations

import sys

import pytest

from supplylens import __version__
from supplylens.cli import build_parser, main


def test_package_exposes_version() -> None:
    assert __version__ == "0.1.0"


def test_cli_parser_has_stable_program_name() -> None:
    assert build_parser().prog == "supplylens"


def test_info_command_prints_product_summary(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(sys, "argv", ["supplylens", "info"])

    assert main() == 0
    assert (
        capsys.readouterr().out
        == "SupplyLens — local-first software supply-chain evidence analyzer\n"
    )


def test_version_option_exits_with_version(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(sys, "argv", ["supplylens", "--version"])

    with pytest.raises(SystemExit) as exc_info:
        main()

    assert exc_info.value.code == 0
    assert capsys.readouterr().out == "supplylens 0.1.0\n"
