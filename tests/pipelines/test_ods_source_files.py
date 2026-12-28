"""台帳 (source_files.ndjson) に実際に書かれる行を確かめる。

classify() の戻り値ではなく、download_and_normalize() が書くファイルを読む。
reason の文字列形式は source_files.tabledoc.yml の列説明で利用者に約束している内容なので、
戻り値だけを見ていると形式を壊してもテストが緑のままになる。

取得はモックする。ネットワークにも DuckLake にもつながない。
"""

import json
from unittest.mock import patch

import pytest
import yaml

from pipelines import ods

ORG = {"name": "t132128", "title": "日野市"}


def write_config(tmp_path):
    """AED 1種別だけの ods_datasets.yml を書く。"""
    path = tmp_path / "ods_datasets.yml"
    path.write_text(
        yaml.safe_dump(
            {
                "datasets": [
                    {
                        "id": "aed",
                        "title": "AED設置箇所一覧",
                        "slug_patterns": ["aed"],
                        "title_patterns": ["AED設置箇所"],
                        "columns": [
                            {"key": "name", "source": ["名称"]},
                            {"key": "address", "source": ["住所"]},
                        ],
                    }
                ]
            },
            allow_unicode=True,
        ),
        encoding="utf-8",
    )
    return str(path)


def write_packages(tmp_path, packages):
    path = tmp_path / "packages.ndjson"
    path.write_text(
        "".join(json.dumps(p, ensure_ascii=False) + "\n" for p in packages),
        encoding="utf-8",
    )
    return str(path)


def run(tmp_path, packages, responses=None):
    """download_and_normalize を回し、台帳の行を返す。

    responses は URL → 応答のバイト列。載っていない URL の取得は失敗させる。
    """
    dest = tmp_path / "out"
    responses = responses or {}

    def fake_fetch(url, throttle):
        if url in responses:
            return responses[url]
        raise RuntimeError("no network in test")

    with patch.object(ods, "_fetch", side_effect=fake_fetch):
        ods.download_and_normalize(
            config_path=write_config(tmp_path),
            packages_path=write_packages(tmp_path, packages),
            dest_dir=str(dest),
        )
    lines = (dest / "source_files.ndjson").read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines]


def package(resources, package_id="pkg-1", title="AED設置箇所一覧"):
    return {
        "id": package_id,
        "title": title,
        "license_id": "CC-BY-4.0",
        "organization": dict(ORG),
        "resources": resources,
    }


def test_package_without_csv_leaves_one_row(tmp_path):
    rows = run(
        tmp_path,
        [
            package(
                [
                    {"id": "r1", "name": "AED一覧", "format": "XLSX",
                     "url": "https://example.jp/132128_aed.xlsx"},
                    {"id": "r2", "name": "AED一覧", "format": "PDF",
                     "url": "https://example.jp/132128_aed.pdf"},
                ]
            )
        ],
    )

    assert len(rows) == 1
    row = rows[0]
    assert row["dataset_id"] == "aed"
    assert row["package_id"] == "pkg-1"
    assert row["org_code"] == "t132128"
    assert row["status"] == "skipped"
    assert row["reason"] == "no_csv_resource: formats=PDF,XLSX"
    # リソースが存在しない行なので、リソース側の列は空にする
    assert row["resource_id"] is None
    assert row["resource_name"] is None
    assert row["url"] is None


def test_package_with_csv_still_goes_through_fetch(tmp_path):
    """CSV があるパッケージは従来どおり取得経路に進む（ここでは取得が失敗する）。"""
    rows = run(
        tmp_path,
        [
            package(
                [{"id": "r1", "name": "AED一覧", "format": "CSV",
                  "url": "https://example.jp/132128_aed.csv"}]
            )
        ],
    )

    assert len(rows) == 1
    assert rows[0]["status"] == "failed"
    assert rows[0]["reason"].startswith("fetch_error:")
    assert rows[0]["resource_id"] == "r1"
    assert rows[0]["url"] == "https://example.jp/132128_aed.csv"


def test_duplicate_url_leaves_a_row_for_the_dropped_resource(tmp_path):
    """同じ URL の2つ目のリソースも、落とした理由つきで台帳に残す。

    新しい月のリソースが前の月と同じファイルを指して登録されている例があり、
    その月のデータはどこにも無い。台帳に行が無いと、取り込み側が落としたのか
    原典に無いのかを後から区別できない。
    """
    url = "https://example.jp/132128_aed.csv"
    rows = run(
        tmp_path,
        [
            package(
                [
                    {"id": "r1", "name": "10月", "format": "CSV", "url": url},
                    {"id": "r2", "name": "11月", "format": "CSV", "url": url},
                ]
            )
        ],
    )

    dropped = [r for r in rows if r["reason"] and r["reason"].startswith("duplicate_url")]
    assert len(dropped) == 1
    assert dropped[0]["status"] == "skipped"
    assert dropped[0]["reason"] == "duplicate_url: kept=r1"
    # 落とした側のリソースは実在するので、リソース側の列は埋める
    assert dropped[0]["resource_id"] == "r2"
    assert dropped[0]["url"] == url


def test_unmatched_package_leaves_no_row(tmp_path):
    rows = run(
        tmp_path,
        [
            package(
                [{"id": "r1", "name": "予算", "format": "PDF",
                  "url": "https://example.jp/yosan.pdf"}],
                title="予算書",
            )
        ],
    )

    assert rows == []


PAGE = "https://www.city.example.lg.jp/opendata/1001605.html"
CSV_URL = "https://www.city.example.lg.jp/_res/001/605/132217_kiyose_aed.csv"
AED_CSV = "名称,住所\n市役所,東京都清瀬市中里五丁目842\n".encode("utf-8")


