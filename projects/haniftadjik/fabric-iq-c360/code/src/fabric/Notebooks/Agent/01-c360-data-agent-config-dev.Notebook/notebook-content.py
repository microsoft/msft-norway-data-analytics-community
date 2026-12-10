# Fabric notebook source

# METADATA ********************

# META {
# META   "kernel_info": {
# META     "name": "synapse_pyspark"
# META   },
# META   "dependencies": {
# META     "lakehouse": {
# META       "default_lakehouse_name": "",
# META       "default_lakehouse_workspace_id": "",
# META       "known_lakehouses": []
# META     },
# META     "environment": {
# META       "environmentId": "802d7586-b0fd-a9f7-40cd-3b5dd9326421",
# META       "workspaceId": "00000000-0000-0000-0000-000000000000"
# META     }
# META   }
# META }

# MARKDOWN ********************

# # Data Agent SDK Implementation 
# #### Agent: `da-c360-no-ontology-dev-wus-001` & `da-c360-ontology-dev-wus-001`
# 
# This notebook assumes the following:
# 
# - You are using the Fabric Data Agent SDK from Python.  
# - The Gold Lakehouse has already been created.  
# - The Gold Lakehouse contains the C360 Gold tables that will be exposed to the Data Agent.

# MARKDOWN ********************

# ## Imports
# 
# Shared imports used for both Spark and the Fabric Data Agent SDK.

# CELL ********************

# Shared imports for Data Agent + Spark (run once)
from pyspark.sql.functions import col
from pyspark.sql.utils import AnalysisException
from pyspark.sql.types import StructType, StructField, StringType
from azure.identity import DefaultAzureCredential

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# MARKDOWN ********************

# ## Data Agent client
# 
# Import the Fabric Data Agent client and helper functions.

# CELL ********************

from fabric.dataagent.client import (
    FabricDataAgentManagement,
    create_data_agent,
    delete_data_agent,
)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# MARKDOWN ********************

# ## Configuration
# 
# Define names and identifiers for the Lakehouse, Data Agent, Ontology (optional), and semantic model.

# CELL ********************

# Configuration for Data Agent
GOLD_LH = "lh_c360_dev_wus_gold_01"  # Spark database name for the Gold lakehouse
SEMANTIC_MODEL = "sm-c360-ai-dev-wus001"

# Choose which agent to configure:
# - "da-c360-no-ontology-dev-wus-001" for agent without ontology
# - "da-c360-ontology-dev-wus-001" for agent with ontology
DATA_AGENT_NAME = "da-c360-no-ontology-dev-wus-001"

# Ontology configuration (only used if DATA_AGENT_NAME contains "ontology")
ONTOLOGY_NAME = "ont_c360_dev_wus_01"

# Determine if ontology should be enabled based on agent name
USE_ONTOLOGY = "da-c360-ontology-dev-wus-001" in DATA_AGENT_NAME.lower()

# Instruction files are stored under the sample's code/agent-instructions/ and fetched
# at runtime (Fabric git does not sync notebook resource files).
GITHUB_OWNER  = "YOUR-GITHUB-OWNER"
GITHUB_REPO   = "YOUR-COMMUNITY-REPO"
GITHUB_BRANCH = "main"
GITHUB_PATH   = "projects/haniftadjik/fabric-iq-c360/code"
import os
GITHUB_TOKEN  = os.environ.get("GITHUB_TOKEN", "")  # never save tokens in notebook source
INSTRUCTIONS_BASE_URL = (
    f"https://raw.githubusercontent.com/{GITHUB_OWNER}/{GITHUB_REPO}/"
    f"{GITHUB_BRANCH}/{GITHUB_PATH}/agent-instructions"
)


def fetch_instructions(filename):
    """Fetch an instruction markdown file from the repo."""
    import requests
    url = f"{INSTRUCTIONS_BASE_URL}/{filename}"
    headers = {"Authorization": f"token {GITHUB_TOKEN}"} if GITHUB_TOKEN else {}
    resp = requests.get(url, headers=headers, timeout=60)
    resp.raise_for_status()
    return resp.text


print(f"Configuring: {DATA_AGENT_NAME}")
print(f"Ontology enabled: {USE_ONTOLOGY}")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# MARKDOWN ********************

# ## Create the Data Agent
# 
# Create the Data Agent (or retrieve if it already exists) and apply the instruction set.

# CELL ********************

# create the agent and apply agent instructions
data_agent = create_data_agent(DATA_AGENT_NAME)
# Load instructions based on ontology setting
instructions_file = (
    "agent_instructions_c360_ontology.md"
    if USE_ONTOLOGY
    else "agent_instructions_c360.md"
)

