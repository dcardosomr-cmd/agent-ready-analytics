with source as (
    select * from {{ source('raw', 'subscription_events') }}
),

renamed as (
    select
        subscription_event_id,
        user_id,
        {{ parse_timestamp('event_at') }} as event_at,
        event_type,
        plan,
       cast(amount_eur as decimal(10, 2))     as amount_eur,
    from source
)

select *
from renamed