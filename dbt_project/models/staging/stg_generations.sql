with source as (
    select * from {{ source('raw', 'generations') }}
),

renamed as (
    select
        generation_id,
        prompt_id,
        cast(attempt as integer)               as attempt_number,
        model                                  as model_name,
        status                                 as generation_status,
        status = 'success'                     as is_successful,
        cast(tokens_in as integer)             as input_tokens,
        cast(tokens_out as integer)            as output_tokens,
        cast(cost_usd as decimal(12, 6))       as cost_usd,
        cast(latency_ms as integer)            as latency_ms,
        {{ parse_timestamp('created_at') }}    as generated_at
    from source
),

-- Duplicate events from the logger: keep one row per generation_id.
-- Retries are NOT duplicates: each attempt has its own generation_id.
deduplicated as (
    select *
    from renamed
    qualify row_number() over (partition by generation_id order by generated_at) = 1
)

select * from deduplicated