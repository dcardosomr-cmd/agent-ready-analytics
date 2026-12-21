with source as (
    select * from {{ source('raw', 'prompts') }}
),

renamed as (
    select
        prompt_id,
        project_id,
        user_id,
        cast(prompt_chars as integer)      as prompt_chars,
        {{ parse_timestamp('sent_at') }}   as sent_at
    from source
),

-- The event logger sometimes sends the same prompt twice.
-- Keep one row per prompt_id.
deduplicated as (
    select *
    from renamed
    qualify row_number() over (partition by prompt_id order by sent_at) = 1
)

select * from deduplicated