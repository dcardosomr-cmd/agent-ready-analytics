with periods as (
    select * from {{ ref('int_subscription_periods') }}
),

bounds as (
    select
        min(event_at)::date as first_day,
        max(event_at)::date as last_day
    from {{ ref('stg_subscription_events') }}
),

days as (
    select cast(unnest(generate_series(first_day, last_day, interval 1 day)) as date) as day
    from bounds
)

select
    cast(d.day as date)                       as day,
    cast(p.user_id as varchar)                as user_id,
    cast(p.subscription_period_id as varchar) as subscription_period_id,
    cast(p.plan as varchar)                   as plan,
    cast(p.monthly_amount_eur as double)      as mrr_eur
from days d
inner join periods p
    on d.day >= p.period_start_at::date
   and (p.period_end_at is null or d.day < p.period_end_at::date)
