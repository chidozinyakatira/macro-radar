{{ config(materialized='table') }}

with base as (
    select
        country_code,
        country_name,
        year,
        inflation_pct,
        gdp_growth_pct,
        unemployment_pct,
        real_interest_rate_pct,
        indicators_reported
    from {{ ref('int_country_year') }}
),

us as (
    select year, inflation_pct as us_inflation_pct
    from base
    where country_code = 'USA'
)

select
    b.country_code,
    b.country_name,
    b.year,
    b.inflation_pct,
    b.gdp_growth_pct,
    b.unemployment_pct,
    b.real_interest_rate_pct,
    case
        when b.inflation_pct is null then 'no data'
        when b.inflation_pct < 5      then 'low (<5%)'
        when b.inflation_pct < 20     then 'moderate (5-20%)'
        when b.inflation_pct < 100    then 'high (20-100%)'
        else 'extreme (100%+)'
    end as inflation_band,
    b.inflation_pct - lag(b.inflation_pct) over (
        partition by b.country_code order by b.year
    ) as inflation_change_pp,
    b.inflation_pct - us.us_inflation_pct as gap_vs_us_pp,
    b.indicators_reported < 4 as has_missing_indicators
from base b
left join us on b.year = us.year