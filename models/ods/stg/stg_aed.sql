{# AED設置箇所のステージング。緯度経度を数値化し、小児対応設備を BOOLEAN に正規化する。 #}

{{ ods_geocoded_source('raw_aed') }}
select
    municipality_code as local_government_code,
    facility_id,
    name,
    name_kana,
    address,
    prefecture,
    city,
    postal_code,
    phone_number,
    try_cast(lat as double) as latitude,
    try_cast(lon as double) as longitude,
    {{ ods_geo_columns(geocoded=true) }},
    install_position,
    available_days,
    start_time,
    end_time,
    available_notes,
    {{ ods_flag('for_children') }} as for_children,
    url,
    notes,
    _extras as extras,
    _package_id as package_id,
    _resource_id as resource_id,
    _org_code as org_code,
    _org_title as org_title,
    _source_url as source_url
from geocoded
