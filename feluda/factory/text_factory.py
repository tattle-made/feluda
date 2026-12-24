import os
from typing import Protocol

import requests
from requests.exceptions import ConnectTimeout
from werkzeug.datastructures import FileStorage


class _ReadableStream(Protocol):
    """Protocol for readable file-like objects."""

    def read(self) -> str | bytes: ...


class TextFactory:
    """Factory class for creating text objects from various sources."""

    @staticmethod
    def make_from_url(text_url: str) -> dict:
        """Create a text object from a URL."""
        try:
            response = requests.get(text_url, timeout=(3.05, 5))
            text = response.text
            return {"text": text}
        except ConnectTimeout:
            print("Request has timed out")
            raise Exception("Request has timed out")

    @staticmethod
    def make_from_file_on_disk(text_path: str) -> None:
        """Create a text object from a file on disk."""
        return {"path": text_path}

    @staticmethod
    def make_from_file_in_memory(
        text_data: FileStorage | _ReadableStream | str | os.PathLike[str],
    ) -> dict[str, str | bytes]:
        """Create a text object from an uploaded file in memory or a file path."""
        if isinstance(text_data, (str, os.PathLike)):
            with open(text_data, mode="rb") as file:
                text_bytes = file.read()
            text = text_bytes.decode("utf-8")
        elif callable(getattr(text_data, "read", None)):
            raw_content = text_data.read()
            if isinstance(raw_content, bytes):
                text_bytes = raw_content
                text = text_bytes.decode("utf-8")
            elif isinstance(raw_content, str):
                text = raw_content
                text_bytes = text.encode("utf-8")
            else:
                raise TypeError("Uploaded file read() must return bytes or str.")
        else:
            raise TypeError(
                "Expected a FileStorage/file-like object or a filesystem path."
            )

        return {
            "text": text,
            "text_bytes": text_bytes,
        }
