{# 地域・年齢別人口のステージング。総人口・男女別・5歳階級×男女の人口と世帯数を数値化し、
   調査年月日を DATE に正規化する（コンパクト表記 YYYYMMDD も許容）。

   同じ（自治体・調査年月日・地域）が複数のリソースから入った場合は現行の版だけを残す
   （規則と根拠は ods_latest_resource マクロ）。正規化を CTE に分けるのは、qualify から
   raw の列が見えると survey_date が DATE ではなく元の文字列で束縛され、日付の表記が
   違うだけの重複が残るため。 #}

with normalized as (
select
    municipality_code as local_government_code,
    area_code,
    organization_name,
    prefecture,
    city,
    coalesce({{ ods_date('survey_date') }}, try_strptime(survey_date, '%Y%m%d')::date) as survey_date,
    area_name,
    try_cast(total_population as bigint) as total_population,
    try_cast(male as bigint) as male,
    try_cast(female as bigint) as female,
    try_cast(age_0_4_male as bigint) as age_0_4_male,
    try_cast(age_0_4_female as bigint) as age_0_4_female,
    try_cast(age_5_9_male as bigint) as age_5_9_male,
    try_cast(age_5_9_female as bigint) as age_5_9_female,
    try_cast(age_10_14_male as bigint) as age_10_14_male,
    try_cast(age_10_14_female as bigint) as age_10_14_female,
    try_cast(age_15_19_male as bigint) as age_15_19_male,
    try_cast(age_15_19_female as bigint) as age_15_19_female,
    try_cast(age_20_24_male as bigint) as age_20_24_male,
    try_cast(age_20_24_female as bigint) as age_20_24_female,
    try_cast(age_25_29_male as bigint) as age_25_29_male,
    try_cast(age_25_29_female as bigint) as age_25_29_female,
    try_cast(age_30_34_male as bigint) as age_30_34_male,
    try_cast(age_30_34_female as bigint) as age_30_34_female,
    try_cast(age_35_39_male as bigint) as age_35_39_male,
    try_cast(age_35_39_female as bigint) as age_35_39_female,
    try_cast(age_40_44_male as bigint) as age_40_44_male,
    try_cast(age_40_44_female as bigint) as age_40_44_female,
    try_cast(age_45_49_male as bigint) as age_45_49_male,
    try_cast(age_45_49_female as bigint) as age_45_49_female,
    try_cast(age_50_54_male as bigint) as age_50_54_male,
    try_cast(age_50_54_female as bigint) as age_50_54_female,
    try_cast(age_55_59_male as bigint) as age_55_59_male,
    try_cast(age_55_59_female as bigint) as age_55_59_female,
    try_cast(age_60_64_male as bigint) as age_60_64_male,
    try_cast(age_60_64_female as bigint) as age_60_64_female,
    try_cast(age_65_69_male as bigint) as age_65_69_male,
    try_cast(age_65_69_female as bigint) as age_65_69_female,
    try_cast(age_70_74_male as bigint) as age_70_74_male,
    try_cast(age_70_74_female as bigint) as age_70_74_female,
    try_cast(age_75_79_male as bigint) as age_75_79_male,
    try_cast(age_75_79_female as bigint) as age_75_79_female,
    try_cast(age_80_84_male as bigint) as age_80_84_male,
    try_cast(age_80_84_female as bigint) as age_80_84_female,
    try_cast(age_85over_male as bigint) as age_85over_male,
    try_cast(age_85over_female as bigint) as age_85over_female,
    try_cast(households as bigint) as households,
    notes,
    _extras as extras,
    _package_id as package_id,
    _resource_id as resource_id,
    try_cast(_resource_modified as timestamp) as resource_modified,
    _org_code as org_code,
    _org_title as org_title,
    _source_url as source_url
from {{ ref('raw_population') }}
)

select *
from normalized
{{ ods_latest_resource(['org_code', 'survey_date', 'area_code', 'area_name']) }}