# Fetch instructions from the repo
instructions = fetch_instructions(instructions_file)

# Apply instructions to agent
data_agent.update_configuration(
    instructions=instructions.strip(),
)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# MARKDOWN ********************

# ## Ontology data source (conditional)

# CELL ********************

# Conditionally add ontology based on agent name
if USE_ONTOLOGY:
    data_agent.add_datasource(ONTOLOGY_NAME)
    print(f"✓ Ontology '{ONTOLOGY_NAME}' added successfully")
else:
    print("Ontology not enabled for this agent")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# MARKDOWN ********************

# ## Semantic model data source
# 
# Attach the Customer 360 semantic model and select the core tables to expose to the agent.

# CELL ********************

# add semantic model as datasource
sm_data_source = data_agent.add_datasource(SEMANTIC_MODEL)
# select models
sm_table_paths = [
    ("fact_customer_site_daily_gold",),
    ("dim_customer_gold",),
    ("dim_site_gold",),
    ("dim_date_gold",)
]

for path in sm_table_paths:
    sm_data_source.select(*path)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# MARKDOWN ********************

# ## Gold Lakehouse data source
# 
# Attach the Gold Lakehouse and select the fact, dimension, and KPI tables that the agent can query.

# CELL ********************

# Add lakehouse datasource
lh_data_source = data_agent.add_datasource(GOLD_LH)
# select tables
paths = [
    ("Schemas", "dbo", "Tables", "fact_customer_site_daily_gold"),
    ("Schemas", "dbo", "Tables", "dim_customer_gold"),
    ("Schemas", "dbo", "Tables", "dim_site_gold"),
    ("Schemas", "dbo", "Tables", "dim_date_gold"),
    ("Schemas", "dbo", "Tables", "customer_daily_kpi_gold"),
    ("Schemas", "dbo", "Tables", "region_daily_kpi_gold")
]

for path in paths:
    lh_data_source.select(*path)  # Unpack each path

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# MARKDOWN ********************

# ## Summary: Lakehouse configuration
# 
# At this stage of the notebook, the data agent has been wired up to the Customer 360 Gold Lakehouse:
# 
# - The **Customer 360 semantic model** is added as a data source with its core tables.
# - The **Gold Lakehouse** is added as a data source with fact, dimension, and KPI tables.
# - A **business description** of the lakehouse is provided for the agent.
# - **Detailed usage instructions** (table choice, joins, metrics, data quality) are configured for the agent.
# 
# These steps ensure the agent understands both the structure and intended use of the C360 Gold layer.

# MARKDOWN ********************

# ## Gold Lakehouse description
# 
# Provide a concise, business-friendly description so the agent understands the purpose, grain, and typical use cases of this lakehouse.

# CELL ********************

datasource_description = fetch_instructions("lh_gold_data_source_description.md")

lh_data_source.update_configuration(
    user_description=datasource_description.strip()
)
# Apply data source instructions
datasource_instructions = fetch_instructions("lh_gold_data_source_instruction.md")

lh_data_source.update_configuration(
    instructions=datasource_instructions.strip()
)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# MARKDOWN ********************

# ### Example queries for lakehouse
# Add Few-Shot Examples for Lakehouse Data Source
# 
# Few-shot examples teach the data agent **by example** how to translate natural language questions into correct SQL queries.
# 
# #### Benefits:
# 
# **1. Query Pattern Learning**
# The agent sees "Show me top 10 highest risk sites" → learns to use `TOP 10`, `ORDER BY risk_score DESC`, and join to dimensions for names.
# 
# **2. Table Selection Guidance**
# Examples show when to use `fact_customer_site_daily_gold` (detail) vs. `customer_daily_kpi_gold` (aggregated) vs. `region_daily_kpi_gold` (regional rollup).
# 
# **3. Correct JOIN Patterns**
# Agent learns to always join fact to dimensions on surrogate keys (`customer_key`, `site_key`) and include readable names (`customer_name`, `site_name`).
# 
# **4. Date Filtering Best Practices**
# Examples demonstrate filtering on `year`, `month`, `day` components instead of calculated date expressions (better for partition pruning).
# 
# **5. Reduces Hallucination**
# Agent is less likely to make up table names, column names, or use incorrect syntax because it has working examples to reference.
# 
# **6. Faster, Better Responses**
# With concrete examples, the agent generates accurate queries faster instead of guessing or trial-and-error.
# 
# ---
# 
# #### Without Few-Shots:
# Agent might write: `SELECT * FROM customers WHERE date = 'today'`
# 
# #### With Few-Shots:
# Agent writes: `SELECT customer_name, risk_score FROM fact_customer_site_daily_gold f JOIN dim_customer_gold c ON f.customer_key = c.customer_key WHERE year = 2026 AND month = 5 AND day = 29` 
# 
# ---
# 
# **Think of it as showing the agent "solved homework problems" so it can apply the same patterns to new questions.**


