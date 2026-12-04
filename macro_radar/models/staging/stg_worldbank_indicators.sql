select
    country_code,
    country_name,
    case indicator_code
        when 'FP.CPI.TOTL.ZG'     then 'inflation_cpi_pct'
        when 'NY.GDP.MKTP.KD.ZG'  then 'gdp_growth_pct'
        when 'SL.UEM.TOTL.ZS'     then 'unemployment_pct'
        when 'FR.INR.RINR'        then 'real_interest_rate_pct'
    end as indicator,
    year,
    value,
    loaded_at
from {{ source('raw', 'worldbank_indicators') }}