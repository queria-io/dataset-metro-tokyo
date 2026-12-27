"""原典の住所を残し、住所検索と結合に同じキーを使う。"""

from pathlib import Path

import duckdb
import jinja2
import pytest

from pipelines.geocode import address_of

MACROS = (Path(__file__).parents[2] / "macros/ods_geo.sql").read_text(encoding="utf-8")


@pytest.mark.parametrize("separator", ["\n", "\r\n", "\u2028", "\x1c", "\x85"])
def test_multiline_address_key(separator):
    address = f"\t○○市{separator}本町{separator}\t"
    key = address_of({"address": address}, "preschool")
    assert key == "○○市本町"

    sql = jinja2.Template(
        MACROS + "select address, {{ ods_address_key() }} from (select ? as address) source"
    ).render()
    assert duckdb.execute(sql, [address]).fetchone() == (address, key)


@pytest.mark.parametrize(
    "street_number, expected",
    [("\t三\r\n丁目　", "○○市本町三丁目"), ("\t\n ", "○○市本町"), (None, "○○市本町")],
)
def test_split_address_key(street_number, expected):
    row = {"city": "\t○○\n市\t", "town": "　本\u2028町\t", "street_number": street_number}
    key = address_of(row, "educational_institution")
    assert key == expected

    sql = jinja2.Template(
        MACROS + """
        select {{ ods_address_key(parts=["city", "town", "street_number"]) }}
        from (select ? as city, ? as town, ? as street_number) source
        """
    ).render()
    assert duckdb.execute(sql, list(row.values())).fetchone() == (key,)
