with source_assessments as (
    select
        cast(assessment_id as varchar) as assessment_id,
        cast(customer_id as varchar) as customer_id,
        cast(account_id as varchar) as account_id,
        cast(risk_score as number(6, 2)) as risk_score,
        upper(trim(cast(risk_tier as varchar))) as risk_tier,
        cast(transaction_amount as number(18, 2)) as transaction_amount,
        upper(trim(cast(currency as varchar))) as currency,
        cast(assessed_at as timestamp_ntz) as assessed_at,
        cast(ingested_at as timestamp_ntz) as ingested_at,
        cast(customer_full_name as varchar) as customer_full_name,
        cast(national_id_hash as varchar) as national_id_hash
    from {{ source('finrisk_raw', 'raw_risk_assessments') }}
    where assessment_id is not null
      and customer_id is not null
)

select *
from source_assessments