def page_package():
    return package(
        [{"id": "p1", "name": "AED設置箇所一覧", "format": "HTML", "url": PAGE,
          "last_modified": "2026-04-01T00:00:00"}]
    )


def read_records(tmp_path, dataset_id="aed"):
    path = tmp_path / "out" / f"{dataset_id}.ndjson"
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def test_csv_on_linked_page_is_ingested(tmp_path):
    """HTML だけで登録されたページに置かれた CSV を取り込み、たどったページを台帳に残す。"""
    html = f'<a href="../_res/001/605/132217_kiyose_aed.csv">AED設置箇所一覧（CSV 2KB）</a>'.encode()
    rows = run(tmp_path, [page_package()], responses={PAGE: html, CSV_URL: AED_CSV})

    assert len(rows) == 1
    row = rows[0]
    assert row["status"] == "ok"
    assert row["url"] == CSV_URL
    assert row["via_page_url"] == PAGE
    assert row["resource_id"] == "p1#132217_kiyose_aed.csv"
    assert row["row_count"] == 1

    records = read_records(tmp_path)
    assert records[0]["name"] == "市役所"
    assert records[0]["_source_url"] == CSV_URL
    assert records[0]["_resource_modified"] == "2026-04-01T00:00:00"


def test_page_without_matching_csv_leaves_one_row(tmp_path):
    html = '<a href="/files/emergency.csv">緊急情報</a>'.encode()
    rows = run(tmp_path, [page_package()], responses={PAGE: html})

    assert len(rows) == 1
    assert rows[0]["status"] == "skipped"
    assert rows[0]["reason"] == "no_csv_on_page"
    assert rows[0]["url"] == PAGE


def test_page_fetch_failure_is_recorded(tmp_path):
    rows = run(tmp_path, [page_package()])

    assert len(rows) == 1
    assert rows[0]["status"] == "failed"
    assert rows[0]["reason"].startswith("page_fetch_error:")


def test_csv_on_page_goes_through_header_check(tmp_path):
    """ページから拾った CSV も、列名の検査で種別違いを弾く。"""
    html = f'<a href="{CSV_URL}">AED設置箇所一覧</a>'.encode()
    rows = run(
        tmp_path, [page_package()],
        responses={PAGE: html, CSV_URL: "番号,品目\n1,缶\n".encode()},
    )

    assert rows[0]["status"] == "skipped"
    assert rows[0]["reason"] == "header_mismatch"
    assert rows[0]["via_page_url"] == PAGE


def test_page_whose_csv_is_already_registered_is_recorded_as_duplicate(tmp_path):
    """ページの CSV がカタログにも CSV として登録済みなら、ページ側は重複として残す。"""
    html = f'<a href="{CSV_URL}">AED設置箇所一覧</a>'.encode()
    registered = package(
        [{"id": "c1", "name": "AED", "format": "CSV", "url": CSV_URL}], package_id="pkg-csv"
    )
    rows = run(tmp_path, [registered, page_package()], responses={PAGE: html, CSV_URL: AED_CSV})

    page_rows = [r for r in rows if r["url"] == PAGE]
    assert len(page_rows) == 1
    assert page_rows[0]["status"] == "skipped"
    assert page_rows[0]["reason"] == "duplicate_url: kept=c1"
    # CSV はカタログ側の1回だけ取り込む
    assert [r["resource_id"] for r in rows if r["status"] == "ok"] == ["c1"]


@pytest.mark.parametrize(
    "field, expected",
    [
        ('"\n市役所\n本館\r\n受付\u2028付近\t"', "市役所\n本館\r\n受付\u2028付近"),
        ("市役所\v本館\v受付", "市役所\v本館\v受付"),
    ],
)
def test_csv_line_breaks_are_preserved(tmp_path, field, expected):
    data = f'名称,住所,備考\r\n{field},○○市,"\t \r\n　"\r\n'.encode()
    resource = {"id": "r1", "name": "AED一覧", "format": "CSV", "url": CSV_URL}
    rows = run(tmp_path, [package([resource])], responses={CSV_URL: data})

    assert rows[0]["row_count"] == 1
    record = json.loads((tmp_path / "out" / "aed.ndjson").read_text(encoding="utf-8"))
    assert record["name"] == expected
    assert record["address"] == "○○市"
    assert "_extras" not in record


def test_public_facility_address_alias_is_loaded(tmp_path):
    """「所在地_連結表示」を使う公共施設一覧 CSV でも address が欠落しないこと。"""
    config_path = str(ods.Path(__file__).resolve().parents[2] / "ods_datasets.yml")
    csv_data = (
        "全国地方公共団体コード,ID,地方公共団体名,名称,所在地_連結表示\n"
        "132098,1,○○市,○○市役所,東京都○○市中央1-2-3\n"
    ).encode("utf-8")
    pkg = package(
        [{"id": "r1", "name": "公共施設一覧", "format": "CSV", "url": "https://example.jp/132098_public_facility.csv"}],
        title="公共施設一覧",
    )
    pkg_path = write_packages(tmp_path, [pkg])
    out_dir = tmp_path / "out"
    with patch("pipelines.ods._fetch", return_value=csv_data):
        ods.download_and_normalize(
            config_path=config_path,
            packages_path=pkg_path,
            dest_dir=str(out_dir),
        )

    rows = [json.loads(line) for line in (out_dir / "source_files.ndjson").read_text(encoding="utf-8").splitlines()]
    assert rows[0]["status"] == "ok"
    assert rows[0]["row_count"] == 1
    record = json.loads((out_dir / "public_facility.ndjson").read_text(encoding="utf-8"))
    assert record["address"] == "東京都○○市中央1-2-3"
