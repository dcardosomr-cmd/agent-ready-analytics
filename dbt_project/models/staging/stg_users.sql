with source as (
    select * from {{ source('raw', 'users') }}
),

renamed as (
    select
        user_id,
        {{ parse_timestamp('signup_at') }} as signup_at,
        lower(email)                                        as email,
        split_part(lower(email), '@', 2)                    as email_domain,
        split_part(lower(email), '@', 2) = 'appbuilder-internal.io' as is_internal,
        upper(country) as country_code,
        acquisition_channel
    from source
)

select *
from renamed