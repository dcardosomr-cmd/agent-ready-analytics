with generations as (
    select * from {{ ref('stg_generations') }}
),

prompts as (
    select prompt_id, project_id, user_id
    from {{ ref('stg_prompts') }}
),

attempts as (
    select
        prompt_id,
        count(*)                as attempt_count,
        min(generated_at)       as first_attempt_at,
        max(generated_at)       as last_attempt_at,
        bool_or(is_successful)  as is_successful,
        arg_max(model_name, attempt_number) as final_model_name
    from generations
    group by prompt_id
)

select
    a.prompt_id,
    p.project_id,
    p.user_id,
    a.attempt_count,
    a.attempt_count > 1     as was_retried,
    a.is_successful,
    a.final_model_name,
    a.first_attempt_at,
    a.last_attempt_at
from attempts a
inner join prompts p using (prompt_id)