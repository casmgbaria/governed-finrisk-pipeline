{{
    config(
        materialized='incremental',
        incremental_strategy='merge',
        unique_key='assessment_id',
        cluster_by=['assessment_date']
    )
}}

with staged as (
    select
        assessment_id,
        entity_id,
        cast(assessment_date as date) as assessment_date,
        cast(risk_score as number(10, 2)) as risk_score,
        upper(trim(status)) as status,
        cast(updated_at as timestamp_ntz) as updated_at,
        row_number() over (
            partition by assessment_id
            order by updated_at desc
        ) as rn
    from {{ ref('stg_grc_risk_assessments') }}
    {% if is_incremental() %}
    where updated_at >= (
        select dateadd('hour', -2, coalesce(max(updated_at), '1970-01-01'::timestamp_ntz))
        from {{ this }}
    )
    {% endif %}
)

select
    assessment_id,
    entity_id,
    assessment_date,
    risk_score,
    status,
    updated_at
from staged
where rn = 1
