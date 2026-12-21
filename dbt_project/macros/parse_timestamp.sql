{#
  Raw events log timestamps in four different formats:
    2026-08-19T12:24:54Z        UTC
    2026-08-19T13:24:54+01:00   with an offset
    2026-08-19 12:24:54         no timezone (the service logs in UTC)
    1787142294                  unix seconds
  This macro turns all of them into one UTC timestamp (no timezone attached).
#}
{% macro parse_timestamp(column) %}
    case
        when {{ column }} is null then null
        when regexp_full_match({{ column }}, '\d+')
            then timezone('UTC', to_timestamp(cast({{ column }} as bigint)))
        when regexp_matches({{ column }}, '(Z|[+-]\d{2}:\d{2})$')
            then timezone('UTC', cast({{ column }} as timestamptz))
        else cast({{ column }} as timestamp)
    end
{% endmacro %}