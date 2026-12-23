select cast(unnest(generate_series(date '2026-01-01', date '2027-12-31', interval 1 day)) as date) as date_day
