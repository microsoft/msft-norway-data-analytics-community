# Fabric notebook source

# METADATA ********************

# META {
# META   "kernel_info": {
# META     "name": "synapse_pyspark"
# META   },
# META   "dependencies": {
# META     "lakehouse": {
# META       "default_lakehouse": "94263de5-8e17-4d9e-9f3f-b8d76bdcfbfc",
# META       "default_lakehouse_name": "lh_c360_dev_wus_silver_01",
# META       "default_lakehouse_workspace_id": "00000000-0000-0000-0000-000000000000",
# META       "known_lakehouses": [
# META         {
# META           "id": "94263de5-8e17-4d9e-9f3f-b8d76bdcfbfc"
# META         }
# META       ]
# META     }
# META   }
# META }

# MARKDOWN ********************

# # 00 - Load sample data into the Silver Lakehouse
#
# Seeds the four Silver tables the rest of the demo builds on:
# `dim_customer`, `dim_site`, `dim_date`, `fact_customer_site_daily`.
#
# ## Setup (upload the CSVs to OneLake, then run)
# 1. Attach this notebook's default lakehouse to **`lh_c360_dev_wus_silver_01`**.
# 2. Upload the repo's `data/silver/*.csv` files into that Lakehouse under
#    **`Files/seed/`** (Lakehouse explorer → Files → New subfolder `seed` → Upload):
#    - `Files/seed/dim_customer.csv`
#    - `Files/seed/dim_site.csv`
#    - `Files/seed/dim_date.csv`
#    - `Files/seed/fact_customer_site_daily.csv`
# 3. Run all cells, then continue with `01-c360-agent-silver-prep-dev`.
#
# The data is synthetic and generic (placeholder `Contoso`); it contains no real
# customer, tenant, or personal data.

# CELL ********************

# Configuration
SILVER   = "lh_c360_dev_wus_silver_01"   # target Silver Lakehouse (Spark database)
SEED_DIR = "Files/seed"                   # OneLake Files path where you uploaded the CSVs

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

from pyspark.sql.types import (
    StructType, StructField, StringType, IntegerType, LongType,
    DoubleType, BooleanType, DateType,
)

schemas = {
    "dim_customer": StructType([
        StructField("customer_key", IntegerType(), False),
        StructField("customer_id", StringType(), False),
        StructField("customer_name", StringType(), True),
        StructField("segment", StringType(), True),
        StructField("sales_region", StringType(), True),
        StructField("is_active_customer", BooleanType(), True),
    ]),
    "dim_site": StructType([
        StructField("site_key", IntegerType(), False),
        StructField("site_id", StringType(), False),
        StructField("customer_key", IntegerType(), False),
        StructField("customer_id", StringType(), True),
        StructField("site_name", StringType(), True),
        StructField("country_code", StringType(), True),
    ]),
    "dim_date": StructType([
        StructField("date_key", IntegerType(), False),
        StructField("date", DateType(), True),
        StructField("year", IntegerType(), True),
        StructField("month", IntegerType(), True),
        StructField("day", IntegerType(), True),
        StructField("is_weekend", BooleanType(), True),
    ]),
    "fact_customer_site_daily": StructType([
        StructField("fact_id", LongType(), False),
        StructField("date_key", IntegerType(), False),
        StructField("site_key", IntegerType(), False),
        StructField("customer_key", IntegerType(), False),
        StructField("alarm_events_count", IntegerType(), True),
        StructField("support_cases_count", IntegerType(), True),
        StructField("false_alarm_count", IntegerType(), True),
        StructField("service_minutes", IntegerType(), True),
        StructField("risk_score", DoubleType(), True),
    ]),
}

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# Read each uploaded CSV from OneLake Files and write it as a Delta table.
for name, schema in schemas.items():
    df = (
        spark.read
        .option("header", True)
        .schema(schema)
        .csv(f"{SEED_DIR}/{name}.csv")
    )
    (
        df.write
        .format("delta")
        .mode("overwrite")
        .option("overwriteSchema", "true")
        .saveAsTable(f"{SILVER}.{name}")
    )
    print(f"Loaded {SILVER}.{name}: {df.count():,} rows")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# Quick verification
for name in schemas:
    print(f"== {name} ==")
    spark.table(f"{SILVER}.{name}").show(3, truncate=False)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }
