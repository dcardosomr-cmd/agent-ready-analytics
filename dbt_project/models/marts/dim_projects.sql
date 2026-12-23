select
    cast(project_id as varchar)          as project_id,
    cast(user_id as varchar)             as user_id,
    cast(first_prompt_at as timestamp)   as first_prompt_at,
    cast(first_deployed_at as timestamp) as first_deployed_at,
    cast(deployed_within_14d as boolean) as deployed_within_14d
from {{ ref('int_project_first_prompts') }}
