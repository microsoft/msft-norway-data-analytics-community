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
# META           "id": "94263de5-8e17-4d9e-9f3f-b8d76bdcfbfc"
# META         },
# META         {
# META           "id": "7c9ab4dd-8ca9-447c-a41d-928dcc93c5a7"
# META         }
# META       ]
# META     }
# META   }
# META }

# MARKDOWN ********************

# # Prepare Gold Lakehouse metadata for Data Agent
# 
# Minimal steps:
# 
# 1. List existing tables.
# 2. Apply table descriptions.
# 3. (Optional) Verify metadata.
# 
# Run cells from top to bottom.

# CELL ********************

# Imports
from pyspark.sql.functions import col
from pyspark.sql.utils import AnalysisException
from pyspark.sql.functions import col
from pyspark.sql.types import StructType, StructField, StringType

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# Switch to Gold Lakehouse context
# This sets the database context without restarting the Spark session
# spark.sql("USE ws_fabric_iq_contoso_dev_wus_001.lh_c360_dev_wus_gold_01")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# MARKDOWN ********************

# ## Apply descriptions to Lakehouse tables
# 
# Run the next cell to set:
# 
# - Table-level comments (COMMENT ON TABLE)
# - Column-level descriptions stored as table properties `coldesc.<column_name>`
# 
# Uses Spark SQL only.

# CELL ********************

# Step 2 – Define table and column descriptions for GOLD tables

metadata_spec = [
    {
        "name": "dim_customer_gold",
        "description": "Customer master dimension for Contoso country-level business entities used in Customer 360 analysis (Gold layer - refined and business-ready).",
        "columns": [
            {"name": "customer_key", "description": "Surrogate integer key for the customer dimension; used for joins with fact tables."},
            {"name": "customer_id", "description": "Stable business identifier for the customer entity (human-readable ID)."},
            {"name": "customer_name", "description": "Display name of the customer business entity."},
            {"name": "segment", "description": "Customer segment classification used for commercial and operational grouping."},
            {"name": "sales_region", "description": "Sales region associated with the customer (for regional rollups and comparisons)."},
            {"name": "is_active_customer", "description": "Boolean flag indicating whether the customer is currently active."},
        ],
    },
    {
        "name": "dim_site_gold",
        "description": "Operational site dimension representing physical or logical customer sites where alarms and service operations occur (Gold layer - refined and business-ready).",
        "columns": [
            {"name": "site_key", "description": "Surrogate integer key for the site dimension; used for joins with fact tables."},
            {"name": "site_id", "description": "Stable business identifier for the site (human-readable ID)."},
            {"name": "customer_key", "description": "Surrogate key linking the site to its owning customer in dim_customer_gold."},
            {"name": "customer_id", "description": "Business customer identifier carried on site records for easier traceability."},
            {"name": "site_name", "description": "Display name of the operational site."},
            {"name": "country_code", "description": "ISO-like country code for the site location (for geo filtering and rollups)."},
        ],
    },
    {
        "name": "dim_date_gold",
        "description": "Calendar date dimension for daily grain analysis and time-based slicing (Gold layer - refined and business-ready).",
        "columns": [
            {"name": "date_key", "description": "Surrogate integer date key in YYYYMMDD format used for joins with fact tables."},
            {"name": "date", "description": "Actual calendar date value."},
            {"name": "year", "description": "Calendar year component of the date."},
            {"name": "month", "description": "Calendar month number (1-12)."},
            {"name": "day", "description": "Calendar day of month (1-31)."},
            {"name": "is_weekend", "description": "Boolean flag indicating whether the date falls on a weekend."},
        ],
    },
    {
        "name": "fact_customer_site_daily_gold",
        "description": "Daily fact table at customer-site-date grain capturing alarm activity, support demand, service effort, and computed risk (Gold layer - refined and business-ready).",
        "columns": [
            {"name": "fact_id", "description": "Unique identifier for the fact record."},
            {"name": "date_key", "description": "Foreign key to dim_date_gold; identifies the business date of the metrics."},
            {"name": "site_key", "description": "Foreign key to dim_site_gold; identifies the site for the metrics."},
            {"name": "customer_key", "description": "Foreign key to dim_customer_gold; identifies the customer for the metrics."},
            {"name": "alarm_events_count", "description": "Number of alarm-trigger events recorded for the customer site on the date."},
            {"name": "support_cases_count", "description": "Number of support cases opened/handled for the customer site on the date."},
            {"name": "false_alarm_count", "description": "Number of alarm events classified as false alarms on the date."},
            {"name": "service_minutes", "description": "Total service effort minutes spent for the customer site on the date."},
            {"name": "risk_score", "description": "Composite risk indicator (0-1 scale) summarizing operational risk for the customer site on the date."},
        ],
    },
    {
        "name": "customer_daily_kpi_gold",
        "description": "Aggregated daily KPIs rolled up to customer level, providing customer-centric operational and risk metrics (Gold layer - business-ready analytics).",
        "columns": [
            {"name": "customer_key", "description": "Foreign key to dim_customer_gold; identifies the customer for the metrics."},
            {"name": "date_key", "description": "Foreign key to dim_date_gold; identifies the business date of the metrics."},
            {"name": "total_alarm_events", "description": "Total number of alarm events across all customer sites for the date."},
            {"name": "total_support_cases", "description": "Total number of support cases across all customer sites for the date."},
            {"name": "total_false_alarms", "description": "Total number of false alarms across all customer sites for the date."},
            {"name": "total_service_minutes", "description": "Total service effort minutes across all customer sites for the date."},
            {"name": "avg_risk_score", "description": "Average risk score across all customer sites for the date."},
            {"name": "active_sites_count", "description": "Number of active sites for the customer on the date."},
        ],
    },
    {
        "name": "region_daily_kpi_gold",
        "description": "Aggregated daily KPIs rolled up to regional level, providing regional operational and risk metrics (Gold layer - business-ready analytics).",
        "columns": [
            {"name": "sales_region", "description": "Sales region identifier for the aggregated metrics."},
            {"name": "date_key", "description": "Foreign key to dim_date_gold; identifies the business date of the metrics."},
            {"name": "total_alarm_events", "description": "Total number of alarm events across all customers and sites in the region for the date."},
            {"name": "total_support_cases", "description": "Total number of support cases across all customers and sites in the region for the date."},
            {"name": "total_false_alarms", "description": "Total number of false alarms across all customers and sites in the region for the date."},
            {"name": "total_service_minutes", "description": "Total service effort minutes across all customers and sites in the region for the date."},
            {"name": "avg_risk_score", "description": "Average risk score across all customers and sites in the region for the date."},
            {"name": "active_customers_count", "description": "Number of active customers in the region on the date."},
            {"name": "active_sites_count", "description": "Number of active sites in the region on the date."},
        ],
    },
]

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# Step 3 – Apply table + column descriptions

applied_tables = []
skipped_tables = []

for tbl in metadata_spec:
    table_name = tbl["name"]
    table_comment = tbl["description"]

    # Verify table exists
    try:
        spark.read.table(table_name).limit(1)
    except AnalysisException as e:
        skipped_tables.append((table_name, f"Table not found or unreadable: {str(e)[:200]}"))
        continue

    # Apply table comment
    escaped_table_comment = table_comment.replace("'", "''")
    spark.sql(f"COMMENT ON TABLE {table_name} IS '{escaped_table_comment}'")
    applied_tables.append(table_name)

    # Apply column descriptions as table properties: coldesc.<col_name> = '<desc>'
    props = []
    for col_desc in tbl.get("columns", []):
        key = f"coldesc.{col_desc['name']}"
        val = col_desc["description"].replace("'", "''")
        props.append(f"'{key}'='{val}'")

    if props:
        props_str = ",".join(props)
        spark.sql(f"ALTER TABLE {table_name} SET TBLPROPERTIES ({props_str})")

for t in applied_tables:
    print(f"  - {t}")

if skipped_tables:
    print("\nSkipped tables:")
    for name, reason in skipped_tables:
        print(f"  - {name}: {reason}")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# MARKDOWN ********************

# ## Verify table and column descriptions

# CELL ********************

# Use metadata_spec defined earlier
tables_to_check = [t["name"] for t in metadata_spec]

table_rows = []
column_rows = []

for tbl in tables_to_check:
    # Get table-level comment from DESCRIBE EXTENDED (Comment field)
    try:
        desc_df = spark.sql(f"DESCRIBE EXTENDED {tbl}")
        comment_row = (
            desc_df.filter(col("col_name") == "Comment")
            .select("data_type")
            .limit(1)
        )
        # Use count() first to avoid collecting empty DF
        comment = (
            comment_row.collect()[0]["data_type"]
            if comment_row.count() > 0
            else "(no comment set)"
        )
        table_rows.append((tbl, comment))
    except Exception as e:
        table_rows.append((tbl, f"ERROR reading table comment: {e}"))
        # If DESCRIBE EXTENDED fails, skip column properties as well
        continue

    # Column descriptions live as table properties: coldesc.<column_name>
    try:
        props_df = spark.sql(f"SHOW TBLPROPERTIES {tbl}")
        coldesc_df = (
            props_df.filter(col("key").startswith("coldesc."))
            .select("key", "value")
        )
        for row in coldesc_df.collect():
            col_name = row["key"].replace("coldesc.", "", 1)
            column_rows.append((tbl, col_name, row["value"]))
    except Exception as e:
        column_rows.append((tbl, "(error)", f"ERROR reading column properties: {e}"))

# Build DataFrame for table comments
table_schema = StructType(
    [
        StructField("table_name", StringType(), True),
        StructField("table_comment", StringType(), True),
    ]
)
table_comments_df = spark.createDataFrame(table_rows, schema=table_schema)

# Build DataFrame for column descriptions
column_schema = StructType(
    [
        StructField("table_name", StringType(), True),
        StructField("column_name", StringType(), True),
        StructField("column_description", StringType(), True),
    ]
)
column_descriptions_df = spark.createDataFrame(column_rows, schema=column_schema)



# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

print("=== Table descriptions (from DESCRIBE EXTENDED.Comment) ===")
display(table_comments_df.orderBy("table_name"))

print("\n=== Column descriptions (from TBLPROPERTIES coldesc.*) ===")
display(column_descriptions_df.orderBy("table_name", "column_name"))

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }
