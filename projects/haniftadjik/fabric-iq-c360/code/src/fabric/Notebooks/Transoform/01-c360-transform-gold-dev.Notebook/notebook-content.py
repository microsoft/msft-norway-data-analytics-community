# Fabric notebook source

# METADATA ********************

# META {
# META   "kernel_info": {
# META     "name": "synapse_pyspark"
# META   },
# META   "dependencies": {
# META     "lakehouse": {
# META       "default_lakehouse": "7c9ab4dd-8ca9-447c-a41d-928dcc93c5a7",
# META       "default_lakehouse_name": "lh_c360_dev_wus_gold_01",
# META       "default_lakehouse_workspace_id": "0378f760-dd5e-4349-a9ae-f5ddb88a418e",
# META       "known_lakehouses": [
# META         {
# META           "id": "7c9ab4dd-8ca9-447c-a41d-928dcc93c5a7"
# META         },
# META         {
# META           "id": "94263de5-8e17-4d9e-9f3f-b8d76bdcfbfc"
# META         }
# META       ]
# META     }
# META   }
# META }

# MARKDOWN ********************

# # C360 Silver to Gold (Light PySpark Transformation)
# 
# This notebook does a simple Silver-to-Gold transformation for the Contoso demo:
# - reads Silver tables
# - creates one detailed Gold table with light business metrics
# - creates two Gold aggregate tables (customer daily, region daily)
# - writes outputs as Delta tables for semantic model and data agent usage

# CELL ********************

from pyspark.sql import functions as F

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# MARKDOWN ********************

# ## 1) Configure source and target tables
# Set Silver source tables and Gold output tables.

# CELL ********************

silver_db = "silver"
gold_db = "gold"

t_dim_customer = f"{silver_db}.dim_customer"
t_dim_site = f"{silver_db}.dim_site"
t_dim_date = f"{silver_db}.dim_date"
t_fact = f"{silver_db}.fact_customer_site_daily"

t_gold_detail = f"{gold_db}.fact_customer_site_daily_gold"
t_gold_customer_daily = f"{gold_db}.customer_daily_kpi_gold"
t_gold_region_daily = f"{gold_db}.region_daily_kpi_gold"

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# MARKDOWN ********************

# ## 2) Load Silver tables
# Read Silver tables into DataFrames.

# CELL ********************

# Load Silver tables from the actual Lakehouse database name
# The Silver Lakehouse is `lh_c360_dev_wus_silver_01`, not `silver`

dim_customer = spark.table("lh_c360_dev_wus_silver_01.dim_customer")
dim_site     = spark.table("lh_c360_dev_wus_silver_01.dim_site")
dim_date     = spark.table("lh_c360_dev_wus_silver_01.dim_date")
fact         = spark.table("lh_c360_dev_wus_silver_01.fact_customer_site_daily")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# MARKDOWN ********************

# ## 3) Build Gold detail table
# Join dimensions to fact and add light derived metrics.

# CELL ********************

gold_detail = (
    fact.alias("f")
    .join(
        dim_customer.select(
            "customer_key", "customer_id", "customer_name", "segment", "sales_region", "is_active_customer"
        ).alias("c"),
        on="customer_key",
        how="left"
    )
    .join(
        dim_site.select(
            "site_key", "site_id", "site_name", "country_code"
        ).alias("s"),
        on="site_key",
        how="left"
    )
    .join(
        dim_date.select(
            "date_key", "date", "year", "month", "day", "is_weekend"
        ).alias("d"),
        on="date_key",
        how="left"
    )
    .withColumn(
        "false_alarm_rate",
        F.when(F.col("alarm_events_count") > 0, F.col("false_alarm_count") / F.col("alarm_events_count")).otherwise(F.lit(0.0))
    )
    .withColumn(
        "support_case_rate",
        F.when(F.col("alarm_events_count") > 0, F.col("support_cases_count") / F.col("alarm_events_count")).otherwise(F.lit(0.0))
    )
    .withColumn("service_hours", F.round(F.col("service_minutes") / F.lit(60.0), 2))
    .withColumn(
        "risk_band",
        F.when(F.col("risk_score") >= 0.80, F.lit("Critical"))
         .when(F.col("risk_score") >= 0.60, F.lit("High"))
         .when(F.col("risk_score") >= 0.40, F.lit("Medium"))
         .otherwise(F.lit("Low"))
    )
)

gold_detail.show(10, truncate=False)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# Check for rows with nulls in the Gold detail DataFrame and exclude them
# 1) Show count of nulls per column
null_stats = (
    gold_detail
    .select([
        F.sum(F.col(c).isNull().cast("int")).alias(c)
        for c in gold_detail.columns
    ])
)
print("Null counts per column in gold_detail:")
display(null_stats)

# 2) Drop rows that contain any nulls in gold_detail
rows_before = gold_detail.count()
gold_detail = gold_detail.dropna()
rows_after = gold_detail.count()

print(f"Rows before dropping nulls: {rows_before}")
print(f"Rows after dropping nulls:  {rows_after}")
print("Rows with any null values have been removed from gold_detail.")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# MARKDOWN ********************

# ## 4) Build customer daily Gold aggregate
# Aggregate KPI metrics to customer-day level.

# CELL ********************

