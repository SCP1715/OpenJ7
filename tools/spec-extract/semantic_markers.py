"""Общие строгие операции чтения размеченных semantic-блоков SPEC."""

from __future__ import annotations


def extract_semantic_block(
    body: str, field: str, *, required: bool = False
) -> tuple[str, str | None]:
    """Возвращает текст блока и ошибку структуры, не выбирая первый дубль."""
    begin = f"<!-- SEMANTIC:{field}:BEGIN -->"
    end = f"<!-- SEMANTIC:{field}:END -->"
    begin_count = body.count(begin)
    end_count = body.count(end)

    if begin_count == 0 and end_count == 0:
        if required:
            return "", f"missing SEMANTIC:{field} block"
        return "", None

    if begin_count != 1 or end_count != 1:
        return "", (
            f"SEMANTIC:{field} requires one balanced marker pair "
            f"(found begin={begin_count}, end={end_count})"
        )

    start = body.find(begin) + len(begin)
    finish = body.find(end, start)
    if finish < 0:
        return "", f"SEMANTIC:{field} end marker precedes begin marker"

    return body[start:finish].strip(), None