# CELL ********************

# ============================================================================
# Remove duplicate few-shots properly
# ============================================================================

fewshots_df = lh_data_source.get_fewshots()
print(f"Found {len(fewshots_df)} few-shots. Removing duplicates (those with [1], [2] suffixes)...")

# Remove only the duplicates (keep the original 5)
duplicates = fewshots_df[fewshots_df['Question'].str.contains(r'\[\d+\]', regex=True)]

for question in duplicates['Question'].tolist():
    lh_data_source.remove_fewshot(question)
    print(f"  Removed: {question}")

# Verify cleanup
remaining_df = lh_data_source.get_fewshots()
print(f"\n✅ Cleanup complete! Remaining few-shots: {len(remaining_df)}")
print("\nFinal few-shot questions:")
for q in remaining_df['Question'].tolist():
    print(f"  - {q}")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

# ============================================================================
# add fresh examples (only if cleared successfully)
# ============================================================================

if len(remaining_df) == 0:
    # Example 1
    lh_data_source.add_fewshots({
        "Show me the top 10 highest risk sites today": """SELECT TOP 10
        c.customer_name,
        s.site_name,
        f.risk_score,
        f.risk_band
    FROM [dbo].[fact_customer_site_daily_gold] f
    JOIN [dbo].[dim_customer_gold] c ON f.customer_key = c.customer_key
    JOIN [dbo].[dim_site_gold] s ON f.site_key = s.site_key
    WHERE f.year = 2026 AND f.month = 5 AND f.day = 29
    ORDER BY f.risk_score DESC;"""
    })
    
    # Example 2
    lh_data_source.add_fewshots({
        "Which customers have the worst false alarm rates this month?": """SELECT TOP 10
        customer_name,
        sales_region,
        AVG(false_alarm_rate) AS avg_false_alarm_rate
    FROM [dbo].[customer_daily_kpi_gold]
    WHERE year = 2026 AND month = 5
    GROUP BY customer_name, sales_region
    ORDER BY avg_false_alarm_rate DESC;"""
    })
    
    # Example 3
    lh_data_source.add_fewshots({
        "Which sites in Customer 025 had the highest support cases yesterday?": """SELECT 
        s.site_name,
        f.support_cases_count,
        f.risk_score
    FROM [dbo].[fact_customer_site_daily_gold] f
    JOIN [dbo].[dim_site_gold] s ON f.site_key = s.site_key
    WHERE f.customer_id = '025'
      AND f.year = 2026 AND f.month = 5 AND f.day = 28
    ORDER BY f.support_cases_count DESC;"""
    })
    
    # Example 4
    lh_data_source.add_fewshots({
        "Show me the monthly trend for Customer 018 over the last 3 months": """SELECT 
        year,
        month,
        SUM(alarm_events_count) AS total_alarms
    FROM [dbo].[customer_daily_kpi_gold]
    WHERE customer_id = '018'
      AND year = 2026 AND month IN (3, 4, 5)
    GROUP BY year, month
    ORDER BY year, month;"""
    })
    
    # Example 5
    lh_data_source.add_fewshots({
        "Compare regional performance for May 2026": """SELECT 
        sales_region,
        SUM(alarm_events_count) AS total_alarms,
        AVG(avg_risk_score) AS avg_risk
    FROM [dbo].[region_daily_kpi_gold]
    WHERE year = 2026 AND month = 5
    GROUP BY sales_region
    ORDER BY avg_risk DESC;"""
    })
    
    print("\n✅ Added 5 fresh few-shot examples!")
    
    # Final verification
    final_count = len(lh_data_source.get_fewshots())
    print(f"Total few-shots now: {final_count}")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# MARKDOWN ********************

# ## Publish
# Publish the agent and make it available in M365.

# CELL ********************

agent_description = (
    "Customer 360 operational analytics assistant for Contoso. "
    "Answers questions about risk trends, false alarm rates, support case volumes, "
    "and service efficiency across customers, sites, and regions. "
    "Queries Gold lakehouse and semantic model to provide insights on alarm patterns, "
    "identify high-risk locations, and track operational KPIs."
)

data_agent.publish(description=agent_description, to_m365=True)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }
