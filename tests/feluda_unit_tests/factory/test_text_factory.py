import io
from pathlib import Path
from typing import Any

import pytest
from werkzeug.datastructures import FileStorage

from feluda.factory.text_factory import TextFactory


class _SingleReadOnlyStream:
    """File-like stream that tracks read() calls and cannot be read twice without seek."""

    def __init__(self, data: bytes) -> None:
        self._data = data
        self.read_calls = 0

    def read(self) -> bytes:
        self.read_calls += 1
        if self.read_calls > 1:
            return b""
        return self._data


def test_make_from_file_in_memory_filestorage_text_and_bytes() -> None:
    payload = "Hello Feluda — नमस्ते"
    raw_bytes = payload.encode("utf-8")
    file_storage = FileStorage(stream=io.BytesIO(raw_bytes), filename="sample.txt")

    result = TextFactory.make_from_file_in_memory(file_storage)

    assert result["text"] == payload
    assert result["text_bytes"] == raw_bytes


def test_make_from_file_in_memory_bytes_and_string_streams() -> None:
    text_payload = "In-memory text stream"
    str_result = TextFactory.make_from_file_in_memory(io.StringIO(text_payload))
    assert str_result["text"] == text_payload
    assert str_result["text_bytes"] == text_payload.encode("utf-8")

    byte_payload = b"In-memory byte stream"
    bytes_result = TextFactory.make_from_file_in_memory(io.BytesIO(byte_payload))
    assert bytes_result["text"] == "In-memory byte stream"
    assert bytes_result["text_bytes"] == byte_payload


def test_make_from_file_in_memory_reads_stream_only_once() -> None:
    raw_bytes = b"single read content"
    stream = _SingleReadOnlyStream(raw_bytes)

    result = TextFactory.make_from_file_in_memory(stream)

    assert stream.read_calls == 1
    assert result["text"] == "single read content"
    assert result["text_bytes"] == raw_bytes


def test_make_from_file_in_memory_repeated_reads_on_filestorage() -> None:
    raw_bytes = b"repeatable uploaded content"
    file_storage = FileStorage(stream=io.BytesIO(raw_bytes), filename="repeat.txt")

    first = TextFactory.make_from_file_in_memory(file_storage)
    second = TextFactory.make_from_file_in_memory(file_storage)

    assert first == {"text": "repeatable uploaded content", "text_bytes": raw_bytes}
    assert second == first


def test_make_from_file_in_memory_filesystem_path(tmp_path: Path) -> None:
    file_path = tmp_path / "sample.txt"
    payload = "File on disk — पाठ"
    file_path.write_text(payload, encoding="utf-8")

    result_str = TextFactory.make_from_file_in_memory(str(file_path))
    result_path = TextFactory.make_from_file_in_memory(file_path)
    repeated_path = TextFactory.make_from_file_in_memory(file_path)

    expected = {"text": payload, "text_bytes": payload.encode("utf-8")}
    assert result_str == expected
    assert result_path == expected
    assert repeated_path == expected


def test_make_from_file_in_memory_invalid_input_raises_type_error() -> None:
    invalid_input: Any = 12345
    with pytest.raises(TypeError):
        TextFactory.make_from_file_in_memory(invalid_input)
