"""保健所台帳の CSV の読み取りを確認する。"""

import pytest

from pipelines.hokenjo import _FOOD_COLUMNS, _parse


@pytest.mark.parametrize("separator", ["\n", "\r\n", "\u2028", "\x1c", "\x85"])
def test_quoted_line_breaks(separator):
    operator = f"法人名{separator}代表者名"
    text = f'屋号,営業者氏名,営業所所在地\r\n食堂,"\t{operator}\r\n　",○○市\r\n'

    assert _parse(text, _FOOD_COLUMNS, {}) == [
        {"name": "食堂", "operator_name": operator, "address": "○○市"}
    ]


def test_blank_operator_is_empty():
    text = '屋号,営業者氏名,営業所所在地\r\n食堂,"\t \r\n　",○○市\r\n'
    assert _parse(text, _FOOD_COLUMNS, {})[0]["operator_name"] == ""
