with prompts as (
    select * from {{ ref('stg_prompts') }}
),

users as (
    select user_id, is_internal
    from {{ ref('stg_users') }}
),

deployments as (
    select project_id, min(deployed_at) as first_deployed_at
    from {{ ref('stg_deployments') }}
    group by project_id
),

first_prompts as (
    select
        p.project_id,
        p.user_id,
        p.prompt_id  as first_prompt_id,
        p.sent_at    as first_prompt_at
    from prompts p
    inner join users u using (user_id)
    where not u.is_internal
    qualify row_number() over (partition by p.project_id order by p.sent_at, p.prompt_id) = 1
)

select
    f.project_id,
    f.user_id,
    f.first_prompt_id,
    f.first_prompt_at,
    d.first_deployed_at,
    d.first_deployed_at is not null
        and d.first_deployed_at <= f.first_prompt_at + interval 14 day
        as deployed_within_14d
from first_prompts f
left join deployments d using (project_id)