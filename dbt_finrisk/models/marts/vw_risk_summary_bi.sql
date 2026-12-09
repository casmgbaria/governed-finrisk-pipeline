select
    f.assessment_id,
    f.assessment_date,
    f.entity_id,
    d.segment_name,
    d.region_code,
    concat('ACCT-****', right(coalesce(d.account_token, '0000'), 4)) as masked_account_ref,
    f.risk_score,
    f.status,
    f.updated_at
from {{ ref('fct_risk_assessments') }} f
left join {{ ref('dim_customer_entity') }} d
    on f.entity_id = d.entity_id
where d.is_current = true
