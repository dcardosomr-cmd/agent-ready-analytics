select
    cast(g.prompt_id as varchar)          as prompt_id,
    cast(g.project_id as varchar)         as project_id,
    cast(g.user_id as varchar)            as user_id,
    cast(g.first_attempt_at as timestamp) as generated_at,
    cast(g.attempt_count as bigint)       as attempt_count,
    cast(g.was_retried as boolean)        as was_retried,
    cast(g.is_successful as boolean)      as is_successful,
    cast(g.final_model_name as varchar)   as model_name,
    cast(u.is_internal as boolean)        as is_internal_user
from {{ ref('int_generation_attempts') }} g
inner join {{ ref('stg_users') }} u using (user_id)
