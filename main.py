"""東京都オープンデータカタログ データパイプライン。

1. catalog:   カタログメタデータ取得（CKAN API、全データセット・組織・グループ）
2. ods:       自治体標準オープンデータセット取得（ods_datasets.yml 定義の種別）
3. hokenjo:   都の保健所台帳取得（食品関係営業・環境衛生施設。geocode の前に実行する）
4. geocode:   住所をジオコーディング（ods と hokenjo の後に実行する）
5. childcare: 子育て施設データ取得（認可保育所・児童館。catalog の後に実行する）
6. stats:     都の統計データ取得（住民基本台帳による世帯と人口。catalog の後に実行する）
7. stats:     都の統計データ取得（外国人人口の時系列）
8. stats:     都の統計データ取得（毎月勤労統計調査の月間現金給与額）
9. stats:     都の統計データ取得（毎月勤労統計調査の月間出勤日数・実労働時間）
10. stats:    都の統計データ取得（毎月勤労統計調査の常用労働者数・パートタイム労働者比率）
11. stats:    都の統計データ取得（毎月勤労統計調査の就業形態別月間現金給与額）
12. stats:    都の統計データ取得（毎月勤労統計調査の就業形態別月間出勤日数・実労働時間）
13. stats:    都の統計データ取得（毎月勤労統計調査の就業形態別常用労働者数）
14. stats:    都の統計データ取得（毎月勤労統計調査の規模別月間現金給与額）
15. stats:    都の統計データ取得（毎月勤労統計調査の規模別月間出勤日数・実労働時間）
16. stats:    都の統計データ取得（毎月勤労統計調査の規模・就業形態別月間出勤日数・実労働時間）
17. stats:    都の統計データ取得（毎月勤労統計調査の規模・就業形態別月間現金給与額）
18. stats:    都の統計データ取得（毎月勤労統計調査の夏季・冬季賞与）
19. stats:    都の統計データ取得（毎月勤労統計調査の産業別労働異動率）
20. stats:    都の統計データ取得（毎月勤労統計調査の規模・産業別の指数）
21. stats:    都の統計データ取得（東京の労働力の就業状態・産業別就業者数・完全失業率）
22. stats:    都の統計データ取得（東京の労働力の東京都・南関東・全国の完全失業率）
23. industry:  東京都第3次産業活動指数（月次の原指数・季節調整済指数）
24. procurement: 区市町村の調達情報取得（発注予定・随意契約の締結状況。catalog の後に実行する）
25. dbt:      dbt ビルド
"""

import logging

from dbt.cli.main import dbtRunner

from pipelines.childcare import download_childcare
from pipelines.ckan import download_catalog
from pipelines.foreign_population import download_foreign_population
from pipelines.geocode import geocode
from pipelines.hokenjo import download_hokenjo
from pipelines.labour_bonus import download_labour_bonus
from pipelines.household_budget import download_household_budget
from pipelines.household_budget_by_age import download_household_budget_by_age
from pipelines.household_budget_by_expenditure_septile import (
    download_household_budget_by_expenditure_septile,
)
from pipelines.household_budget_by_income import download_household_budget_by_income
from pipelines.household_budget_by_income_septile import (
    download_household_budget_by_income_septile,
)
from pipelines.household_budget_by_occupation import (
    download_household_budget_by_occupation,
)
from pipelines.household_budget_by_size import download_household_budget_by_size
from pipelines.household_budget_by_type import download_household_budget_by_type
from pipelines.household_budget_by_tenure import download_household_budget_by_tenure
from pipelines.household_budget_workers_by_age import (
    download_household_budget_workers_by_age,
)
from pipelines.labour_earnings import download_labour_earnings
from pipelines.labour_earnings_by_employment_type import (
    download_labour_earnings_by_employment_type,
)
from pipelines.labour_earnings_by_size import download_labour_earnings_by_size
from pipelines.labour_earnings_by_size_and_employment_type import (
    download_labour_earnings_by_size_and_employment_type,
)
from pipelines.labour_employment import download_labour_employment
from pipelines.labour_employment_by_employment_type import (
    download_labour_employment_by_employment_type,
)
from pipelines.labour_hours import download_labour_hours
from pipelines.labour_hours_by_employment_type import (
    download_labour_hours_by_employment_type,
)
from pipelines.labour_hours_by_size import download_labour_hours_by_size
from pipelines.labour_hours_by_size_and_employment_type import (
    download_labour_hours_by_size_and_employment_type,
)
from pipelines.labour_force import download_labour_force
from pipelines.labour_force_activity import download_labour_force_activity
from pipelines.labour_force_activity_quarterly import (
    download_labour_force_activity_quarterly,
)
from pipelines.labour_force_by_age import download_labour_force_by_age
from pipelines.labour_force_by_employment_type import (
    download_labour_force_by_employment_type,
)
from pipelines.labour_force_by_occupation import download_labour_force_by_occupation
from pipelines.labour_force_quarterly import download_labour_force_quarterly
from pipelines.labour_force_status_quarterly import (
    download_labour_force_status_quarterly,
)
from pipelines.labour_force_unemployment_rate import (
    download_labour_force_unemployment_rate,
)
from pipelines.labour_force_unemployment_rate_quarterly import (
    download_labour_force_unemployment_rate_quarterly,
)
from pipelines.labour_index import download_labour_index
from pipelines.labour_turnover import download_labour_turnover
from pipelines.ods import download_and_normalize
from pipelines.procurement import download_procurement
from pipelines.resident_population import download_resident_population
from pipelines.seismic_risk import download_seismic_risk
from pipelines.tertiary_activity_index import download_tertiary_activity_index

logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger("pipelines")


def dbt_build():
    dbt = dbtRunner()

    result = dbt.invoke(["deps"])
    if not result.success:
        raise SystemExit("dbt deps failed")

    result = dbt.invoke(["build"])
    if not result.success:
        raise SystemExit("dbt build failed")

    result = dbt.invoke(["docs", "generate"])
    if not result.success:
        raise SystemExit("dbt docs generate failed")


def main():
    # 1. カタログメタデータ（CKAN API）
    logger.info("1/34: catalog (カタログメタデータ)")
    download_catalog("data/catalog")

    # 2. 自治体標準オープンデータセット（catalog のメタデータから対象を判定）
    logger.info("2/34: ods (自治体標準オープンデータセット)")
    download_and_normalize()

    # 3. 都の保健所台帳（配布ページから CSV のリンクを解決）
    logger.info("3/34: hokenjo (保健所台帳)")
    download_hokenjo("data/hokenjo")

    # 4. 住所のジオコーディング（ods と hokenjo が書いた NDJSON の住所を読む）
    logger.info("4/34: geocode (住所のジオコーディング)")
    geocode()

    # 5. 子育て施設データ（catalog のメタデータから最新版の一覧を解決）
    logger.info("5/34: childcare (子育て施設データ)")
    download_childcare("data/childcare")

    # 6. 都の統計データ（catalog のメタデータから最新月を解決）
    logger.info("6/34: stats (住民基本台帳による世帯と人口)")
    download_resident_population("data/resident_population")

    # 7. 都の統計データ（外国人人口の時系列。1ファイルに全年が入る）
    logger.info("7/34: stats (外国人人口)")
    download_foreign_population("data/foreign_population")

    # 8. 都の統計データ（毎月勤労統計調査。年報の一覧から各年の表を解決する）
    logger.info("8/34: stats (毎月勤労統計調査)")
    download_labour_earnings("data/labour_earnings")

    # 9. 都の統計データ（毎月勤労統計調査の第6表。第1表と同じ年報から取る）
    logger.info("9/34: stats (毎月勤労統計調査の労働時間)")
    download_labour_hours("data/labour_hours")

    # 10. 都の統計データ（毎月勤労統計調査の第10表。第1表と同じ年報から取る）
    logger.info("10/34: stats (毎月勤労統計調査の常用労働者数)")
    download_labour_employment("data/labour_employment")

    # 11. 都の統計データ（毎月勤労統計調査の第2表。第1表と同じ年報から取る）
    logger.info("11/34: stats (毎月勤労統計調査の就業形態別現金給与額)")
    download_labour_earnings_by_employment_type(
        "data/labour_earnings_by_employment_type"
    )

    # 12. 都の統計データ（毎月勤労統計調査の第7表。第1表と同じ年報から取る）
    logger.info("12/34: stats (毎月勤労統計調査の就業形態別労働時間)")
    download_labour_hours_by_employment_type("data/labour_hours_by_employment_type")

    # 13. 都の統計データ（毎月勤労統計調査の第11表。第1表と同じ年報から取る）
    logger.info("13/34: stats (毎月勤労統計調査の就業形態別常用労働者数)")
    download_labour_employment_by_employment_type(
        "data/labour_employment_by_employment_type"
    )

    # 14. 都の統計データ（毎月勤労統計調査の第3表。第1表と同じ年報から取る）
    logger.info("14/34: stats (毎月勤労統計調査の規模別現金給与額)")
    download_labour_earnings_by_size("data/labour_earnings_by_size")

    # 15. 都の統計データ（毎月勤労統計調査の第8表。第1表と同じ年報から取る）
    logger.info("15/34: stats (毎月勤労統計調査の規模別労働時間)")
    download_labour_hours_by_size("data/labour_hours_by_size")

    # 16. 都の統計データ（毎月勤労統計調査の第9表。第1表と同じ年報から取る）
    logger.info("16/34: stats (毎月勤労統計調査の規模・就業形態別労働時間)")
    download_labour_hours_by_size_and_employment_type(
        "data/labour_hours_by_size_and_employment_type"
    )

    # 17. 都の統計データ（毎月勤労統計調査の第4表。第1表と同じ年報から取る）
    logger.info("17/34: stats (毎月勤労統計調査の規模・就業形態別現金給与額)")
    download_labour_earnings_by_size_and_employment_type(
        "data/labour_earnings_by_size_and_employment_type"
    )

    # 18. 都の統計データ（毎月勤労統計調査の第5表。第1表と同じ年報から取る）
    logger.info("18/34: stats (毎月勤労統計調査の夏季・冬季賞与)")
    download_labour_bonus("data/labour_bonus")

    # 19. 都の統計データ（毎月勤労統計調査の第12表。第1表と同じ年報から取る）
    logger.info("19/34: stats (毎月勤労統計調査の産業別労働異動率)")
    download_labour_turnover("data/labour_turnover")

    # 20. 都の統計データ（毎月勤労統計調査の第13〜21表。第1表と同じ年報から取る）
    logger.info("20/34: stats (毎月勤労統計調査の規模・産業別の指数)")
    download_labour_index("data/labour_index")

    # 21. 都の統計データ（東京の労働力。年平均の一覧から各年の第1表を解決する）
    logger.info("21/34: stats (東京の労働力)")
    download_labour_force("data/labour_force")

    # 22. 都の統計データ（東京の労働力。年平均の一覧から各年の参考表を解決する）
    logger.info("22/34: stats (東京の労働力の完全失業率の比較)")
    download_labour_force_unemployment_rate("data/labour_force_unemployment_rate")

    # 23. 都の統計データ（東京の労働力。年平均の一覧から各年の第2表を解決する）
    logger.info("23/34: stats (東京の労働力の就業状態・活動状態別15歳以上人口)")
    download_labour_force_activity("data/labour_force_activity")

    # 24. 都の統計データ（東京の労働力。年平均の一覧から各年の第3表を解決する）
    logger.info("24/34: stats (東京の労働力の年齢階級別就業状態)")
    download_labour_force_by_age("data/labour_force_by_age")

    # 25. 都の統計データ（東京の労働力。年平均の一覧から各年の第6表を解決する）
    logger.info("25/34: stats (東京の労働力の主な職業別就業者数)")
    download_labour_force_by_occupation("data/labour_force_by_occupation")

    # 26. 都の統計データ（東京の労働力。年平均の一覧から各年の第8表を解決する）
    logger.info("26/34: stats (東京の労働力の年齢階級・雇用形態別の役員を除く雇用者数)")
    download_labour_force_by_employment_type("data/labour_force_by_employment_type")

    # 27. 都の統計データ（東京の労働力。四半期平均の一覧から各四半期の第1表と参考表を解決する）
    logger.info("27/34: stats (東京の労働力の四半期平均と完全失業率の比較)")
    download_labour_force_quarterly("data/labour_force_quarterly")
    download_labour_force_unemployment_rate_quarterly(
        "data/labour_force_unemployment_rate_quarterly"
    )

    # 28. 都の統計データ（東京の労働力。四半期平均の一覧から各四半期の第2表を解決する）
    logger.info("28/34: stats (東京の労働力の四半期平均の就業状態・活動状態別15歳以上人口)")
    download_labour_force_activity_quarterly("data/labour_force_activity_quarterly")

    # 29. 都の統計データ（東京の労働力。四半期平均の一覧から各四半期の第3表を解決する）
    logger.info("29/34: stats (東京の労働力の四半期平均の従業上の地位別就業者数)")
    download_labour_force_status_quarterly("data/labour_force_status_quarterly")

    # 30. 東京都生計分析調査（都民のくらしむき。年報の一覧から最新年の長期時系列表1と、各年報の第2表・第3表・第4表・第5表・第6表・第7表・第8表・第9表・第19表を解決する）
    logger.info("30/34: stats (都民のくらしむきの家計収支)")
    download_household_budget("data/household_budget")
    download_household_budget_by_expenditure_septile(
        "data/household_budget_by_expenditure_septile"
    )
    download_household_budget_by_income("data/household_budget_by_income")
    download_household_budget_by_income_septile(
        "data/household_budget_by_income_septile"
    )
    download_household_budget_by_age("data/household_budget_by_age")
    download_household_budget_by_size("data/household_budget_by_size")
    download_household_budget_by_type("data/household_budget_by_type")
    download_household_budget_by_tenure("data/household_budget_by_tenure")
    download_household_budget_by_occupation("data/household_budget_by_occupation")
    download_household_budget_workers_by_age("data/household_budget_workers_by_age")

    # 31. 東京都第3次産業活動指数（CKAN のパッケージから月次の2ファイルを解決する）
    logger.info("31/34: industry (第3次産業活動指数)")
    download_tertiary_activity_index("data/tertiary_activity_index")

    # 32. 区市町村の調達情報（catalog のメタデータからリソースを分類する）
    logger.info("32/34: procurement (調達情報)")
    download_procurement("data/procurement")

    # 33. 町丁目ごとの地震の地域危険度（catalog のパッケージから最新の回を解決する）
    logger.info("33/34: disaster (地震の地域危険度)")
    download_seismic_risk("data/seismic_risk")

    # 34. dbt ビルド
    logger.info("34/34: dbt build")
    dbt_build()


if __name__ == "__main__":
    main()
