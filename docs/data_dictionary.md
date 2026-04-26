# Data Dictionary

## Main Analytical Dataset

File: `data/processed/projects_analytics.csv`

Rows: 2,368  
Columns: 46

| Column | Description |
|---|---|
| project_id | Unique World Bank project identifier. |
| project_name | Project title. |
| country_code | ISO2 country code used in the project layer. |
| country_name | Full country name. |
| region_name | World Bank region. |
| sector1_name | Main sector assigned to the project. |
| project_status | Raw project status code. |
| project_status_display | Human-readable project status. |
| approval_year | Year extracted from the board approval date. |
| updated_year | Year extracted from the last project update date. |
| closing_year | Year extracted from the project closing date. |
| total_amount | Total project amount. |
| total_commitment_amount | Total commitment amount. |
| lending_project_cost | Lending project cost. |
| gdp | GDP indicator matched by country and year. |
| population | Population indicator matched by country and year. |
| gdp_per_capita | GDP per capita indicator matched by country and year. |
| indicator_year | Year of the macroeconomic indicator matched to the project. |
| indicator_match_rule | Rule used to match project year with indicator year. |
| indicator_year_gap | Difference between project approval year and indicator year. |
| url | Project URL where available. |

## Final Opportunity Dataset

File: `data/processed/sales_opportunities_worldbank.csv`

Rows: 272  
Columns: 23

| Column | Description |
|---|---|
| project_id | Unique World Bank project identifier. |
| project_name | Project title. |
| country_code | ISO2 country code. |
| country_name | Country name. |
| sector1_name | Main sector. |
| project_status_display | Human-readable project status. |
| approval_year | Project approval year. |
| updated_year | Last update year. |
| total_amount | Total project amount. |
| total_commitment_amount | Total commitment amount. |
| historical_country_project_volume | Historical number of projects in the same country. |
| historical_country_avg_budget | Historical average project amount in the same country. |
| historical_sector_project_volume | Historical number of projects in the same sector. |
| historical_sector_avg_budget | Historical average project amount in the same sector. |
| strategic_country_flag | Indicates whether the country is a strategic priority market. |
| active_pipeline_flag | Indicates whether the project is active or in pipeline. |
| recent_project_flag | Indicates whether the project was recently approved. |
| recent_update_flag | Indicates whether the project was recently updated. |
| recent_selection_reason | Rule or rules that selected the project as recent. |
| commercial_score | Final commercial score from 0 to 100. |
| commercial_priority | Priority class: high, medium, or low. |
| commercial_score_reason | Compact explanation of the scoring components. |
| url | Project URL where available. |

