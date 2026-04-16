import re


def split_chinese_sentences(text: str) -> list[str]:
    normalized = re.sub(r"\s+", "", text)
    parts = re.split(r"(?<=[。！？])", normalized)
    return [p for p in parts if p]


def to_chunks(sentences: list[str], chunk_size: int = 2) -> list[list[str]]:
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than 0")
    return [sentences[i : i + chunk_size] for i in range(0, len(sentences), chunk_size)]
