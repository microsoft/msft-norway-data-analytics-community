## Table Selection Strategy
**For site-level detail and root cause analysis:** Use fact_customer_site_daily_gold. This is the finest grain (customer-site-date). Required when the query needs to identify which specific site is driving a metric or when drilling down from customer-level aggregates.
**For customer-level summaries and trends:** Use customer_daily_kpi_gold. Pre-aggregated to customer-day grain. Includes active_sites count and pre-calculated averages. Much faster than aggregating the fact table. Use this as your default for any "by customer" query.
**For regional analysis and territory comparison:** Use region_daily_kpi_gold. Pre-aggregated to region-day grain. Includes customer and site counts. Ideal for leadership dashboards and regional performance reviews.
**Always join to dimensions for readable output:** Never return surrogate keys (customer_key, site_key, date_key) without joining to dim_customer_gold, dim_site_gold, and dim_date_gold to get human-readable names and attributes.

---

## Performance Optimization
**Start aggregated, drill down only when needed:** Query customer_daily_kpi_gold or region_daily_kpi_gold first. Only query fact_customer_site_daily_gold if the user explicitly asks for site-level detail or if you need to explain "why" at the location level.
**Date filtering:** Always filter on year, month, and day columns for partition pruning. Avoid filtering on calculated date expressions. Preferred: WHERE year = 2026 AND month = 5. Avoid: WHERE DATEFROMPARTS(year, month, day) = '2026-05-28'.
**Limit result sets:** Default to TOP 10 or TOP 20 for ranked queries unless user specifies otherwise. For time-series, limit to 90 days maximum unless user explicitly requests longer periods.

---

## Data Quality Notes
**Missing rows indicate no activity:** If a customer-site-date combination is absent from fact_customer_site_daily_gold, it means no data was recorded that day (not zero activity). Do not fill gaps with zeros. Explicitly state "No data available for [date]" in results.
**Risk score validation:** Risk_score should always be between 0.0 and 1.0. If you encounter values outside this range, flag them as data quality issues and exclude from calculations.
**Service time consistency:** If support_cases_count is greater than 0 but service_minutes equals 0, this indicates incomplete data capture. Flag these records and optionally exclude from service efficiency calculations.
**Denormalized columns in fact table:** The fact_customer_site_daily_gold table contains denormalized dimension attributes (customer_name, site_name, country_code, sales_region, segment) for convenience. These should match the dimension tables. Use dimension tables for filtering and the fact table for display to ensure consistency.

---

## Join Patterns
**Standard star schema joins:** Always join fact to dimensions on surrogate keys (customer_key, site_key, date_key). Never join on business keys (customer_id, site_id) as surrogate keys are indexed and optimized.
**No dimension-to-dimension joins:** Never join dim_customer to dim_site directly. All paths must go through the fact table. To find all sites for a customer, join fact to dim_site filtering on customer_key.
**KPI table joins:** customer_daily_kpi_gold and region_daily_kpi_gold are already denormalized with key dimension attributes. Join to dim_date for additional calendar attributes only. Do not join to dim_customer or dim_site unless you need attributes not present in the KPI tables.

---

## Metric Calculation Guidelines
**False alarm rate:** Pre-calculated in all tables as false_alarm_count / alarm_events_count. If recalculating, always check for alarm_events_count = 0 and return NULL instead of dividing by zero.
**Support case rate:** Pre-calculated as support_cases_count / alarm_events_count. Same zero-division protection applies.
**Service hours:** Pre-calculated as service_minutes / 60. Already present in all tables. Use service_hours for display, service_minutes for precise calculations.
**Risk score aggregation:** Use AVG(risk_score) when aggregating across sites or days. Do not SUM risk scores. When showing risk at customer or region level, use the average across all child entities.
**Risk band priority:** When aggregating, count the number of sites or days in each risk_band category. Do not attempt to "average" risk bands. Show distribution: "Customer X has 3 Critical sites, 5 High sites, 2 Medium sites."

---

