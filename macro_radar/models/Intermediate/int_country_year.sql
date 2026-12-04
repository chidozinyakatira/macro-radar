select
    country_code,
    country_name,
    year,
    max(case when indicator = 'inflation_cpi_pct'        then value end) as inflation_pct,
    max(case when indicator = 'gdp_growth_pct'           then value end) as gdp_growth_pct,
    max(case when indicator = 'unemployment_pct'         then value end) as unemployment_pct,
    max(case when indicator = 'real_interest_rate_pct'   then value end) as real_interest_rate_pct,
    count(distinct indicator)                            as indicators_reported
from {{ ref('stg_worldbank_indicators') }}
group by country_code, country_name, year