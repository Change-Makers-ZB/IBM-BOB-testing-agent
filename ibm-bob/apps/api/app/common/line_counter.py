"""
Line counting utilities.

Fast line counting using buffered binary reads.
Avoids decoding the entire file to handle large files efficiently.
"""

from __future__ import annotations

from pathlib import Path


def count_lines(path: Path, chunk_size: int = 65536) -> int:
    """Count the number of lines in a file.

    A line is defined as a sequence of bytes terminated by \\n.
    The last line is counted even if it has no trailing newline.

    Examples:
        ""            → 0 lines
        "hello"       → 1 line
        "hello\\n"     → 1 line
        "a\\nb"        → 2 lines
        "a\\nb\\n"      → 2 lines

    Uses buffered binary reads for speed — does not parse encoding.
    Returns 0 for empty files or files that cannot be read.

    Args:
        path: Path to the file.
        chunk_size: Read buffer size in bytes.

    Returns:
        Number of text lines in the file.
    """
    try:
        size = path.stat().st_size
        if size == 0:
            return 0

        newline_count = 0
        last_byte = b""

        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(chunk_size), b""):
                newline_count += chunk.count(b"\n")
                last_byte = chunk[-1:]

        # If last byte is NOT a newline, the final line has no terminator
        # so we add 1 to count it
        if last_byte and last_byte != b"\n":
            return newline_count + 1

        return newline_count if newline_count > 0 else 0

    except OSError:
        return 0



def is_binary_file(path: Path, sample_size: int = 8192) -> bool:
    """Heuristically determine whether a file is binary.

    Reads the first `sample_size` bytes and checks for null bytes,
    which strongly indicate binary content.

    Args:
        path: Path to the file.
        sample_size: Number of bytes to sample.

    Returns:
        True if the file appears to be binary.
    """
    try:
        with open(path, "rb") as f:
            sample = f.read(sample_size)
        if b"\x00" in sample:
            return True
        # Check for high proportion of non-text bytes
        text_chars = (
            set(range(32, 127))
            | {ord(c) for c in "\t\n\r\x0b\x0c"}
        )
        non_text = sum(1 for byte in sample if byte not in text_chars)
        return non_text / max(len(sample), 1) > 0.30
    except OSError:
        return False