customer_daily_kpi = (
    gold_detail
    .groupBy(
        "date_key",
        "date",
        "year",
        "month",
        "customer_key",
        "customer_id",
        "customer_name",
        "segment",
        "sales_region"
    )
    .agg(
        F.sum("alarm_events_count").alias("alarm_events_count"),
        F.sum("support_cases_count").alias("support_cases_count"),
        F.sum("false_alarm_count").alias("false_alarm_count"),
        F.sum("service_minutes").alias("service_minutes"),
        F.avg("risk_score").alias("avg_risk_score"),
        F.countDistinct("site_key").alias("active_sites")
    )
    .withColumn(
        "false_alarm_rate",
        F.when(F.col("alarm_events_count") > 0,
               F.col("false_alarm_count") / F.col("alarm_events_count")
        ).otherwise(F.lit(0.0))
    )
    .withColumn("service_hours", F.round(F.col("service_minutes") / F.lit(60.0), 2))
)

customer_daily_kpi.show(10, truncate=False)


# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# MARKDOWN ********************

# ## 5) Build region daily Gold aggregate
# Aggregate KPI metrics to region-day level.

# CELL ********************

region_daily_kpi = (
    gold_detail
    .groupBy("date_key", "date", "year", "month", "sales_region")
    .agg(
        F.sum("alarm_events_count").alias("alarm_events_count"),
        F.sum("support_cases_count").alias("support_cases_count"),
        F.sum("false_alarm_count").alias("false_alarm_count"),
        F.sum("service_minutes").alias("service_minutes"),
        F.avg("risk_score").alias("avg_risk_score"),
        F.countDistinct("customer_key").alias("customers"),
        F.countDistinct("site_key").alias("sites")
    )
    .withColumn(
        "false_alarm_rate",
        F.when(F.col("alarm_events_count") > 0, F.col("false_alarm_count") / F.col("alarm_events_count")).otherwise(F.lit(0.0))
    )
    .withColumn("service_hours", F.round(F.col("service_minutes") / F.lit(60.0), 2))
)

region_daily_kpi.show(10, truncate=False)


# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# MARKDOWN ********************

# ## 6) Write Gold tables
# Save detail and aggregate outputs as Delta Gold tables.

# CELL ********************

# Write Gold tables to the actual Gold lakehouse database
# Use `lh_c360_dev_wus_gold_01` instead of the non-existent `gold` schema

(
    gold_detail
    .write
    .format("delta")
    .mode("overwrite")
    .option("overwriteSchema", "true")
    .saveAsTable("lh_c360_dev_wus_gold_01.fact_customer_site_daily_gold")
)

(
    customer_daily_kpi
    .write
    .format("delta")
    .mode("overwrite")
    .option("overwriteSchema", "true")
    .saveAsTable("lh_c360_dev_wus_gold_01.customer_daily_kpi_gold")
)

(
    region_daily_kpi
    .write
    .format("delta")
    .mode("overwrite")
    .option("overwriteSchema", "true")
    .saveAsTable("lh_c360_dev_wus_gold_01.region_daily_kpi_gold")
)

print("Gold tables written successfully.")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# Cell: build Gold dimensions
# Use Silver lakehouse actual name `lh_c360_dev_wus_silver_01` instead of `silver`

from pyspark.sql.utils import AnalysisException

try:
    dim_customer_gold = (
        spark.table("lh_c360_dev_wus_silver_01.dim_customer")
        .select("customer_key","customer_id","customer_name","segment","sales_region","is_active_customer")
        .dropDuplicates(["customer_key"])
    )

    dim_site_gold = (
        spark.table("lh_c360_dev_wus_silver_01.dim_site")
        .select("site_key","site_id","customer_key","customer_id","site_name","country_code")
        .dropDuplicates(["site_key"])
    )

    dim_date_gold = (
        spark.table("lh_c360_dev_wus_silver_01.dim_date")
        .select("date_key","date","year","month","day","is_weekend")
        .dropDuplicates(["date_key"])
    )

    print("Gold dimensions built successfully.")

except AnalysisException as e:
    print(f"Error building Gold dimensions: {e}")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# Cell: write Gold tables
# Use actual Gold Lakehouse name `lh_c360_dev_wus_gold_01` instead of non-existent `gold` schema

(
    dim_customer_gold
    .write
    .format("delta")
    .mode("overwrite")
    .option("overwriteSchema","true")
    .saveAsTable("lh_c360_dev_wus_gold_01.dim_customer_gold")
)

(
    dim_site_gold
    .write
    .format("delta")
    .mode("overwrite")
    .option("overwriteSchema","true")
    .saveAsTable("lh_c360_dev_wus_gold_01.dim_site_gold")
)

(
    dim_date_gold
    .write
    .format("delta")
    .mode("overwrite")
    .option("overwriteSchema","true")
    .saveAsTable("lh_c360_dev_wus_gold_01.dim_date_gold")
)


# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# MARKDOWN ********************

# Silver to gold:
# 1. Keep a Gold star schema as the primary model for the data agent.
# 2. Add aggregated tables as optional helper marts, not replacements.
# 
# What happens if you use only aggregates:
# 1. You lose row-level context and explainability.
# 2. Agent can answer “what happened overall” but struggles with “why/which site/customer drove it.”
# 3. Less flexibility for follow-up questions.
# 
# Best pattern for your case:
# 1. Gold core star:
# - `fact_customer_site_daily_gold` (daily grain)
# - `dim_customer_gold`
# - `dim_site_gold`
# - `dim_date_gold`
# 
# 2. Gold marts (optional):
# - `customer_daily_kpi_gold`
# - `region_daily_kpi_gold`
# 
# How to use with Data Agent:
# 1. Register both star + marts.
# 2. In instructions, tell agent:
# - Use marts for quick trend summaries.
# - Use star fact + dims for drill-down, attribution, and root-cause.
# 3. Keep relationships centered on the star (date_key, customer_key, site_key).
# 
# So no, “no more stars” is not better here. For an agent, star schema plus selective aggregates gives the best balance of context and speed.

