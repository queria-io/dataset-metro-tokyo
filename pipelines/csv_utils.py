"""配布 CSV の読み取り。"""

import csv
import io
from collections.abc import Iterator


def csv_rows(text: str) -> Iterator[list[str]]:
    """引用符内の改行を変換せず、行の区切りは CSV パーサーに判定させる。"""
    return csv.reader(io.StringIO(text, newline=""))
