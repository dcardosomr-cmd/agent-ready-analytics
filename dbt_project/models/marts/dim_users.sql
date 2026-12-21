with users as (
    select * from {{ ref('stg_users') }}
),

first_paid as (
    select user_id, min(period_start_at) as first_paid_at
    from {{ ref('int_subscription_periods') }}
    group by user_id
),

current_plan as (
    select user_id, plan as current_plan
    from {{ ref('int_subscription_periods') }}
    where is_current
)

select
    cast(u.user_id as varchar)         as user_id,
    cast(u.signup_at as timestamp)     as signup_at,
    cast(u.email_domain as varchar)    as email_domain,
    cast(u.country_code as varchar)    as country_code,
    cast(u.is_internal as boolean)     as is_internal,
    cast(f.first_paid_at as timestamp) as first_paid_at,
    cast(coalesce(c.current_plan, 'free') as varchar) as current_plan,
    cast(
        f.first_paid_at is not null
        and f.first_paid_at <= u.signup_at + interval 30 day
        as boolean)                    as converted_within_30d
from users u
left join first_paid f using (user_id)
left join current_plan c using (user_id)
