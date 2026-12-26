from datetime import date
from pathlib import Path

import pytest

from scripts.prepare_release import (
    app,
    bump_version,
    get_release_notes_body,
    prepare,
    update_release_notes,
)
from typer_cloup.testing import CliRunner


@pytest.mark.parametrize(
    ("bump", "expected"),
    [("major", "2.0.0"), ("minor", "1.3.0"), ("patch", "1.2.4")],
)
def test_bump_version(bump, expected):
    assert bump_version("1.2.3", bump) == expected


def test_release_notes_preserve_format_and_messages():
    body = "### Fixes\n\n* 🐛 Preserve `value` ([abc123](https://example.com/abc123))."
    content = (
        f"# Release Notes\n\n## Latest Changes\n\n{body}\n\n## 1.2.3\n\nOld notes.\n"
    )
    path = Path("release-notes.md")
    updated = update_release_notes(content, "1.2.4", date(2026, 12, 26), path)
    assert updated == content.replace(
        "## Latest Changes\n", "## Latest Changes\n\n## 1.2.4 (2026-12-26)\n", 1
    )
    assert get_release_notes_body(updated, "1.2.4", path) == body + "\n"


def test_invalid_release_notes_do_not_change_version(tmp_path):
    version_file = tmp_path / "__init__.py"
    version_content = '__version__ = "1.2.3"\n'
    version_file.write_text(version_content)
    notes_file = tmp_path / "release-notes.md"
    notes_file.write_text("Invalid notes\n")
    with pytest.raises(RuntimeError, match="must start with"):
        prepare("patch", version_file, notes_file, "2026-12-26")
    assert version_file.read_text() == version_content
    assert notes_file.read_text() == "Invalid notes\n"


def test_release_commands_with_workflow_environment(tmp_path):
    version_file = tmp_path / "__init__.py"
    version_file.write_text('__version__ = "1.2.3"\n')
    notes_file = tmp_path / "release-notes.md"
    notes_file.write_text(
        "# Release Notes\n\n## Latest Changes\n\n### Fixes\n\n* Fix `value`.\n"
    )
    env = {
        "PREPARE_RELEASE_BUMP": "patch",
        "PREPARE_RELEASE_VERSION_FILE": str(version_file),
        "PREPARE_RELEASE_RELEASE_NOTES_FILE": str(notes_file),
    }
    runner = CliRunner()
    result = runner.invoke(app, ["prepare"], env=env)
    assert result.exit_code == 0, result.output
    result = runner.invoke(app, ["current-version"], env=env)
    assert result.exit_code == 0, result.output
    assert result.output == "1.2.4\n"
    result = runner.invoke(app, ["release-notes"], env=env)
    assert result.exit_code == 0, result.output
    assert result.output == "### Fixes\n\n* Fix `value`.\n"
