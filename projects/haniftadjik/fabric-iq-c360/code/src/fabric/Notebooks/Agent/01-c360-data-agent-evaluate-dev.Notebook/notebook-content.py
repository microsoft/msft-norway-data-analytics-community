# Fabric notebook source

# METADATA ********************

# META {
# META   "kernel_info": {
# META     "name": "synapse_pyspark"
# META   },
# META   "dependencies": {
# META     "lakehouse": {
# META       "default_lakehouse": "9e6eacfe-7220-4f8a-bdcf-2b7870f2f43e",
# META       "default_lakehouse_name": "lh_c360_data_agent_evaluation_result_01",
# META       "default_lakehouse_workspace_id": "0378f760-dd5e-4349-a9ae-f5ddb88a418e",
# META       "known_lakehouses": [
# META         {
# META           "id": "9e6eacfe-7220-4f8a-bdcf-2b7870f2f43e"
# META         }
# META       ]
# META     },
# META     "environment": {
# META       "environmentId": "802d7586-b0fd-a9f7-40cd-3b5dd9326421",
# META       "workspaceId": "00000000-0000-0000-0000-000000000000"
# META     }
# META   }
# META }

# MARKDOWN ********************

# # C360 Data Agent Evaluation
# 
# This notebook evaluates C360 Data Agent performance using the Fabric Data Agent SDK's built-in evaluation capabilities.
# 
# Supports evaluation of:
# - **Without Ontology**: da-c360-no-ontology-dev-wus-001
# - **With Ontology**: da-c360-ontology-dev-wus-001

# MARKDOWN ********************

# ## Install Required SDK
# 
# Install the Fabric Data Agent SDK package.

# CELL ********************

#%pip install -q U fabric-dataagent-sdk

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# MARKDOWN ********************

# ## Import Required Libraries
# 
# Import the Fabric Data Agent management SDK and pandas for data handling.

# CELL ********************

# Cell 1: Imports
from fabric.dataagent.client import FabricDataAgentManagement
from fabric.dataagent.evaluation import evaluate_data_agent, get_evaluation_summary
import pandas as pd

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# MARKDOWN ********************

# ## Setup Agent Name
# 
# Choose which agent to evaluate. Change DATA_AGENT_NAME to test different configurations.

# CELL ********************

# Choose which agent to evaluate:
# - "da-c360-no-ontology-dev-wus-001" for agent without ontology
# - "da-c360-ontology-dev-wus-001" for agent with ontology
DATA_AGENT_NAME = "da-c360-ontology-dev-wus-001"

# Determine table name based on agent type
name_lower = DATA_AGENT_NAME.lower()
if name_lower == "da-c360-ontology-dev-wus-001":
    table_name = "c360_ontology_agent_evaluation_results"
else:
    table_name = "c360_agent_evaluation_results"

print(f"Evaluating: {DATA_AGENT_NAME}")
print(f"Results table: {table_name}")

# Create the results table if it does not exist yet, using the provided schema
create_table_sql = f"""
CREATE TABLE IF NOT EXISTS {table_name} (
    id STRING,
    evaluation_id STRING,
    thread_id STRING,
    run_timestamp TIMESTAMP_NTZ,
    question STRING,
    expected_answer STRING,
    actual_answer STRING,
    execution_time_sec DOUBLE,
    status STRING,
    thread_url STRING,
    evaluation_judgement BOOLEAN,
    evaluation_message STRING,
    evaluation_status STRING,
    evaluation_thread_url STRING,
    data_agent_version STRING,
    data_agent_etag STRING,
    data_agent_last_updated STRING,
    data_agent_configuration STRING,
    data_sources STRING
)
USING DELTA
"""

spark.sql(create_table_sql)


# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# MARKDOWN ********************

# ## Prepare Evaluation Dataset
# 
# Create a dataset of test questions that cover various analytical scenarios:
# - Risk analysis (top risk sites)
# - Performance metrics (false alarm rates)
# - Customer-specific queries (support cases)
# - Regional comparisons

# CELL ********************

# Cell 3: Prepare Evaluation Dataset
eval_dataset = pd.DataFrame({
    "question": [
        "Which sites have the highest average risk scores?",
        "Identify sites with the highest false alarm to total alarm ratio",
        "Show me total alarm events by customer for the last 30 days",
        "What are the trends in alarm events over time?",
        "Which customers had an increase in risk score this month compared to last month?"
    ],
    "expected_answer": [
        "A ranked list of sites with their average risk scores",
        "A ranked list of sites showing false_alarm_count/alarm_events_count ratio",
        "Aggregated alarm counts by customer for April 30 - May 29, 2026",
        "Time series showing alarm events over multiple time periods with trend direction",
        "List of customers with current vs previous month risk score comparison"
    ]
})

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# MARKDOWN ********************

# ## Run Evaluation
# 
# Execute the evaluation using `evaluate_data_agent()`. This function runs each question through the agent and stores results in a Lakehouse table.

