import os
import subprocess
import sys
from pathlib import Path
from textwrap import dedent

import pytest
from coverage import CoverageData


@pytest.fixture
def coverage_project(tmp_path):
    (tmp_path / "conftest.py").write_text(
        Path(__file__).with_name("conftest.py").read_text()
    )
    (tmp_path / ".coveragerc").write_text("[run]\nparallel = True\nsource = .\n")
    (tmp_path / "child.py").write_text('print("Child executed")\n')
    (tmp_path / "test_subprocess.py").write_text(
        dedent(
            """\
            import os
            from pathlib import Path
            import subprocess
            import sys

            def test_child():
                Path("coverage-location.txt").write_text(
                    os.environ.get("COVERAGE_FILE", "")
                )
                result = subprocess.run(
                    [sys.executable, "-m", "coverage", "run", "child.py"],
                    capture_output=True, text=True, check=True,
                )
                assert result.stdout == "Child executed\\n"
                assert "TYPER_COVERAGE_TEST_FAIL" not in os.environ
            """
        )
    )
    return tmp_path


def run_pytest(project, *args, coverage_file=None, fail=False):
    environment = os.environ.copy()
    environment.pop("COVERAGE_FILE", None)
    environment.pop("PYTEST_ADDOPTS", None)
    environment["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
    if coverage_file is not None:
        environment["COVERAGE_FILE"] = str(coverage_file)
    if fail:
        environment["TYPER_COVERAGE_TEST_FAIL"] = "1"
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "-p",
            "pytest_cov.plugin",
            "-p",
            "xdist.plugin",
            "-q",
            *args,
        ],
        cwd=project,
        env=environment,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        timeout=60,
    )


@pytest.mark.parametrize("fail", [False, True])
def test_plain_pytest_removes_only_its_temporary_coverage(coverage_project, fail):
    previous_data = coverage_project / ".coverage.previous"
    previous_data.write_bytes(b"Existing coverage data")

    result = run_pytest(coverage_project, fail=fail)
    assert result.returncode == int(fail), result.stdout
    location = Path((coverage_project / "coverage-location.txt").read_text())
    assert not location.parent.exists()
    assert previous_data.read_bytes() == b"Existing coverage data"
    assert list(coverage_project.glob(".coverage.*")) == [previous_data]


def test_explicit_coverage_file_is_preserved(coverage_project):
    saved = coverage_project / "saved"
    saved.mkdir()
    coverage_file = saved / ".coverage"

    result = run_pytest(coverage_project, coverage_file=coverage_file)
    assert result.returncode == 0, result.stdout
    assert (coverage_project / "coverage-location.txt").read_text() == str(
        coverage_file
    )
    assert list(saved.glob(".coverage.*"))
    assert not list(coverage_project.glob(".coverage.*"))


def test_parallel_coverage_includes_subprocess_data(coverage_project):
    result = run_pytest(coverage_project, "--cov", "--cov-report=term", "-n", "2")
    assert result.returncode == 0, result.stdout
    assert (coverage_project / "coverage-location.txt").read_text() == ""
    data = CoverageData(basename=str(coverage_project / ".coverage"))
    data.read()
    assert data.lines(str(coverage_project / "child.py")) == [1]
    assert not list(coverage_project.glob(".coverage.*"))
