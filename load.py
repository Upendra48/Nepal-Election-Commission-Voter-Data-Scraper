"""
Responsible for persisting the scraped voter data
as CSV files inside the voters-list directory.
"""

import os
import pandas as pd

OUTPUT_DIR = os.path.join(os.getcwd(), "voters-list")


def export_to_csv(filename, columns, data):
    """
    Creates a DataFrame from the given rows and column headers,
    then writes it out as a CSV to the output directory.
    """
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    df = pd.DataFrame(data, columns=columns)
    output_path = os.path.join(OUTPUT_DIR, f"{filename}.csv")
    df.to_csv(output_path, index=False)
    print(f"Saved: {output_path}")
