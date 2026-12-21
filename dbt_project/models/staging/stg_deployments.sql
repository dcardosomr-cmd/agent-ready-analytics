with source as (
    select * from {{ source('raw', 'deployments') }}
),

renamed as (
    select
        deployment_id,
        project_id,
        {{ parse_timestamp('deployed_at') }}    as deployed_at,
        lower(custom_domain) = 'true'           as has_custom_domain,
        environment
    from source
)

select * from renamed