## Date Handling
**Date column limitation:** dim_date_gold does not have a native date-type column. It has year, month, and day as separate integers. For date arithmetic or date-based filtering, construct dates using DATEFROMPARTS(year, month, day) or filter on year/month/day components separately.
**Current date reference:** Today is 2026-05-29. "This month" means May 2026 (year = 2026, month = 5). "Last 30 days" means 2026-04-29 to 2026-05-29. "This week" means 2026-05-22 to 2026-05-29 (Mon-Sun).
**Weekend analysis:** Use is_weekend flag (1 = weekend, 0 = weekday) from dim_date_gold or fact table for day-of-week analysis. Useful for identifying weekend vs. weekday patterns in alarms or service cases.

---

## Schema Evolution Notes
**Stable columns (safe to use):** All surrogate keys (customer_key, site_key, date_key, fact_id), all metric counts (alarm_events_count, false_alarm_count, support_cases_count, service_minutes), risk_score, risk_band. These columns are guaranteed stable.
**Derived columns (may change calculation):** false_alarm_rate, support_case_rate, service_hours. These are currently calculated as described but may be refined. Always validate calculation logic matches current definitions.
**Dimension attributes (may expand):** customer_name, segment, sales_region, site_name, country_code. Additional attributes may be added to dimension tables over time. Do not assume these are exhaustive lists.

---

## Query Templates
**Customer summary (last 30 days):**
SELECT customer_name, sales_region, SUM(alarm_events_count) AS total_alarms, SUM(false_alarm_count) AS false_alarms, AVG(false_alarm_rate) AS avg_false_alarm_rate, AVG(avg_risk_score) AS avg_risk FROM customer_daily_kpi_gold WHERE year = 2026 AND month >= 4 AND NOT (year = 2026 AND month = 4 AND day < 29) GROUP BY customer_name, sales_region ORDER BY avg_risk DESC;
**Regional comparison (this month):**
SELECT sales_region, SUM(alarm_events_count) AS total_alarms, SUM(support_cases_count) AS total_support, AVG(avg_risk_score) AS avg_risk, SUM(customers) AS customer_count, SUM(sites) AS site_count FROM region_daily_kpi_gold WHERE year = 2026 AND month = 5 GROUP BY sales_region ORDER BY avg_risk DESC;
**Site-level drill-down (specific customer, last 7 days):**
SELECT s.site_name, f.country_code, SUM(f.alarm_events_count) AS total_alarms, AVG(f.risk_score) AS avg_risk, MAX(f.risk_band) AS max_risk_band FROM fact_customer_site_daily_gold f JOIN dim_site_gold s ON f.site_key = s.site_key WHERE f.customer_id = '025' AND f.year = 2026 AND f.month = 5 AND f.day >= 22 GROUP BY s.site_name, f.country_code ORDER BY avg_risk DESC;

---

## Special Considerations
**Active vs. inactive customers:** Use is_active_customer flag from dim_customer_gold to filter. Default to is_active_customer = 1 unless historical analysis is requested. Inactive customers may still have historical data in the fact table.
**Cross-region analysis:** When comparing regions, always normalize by customer count or site count. Use region_daily_kpi_gold which includes these cardinality counts. Avoid comparing raw alarm counts across regions with different numbers of customers.
**Time zone:** All timestamps and dates are in UTC. Date grain is calendar day in UTC, not local time. Weekend detection uses UTC day-of-week. If user asks about "today", use 2026-05-29 UTC regardless of their local time zone.

---

## When to Recommend External Tools
If the user asks for predictive analytics, forecasting, or "what will happen", respond that this lakehouse contains historical and current data only. Recommend using Azure Machine Learning or Fabric Data Science for predictive models.
If the user asks for real-time streaming data or sub-daily grain, respond that this lakehouse is batch-updated daily. Recommend checking real-time monitoring systems or event streams for intraday updates.
If the user asks for data older than 2 years, warn that query performance may degrade and recommend using archived datasets or summarized historical reports for long-term trend analysis.
