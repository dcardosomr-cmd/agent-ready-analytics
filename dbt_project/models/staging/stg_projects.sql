with source as (
    select * from {{ source('raw', 'projects') }}
),

renamed as (
    select
        project_id,
        user_id,
        template,
        project_name,
        {{ parse_timestamp('created_at') }} as created_at
    from source
)

select *
from renamed