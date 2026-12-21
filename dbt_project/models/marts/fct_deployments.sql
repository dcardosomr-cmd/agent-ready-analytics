select
    cast(d.deployment_id as varchar)  as deployment_id,
    cast(d.project_id as varchar)     as project_id,
    cast(p.user_id as varchar)        as user_id,
    cast(d.deployed_at as timestamp)  as deployed_at,
    cast(u.is_internal as boolean)    as is_internal_user
from {{ ref('stg_deployments') }} d
inner join {{ ref('stg_projects') }} p using (project_id)
inner join {{ ref('stg_users') }} u on u.user_id = p.user_id
