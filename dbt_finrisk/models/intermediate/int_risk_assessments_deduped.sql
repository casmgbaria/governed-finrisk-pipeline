with staged as (
    select *
    from {{ ref('stg_risk_assessments') }}
),

ranked as (
    select
        *,
        row_number() over (
            partition by assessment_id
            order by assessed_at desc, ingested_at desc
        ) as row_num,
        avg(risk_score) over (
            partition by customer_id
            order by assessed_at
            rows between 6 preceding and current row
        ) as rolling_7_event_avg_score
    from staged
)

select
    assessment_id,
    customer_id,
    account_id,
    risk_score,
    round(rolling_7_event_avg_score, 2) as rolling_7_event_avg_score,
    risk_tier,
    transaction_amount,
    currency,
    assessed_at,
    ingested_at,
    customer_full_name,
    national_id_hash
from ranked
where row_num = 1