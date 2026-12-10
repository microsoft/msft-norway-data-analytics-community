# Customer 360 Gold Layer — Contoso Operational Analytics

This lakehouse contains curated, business-ready data for operational risk analysis, service efficiency monitoring, and customer health assessment across Contoso's European customer portfolio.

## Data Model
Star schema optimized for analytical queries with three grain levels:
- **Detail grain:** customer-site-date (`fact_customer_site_daily_gold`)
- **Customer grain:** customer-date aggregates (`customer_daily_kpi_gold`)
- **Regional grain:** region-date aggregates (`region_daily_kpi_gold`)

## Dimensions
Customer attributes (segment, region, active status), site locations (country, parent customer), and calendar attributes (year, month, day, weekend flag).

## Key Metrics
Alarm events, false alarm rates, support case volumes and rates, service time allocation, and risk scoring (0–1 scale with categorical bands: Critical, High, Medium, Low).

## Use Cases
- Identify high-risk customers and sites requiring immediate attention
- Track operational efficiency through false alarm and support case rate trends
- Perform root cause analysis by drilling from regional trends to specific site-level issues
- Compare performance across regions, customer segments, and time periods

## Data Freshness
Daily batch updates. Historical data available from January 2025. Covers 60 customers and 180 sites across multiple regions.

## Query Optimization
Pre-aggregated KPI tables enable fast customer and regional summaries. Use the detail fact table only for site-level drill-down to maximize performance.
