{# 地域・年齢別人口のステージング。総人口・男女別・5歳階級×男女の人口と世帯数を数値化し、
   調査年月日を DATE に正規化する（コンパクト表記 YYYYMMDD も許容）。

   同じ（自治体・調査年月日・地域）が複数のリソースから入った場合は現行の版だけを残す
   （規則と根拠は ods_latest_resource マクロ）。正規化を CTE に分けるのは、qualify から
   raw の列が見えると survey_date が DATE ではなく元の文字列で束縛され、日付の表記が
   違うだけの重複が残るため。 #}

{% set count_columns = [
    'total_population', 'male', 'female',
    'age_0_4_male', 'age_0_4_female',
    'age_5_9_male', 'age_5_9_female',
    'age_10_14_male', 'age_10_14_female',
    'age_15_19_male', 'age_15_19_female',
    'age_20_24_male', 'age_20_24_female',
    'age_25_29_male', 'age_25_29_female',
    'age_30_34_male', 'age_30_34_female',
    'age_35_39_male', 'age_35_39_female',
    'age_40_44_male', 'age_40_44_female',
    'age_45_49_male', 'age_45_49_female',
    'age_50_54_male', 'age_50_54_female',
    'age_55_59_male', 'age_55_59_female',
    'age_60_64_male', 'age_60_64_female',
    'age_65_69_male', 'age_65_69_female',
    'age_70_74_male', 'age_70_74_female',
    'age_75_79_male', 'age_75_79_female',
    'age_80_84_male', 'age_80_84_female',
    'age_85over_male', 'age_85over_female',
    'households',
] %}

with normalized as (
select
    municipality_code as local_government_code,
    area_code,
    organization_name,
    prefecture,
    city,
    coalesce({{ ods_date('survey_date') }}, try_strptime(survey_date, '%Y%m%d')::date) as survey_date,
    area_name,
    {% for col in count_columns -%}
    try_cast(replace({{ col }}, ',', '') as bigint) as {{ col }},
    {% endfor -%}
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
