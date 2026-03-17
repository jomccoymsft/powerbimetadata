%pip install semantic-link-labs databricks-sdk
# Install the Databricks SDK
%pip install databricks-sdk

import notebookutils
from databricks.sdk import WorkspaceClient
from sempy_labs.tom import connect_semantic_model

# ==========================================
# 1. CONFIGURATION
# ==========================================
# Databricks details //Update with your details
dbr_workspace_url = "https://xxxxxx.azuredatabricks.net"
dbr_catalog = "demodatabricks"
dbr_schema = "bakehouse"
dbr_table = "sales_customers"

# Fabric details //Update with your details
workspace_name = "DBX"
semantic_model_name = "ImportMode"             

# Your fixed Key Vault URL // Update with your details
key_vault_name = "https://xxxxxxxx.vault.azure.net/"
secret_name = "Databricks-Purview-Token"
dbr_token = notebookutils.credentials.getSecret(key_vault_name, secret_name)

# ==========================================
# 2. EXTRACT METADATA FROM DATABRICKS
# ==========================================
print("Connecting to Databricks Unity Catalog...")
w = WorkspaceClient(host=dbr_workspace_url, token=dbr_token)

full_table_name = f"{dbr_catalog}.{dbr_schema}.{dbr_table}"
dbr_columns = w.tables.get(full_table_name).columns

metadata_dict = {}
for col in dbr_columns:
    if col.comment: 
        metadata_dict[col.name] = col.comment

print(f"Extracted {len(metadata_dict)} column descriptions from Databricks.")

# ==========================================
# 3. PUSH METADATA TO FABRIC USING SEMANTIC LINK LABS
# ==========================================
print("Connecting to Fabric Semantic Model...")

# Setting readonly=False is what allows us to save the descriptions to the model.
with connect_semantic_model(dataset=semantic_model_name, workspace=workspace_name, readonly=False) as tom:
    
    # Find the specific table in the Semantic Model
    table = tom.model.Tables.Find(dbr_table)
    
    if table:
        updates_made = 0
        # Iterate through our Databricks dictionary
        for col_name, description in metadata_dict.items():
            column = table.Columns.Find(col_name)
            if column:
                column.Description = description
                updates_made += 1
                print(f"Updated description for: {col_name}")
        
        # When the 'with' block ends, sempy_labs saves the changes automatically
        if updates_made > 0:
            print("Success! Changes are automatically saving to the Fabric Semantic Model...")
        else:
            print("No columns matched to update.")
    else:
        print(f"Table '{dbr_table}' not found in Semantic Model '{semantic_model_name}'.")
