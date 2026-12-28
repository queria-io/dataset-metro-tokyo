"""地域・年齢別人口（ods.population）の見出しマッピングと桁区切り数値の正規化。"""

from pathlib import Path

from pipelines.ods import _normalize_rows, load_config

REPO_ROOT = Path(__file__).parents[2]


def _population_dataset():
    datasets = {d.id: d for d in load_config(str(REPO_ROOT / "ods_datasets.yml"))}
    return datasets["population"]


def test_kiyose_latest_headers_map_male_female_households():
    dataset = _population_dataset()
    rows = [
        [
            "市区町村コード",
            "地域コード",
            "都道府県名",
            "市区町村名",
            "調査年月日入力",
            "地域名",
            "総人口",
            "合計の男性",
            "合計の女性",
            "世帯合計",
        ],
        [
            "132217",
            "0",
            "東京都",
            "清瀬市",
            "2026-12-01",
            "上清戸１丁目",
            "1788.00",
            "870.00",
            "918.00",
            "908.00",
        ],
    ]
    records, mapped = _normalize_rows(rows, 0, dataset)
    assert len(records) == 1
    rec = records[0]
    assert rec["male"] == "870.00"
    assert rec["female"] == "918.00"
    assert rec["households"] == "908.00"
    assert "_extras" not in rec
    assert {"male", "female", "households"}.issubset(mapped)


def test_kiyose_2018_headers_map_85over():
    dataset = _population_dataset()
    rows = [
        [
            "市区町村コード",
            "調査年月日",
            "地域名",
            "総人口",
            "85歳の男性以上",
            "85歳の女性以上",
        ],
        ["132217", "2018/4/1", "上清戸１丁目", "1634", "20", "33"],
    ]
    records, _ = _normalize_rows(rows, 0, dataset)
    assert len(records) == 1
    rec = records[0]
    assert rec["age_85over_male"] == "20"
    assert rec["age_85over_female"] == "33"
    assert "_extras" not in rec


def test_toshima_tilde_age_headers_and_municipality_code():
    dataset = _population_dataset()
    rows = [
        [
            "都道府県コード又は市町村コード",
            "調査年月日",
            "地域名",
            "総人口",
            "0～4歳の男性",
            "0～4歳の女性",
            "80～84歳の男性",
            "80～84歳の女性",
        ],
        ["131164", "2022/4/1", "豊島区", "283,595", "4,653", "4,479", "3,404", "5,351"],
    ]
    records, _ = _normalize_rows(rows, 0, dataset)
    assert len(records) == 1
    rec = records[0]
    assert rec["municipality_code"] == "131164"
    assert rec["age_0_4_male"] == "4,653"
    assert rec["age_0_4_female"] == "4,479"
    assert rec["age_80_84_male"] == "3,404"
    assert rec["age_80_84_female"] == "5,351"
    assert "_extras" not in rec