# CELL ********************

# Configuration
workspace_name = None  # Use None for current workspace
data_agent_stage = "production"  # or "sandbox"

# Ensure the evaluation dataset has the required 'expected_answer' column.
# The Fabric Data Agent evaluation helper expects this column and will raise
# a KeyError if it is missing. 
if "expected_answer" not in eval_dataset.columns:
    eval_dataset["expected_answer"] = ""

# Evaluate the Data Agent. Returns the unique id for the evaluation run
evaluation_id = evaluate_data_agent(
    eval_dataset,
    DATA_AGENT_NAME,
    workspace_name=workspace_name,
    table_name=table_name,
    data_agent_stage=data_agent_stage,
)

print(f"Unique Id for the current evaluation run: {evaluation_id}")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# MARKDOWN ********************

# ## View Evaluation Summary
# 
# Retrieve high-level summary metrics: total questions, correct/incorrect counts, and accuracy.

# CELL ********************

# Cell 5: View Evaluation Summary
eval_summary_df = get_evaluation_summary(table_name)

print("EVALUATION SUMMARY")
print("=" * 60)
display(eval_summary_df)
print("=" * 60)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# MARKDOWN ********************

# ## View Detailed Results (Optional)
# 
# Get detailed results for each question, including the agent's response and evaluation outcome.

# CELL ********************

# Cell 6: View Detailed Results
from fabric.dataagent.evaluation import get_evaluation_details

# Get detailed results for this evaluation run
eval_details_df = get_evaluation_details(
    evaluation_id,
    table_name,
    get_all_rows=True,  # Set False to see only failed cases
    verbose=True
)

display(eval_details_df)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# MARKDOWN ********************

# ## Compare Ontology Impact (Optional)
# 
# Compare evaluation results between the agent with and without ontology to measure the impact of semantic understanding.

# CELL ********************

# Compare results between ontology-enabled and no-ontology agents
# This cell compares evaluation results if BOTH result tables exist and contain data.

from pyspark.sql.utils import AnalysisException

no_ont_table = "c360_agent_evaluation_results"
ont_table = "c360_ontology_agent_evaluation_results"

print("ONTOLOGY IMPACT COMPARISON")
print("=" * 80)

# 1) Check that both tables exist in the Lakehouse
missing_tables = []
for t in [no_ont_table, ont_table]:
    try:
        spark.table(t).limit(1).collect()
    except AnalysisException:
        missing_tables.append(t)

if missing_tables:
    print("The following evaluation result tables do not exist in the Lakehouse:")
    for t in missing_tables:
        print(f"  - {t}")
    print("\nTo use this comparison, run evaluations for both agents so these tables are created:")
    print("  1. DATA_AGENT_NAME = 'da-c360-no-ontology-dev-wus-001'")
    print("  2. DATA_AGENT_NAME = 'da-c360-ontology-dev-wus-001'")
else:
    try:
        # 2) Load summaries using the SDK helper
        summary_no_ontology = get_evaluation_summary(no_ont_table)
        summary_ontology = get_evaluation_summary(ont_table)

        # 3) Validate that summaries are not None and not empty
        if summary_no_ontology is None or summary_ontology is None:
            print("Cannot compute comparison: one or both evaluation summaries returned None.")
            print("This usually means the tables exist but contain no evaluation rows yet.")
        elif hasattr(summary_no_ontology, "empty") and hasattr(summary_ontology, "empty") and \
             (summary_no_ontology.empty or summary_ontology.empty):
            print("Cannot compute comparison: one or both summary tables are empty.")
            print("Please run evaluations for both agents so results are written.")
        else:
            # 4) Display both summaries and a simple accuracy comparison if available
            print("\nWithout Ontology:")
            display(summary_no_ontology)

            print("\nWith Ontology:")
            display(summary_ontology)

            if "accuracy" in summary_no_ontology.columns and "accuracy" in summary_ontology.columns:
                acc_no_ont = summary_no_ontology["accuracy"].mean()
                acc_ont = summary_ontology["accuracy"].mean()

                if acc_no_ont is not None and acc_no_ont != 0:
                    improvement = ((acc_ont - acc_no_ont) / acc_no_ont) * 100
                    print("\n" + "=" * 80)
                    print("IMPACT ANALYSIS")
                    print("=" * 80)
                    print(f"Accuracy improvement with ontology: {improvement:+.1f}%")
                else:
                    print("\nAccuracy comparison not available (baseline accuracy is zero or missing).")

            print("\nKey Insights (interpretation guidance):")
            print("- Ontology can provide semantic context for business concepts.")
            print("- It may improve understanding of cross-entity relationships.")
            print("- It can enhance accuracy on aggregated KPI / business-level questions.")

    except Exception as e:
        print("Comparison could not be completed due to an unexpected error:")
        print(str(e))
        print("\nIf tables and evaluations are in place but this still fails, you can safely comment out or remove this cell.")


# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }
