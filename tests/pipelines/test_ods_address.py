"""原典の住所を残し、住所検索と結合に同じキーを使う。"""

from pathlib import Path

import duckdb
import jinja2
import pytest

from pipelines.geocode import address_of


@pytest.mark.parametrize("separator", ["\n", "\r\n", "\u2028", "\x1c", "\x85"])
def test_multiline_address_key(separator):
    address = f"○○市{separator}本町{separator}"
    key = address_of({"address": address}, "preschool")
    assert key == "○○市本町"

    source = (Path(__file__).parents[2] / "macros/ods_geo.sql").read_text(encoding="utf-8")
    sql = jinja2.Template(
        source + "select address, {{ ods_address_key() }} from (select ? as address) source"
    ).render()
    assert duckdb.execute(sql, [address]).fetchone() == (address, key)
