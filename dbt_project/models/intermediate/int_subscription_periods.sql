with events as (
    select * from {{ ref('stg_subscription_events') }}
),

users as (
    select user_id, is_internal
    from {{ ref('stg_users') }}
),

ordered as (
    select
        e.*,
        lead(event_at)   over w as next_event_at,
        lead(event_type) over w as next_event_type
    from events e
    window w as (partition by user_id order by event_at, subscription_event_id)
),

periods as (
    select
        subscription_event_id as subscription_period_id,
        user_id,
        plan,
        amount_eur            as monthly_amount_eur,
        event_type            as opened_by,
        event_at              as period_start_at,
        next_event_at         as period_end_at,
        next_event_type       as closed_by
    from ordered
    where event_type in ('started', 'upgraded')
)

select
    p.*,
    p.period_end_at is null as is_current
from periods p
inner join users u using (user_id)
where not u.is_internal
  and coalesce(p.closed_by, '') <> 'refunded'