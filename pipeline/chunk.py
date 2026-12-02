from collections.abc import Iterator


def chunk_text(
    text: str,
    chunk_size: int = 400,
    overlap: int = 50,
) -> Iterator[str]:
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than 0")

    if overlap < 0:
        raise ValueError("overlap cannot be negative")

    if overlap >= chunk_size:
        raise ValueError("overlap must be less than chunk_size")

    words = text.split()
    step_size = chunk_size - overlap

    for start in range(0, len(words), step_size):
        chunk_words = words[start : start + chunk_size]

        if not chunk_words:
            break

        yield " ".join(chunk_words)

        if start + chunk_size >= len(words):
            break