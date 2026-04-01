import pandas as pd
import datetime
import os

def load_excel(filepath, base_temp_dir):
    df = pd.read_excel(filepath)

    if df.empty:
        raise ValueError("Excel file is empty")

    tc_col = next((col for col in df.columns if col.lower() in ['tc#', 'tc_id', 'id', 'testcaseid']), None)
    desc_col = next((col for col in df.columns if 'description' in str(col).lower()), None)
    story_id_col = next((col for col in df.columns if 'story id' in str(col).lower()), None)

    if story_id_col:
        ID = str(df[story_id_col].dropna().iloc[0])
    else:
        ID = "Jira_ID"

    if not tc_col or not desc_col:
        if len(df.columns) >= 2:
            tc_col = df.columns[0]
            desc_col = df.columns[1]
        else:
            raise ValueError("Could not identify TC# and Description columns.")

    raw_dict = df[[tc_col, desc_col]].dropna().to_dict('records')
    test_cases = [{'TC#': str(row[tc_col]), 'Description': str(row[desc_col])} for row in raw_dict]

    session_id = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    temp_dir = os.path.join(base_temp_dir, f"TestResults-{ID}_{session_id}")
    os.makedirs(temp_dir, exist_ok=True)

    return test_cases, ID, temp_dir
