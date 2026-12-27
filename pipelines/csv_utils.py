"""配布 CSV の読み取り。"""

import csv
import io
import re
from collections.abc import Iterator

LINE_BREAKS = re.compile(r"[\r\n\v\f\x1c-\x1e\x85\u2028\u2029]")


def csv_rows(text: str) -> Iterator[list[str]]:
    """引用符内の改行を変換せず、行の区切りは CSV パーサーに判定させる。"""
    return csv.reader(io.StringIO(text, newline=""))


def strip_single_line(value: str) -> str:
    """単一行の前後の空白だけを取り、複数行の欄は末尾の改行まで残す。"""
    if LINE_BREAKS.search(value):
        return value
    return value.strip()
