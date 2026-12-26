import os
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest
from coverage import Coverage


@pytest.fixture(scope="session", autouse=True)
def isolate_subprocess_coverage():
    # Keep data requested by coverage runs and explicit output paths.
    if "COVERAGE_FILE" in os.environ or Coverage.current() is not None:
        yield
        return

    # Plain pytest still runs tutorial scripts through coverage.
    with TemporaryDirectory(prefix="typer-coverage-") as directory:
        with pytest.MonkeyPatch.context() as environment:
            environment.setenv("COVERAGE_FILE", str(Path(directory) / ".coverage"))
            yield
