{% snapshot snp_customer_risk_tier %}

{{
    config(
      target_database='FINRISK_DW',
      target_schema='SNAPSHOTS',
      unique_key='entity_id',
      strategy='check',
      check_cols=['risk_tier', 'status', 'region_code'],
      invalidate_hard_deletes=True
    )
}}

select
    entity_id,
    risk_tier,
    status,
    region_code,
    updated_at
from {{ ref('stg_grc_risk_assessments') }}

{% endsnapshot %}
