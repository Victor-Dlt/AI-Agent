import pytest

from code_agent import tools
from code_agent.tools import files


@pytest.fixture(autouse=True)
def workspace(tmp_path, monkeypatch):
    """Run every test inside an isolated temporary workspace."""
    monkeypatch.setattr(files, "WORKSPACE", tmp_path)
    return tmp_path


def test_reads_existing_file(workspace):
    (workspace / "hello.txt").write_text("hello world")

    result = tools.execute("read_file", {"path": "hello.txt"})

    assert not result.is_error
    assert result.content == "hello world"


def test_reads_file_in_subdirectory(workspace):
    (workspace / "src").mkdir()
    (workspace / "src" / "main.py").write_text("print('hi')")

    result = tools.execute("read_file", {"path": "src/main.py"})

    assert not result.is_error
    assert result.content == "print('hi')"


def test_missing_file_returns_error():
    result = tools.execute("read_file", {"path": "missing.txt"})

    assert result.is_error
    assert "not found" in result.content


def test_directory_returns_error(workspace):
    (workspace / "folder").mkdir()

    result = tools.execute("read_file", {"path": "folder"})

    assert result.is_error
    assert "not a file" in result.content


@pytest.mark.parametrize("path", ["../secret.txt", "../../etc/passwd", "/etc/passwd"])
def test_path_outside_workspace_is_denied(path):
    result = tools.execute("read_file", {"path": path})

    assert result.is_error
    assert "Access denied" in result.content


def test_binary_file_returns_error(workspace):
    (workspace / "image.bin").write_bytes(b"\xff\xfe\x00\x81")

    result = tools.execute("read_file", {"path": "image.bin"})

    assert result.is_error
    assert "text file" in result.content


def test_large_file_is_truncated(workspace, monkeypatch):
    monkeypatch.setattr(files, "MAX_CHARS", 10)
    (workspace / "big.txt").write_text("x" * 100)

    result = tools.execute("read_file", {"path": "big.txt"})

    assert not result.is_error
    assert result.content.startswith("x" * 10)
    assert "100 characters in total" in result.content


def test_invalid_arguments_return_error():
    result = tools.execute("read_file", {"wrong_key": "hello.txt"})

    assert result.is_error
    assert "path" in result.content


def test_schema_matches_anthropic_format():
    schema = files.ReadFile().schema()

    assert schema["name"] == "read_file"
    assert schema["description"]
    assert schema["input_schema"]["required"] == ["path"]
