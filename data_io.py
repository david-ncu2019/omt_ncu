import pandas as pd
import numpy as np
from datetime import datetime
import os

def load_timeseries(config: dict) -> tuple:
    """
    Load the 1D timeseries data from CSV or Excel based on config.

    Args:
        config (dict): Parsed configuration dictionary.

    Returns:
        tuple: (dates, displacements)
            dates (list of datetime): List of parsed datetime objects.
            displacements (np.ndarray): 1D array of displacements in meters.
    """
    file_path = config['data']['file_path']
    date_col = config['data']['date_column']
    target_col = config['data']['target_column']
    unit = config['data']['unit']

    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Data file not found: {file_path}")

    if file_path.endswith('.csv'):
        df = pd.read_csv(file_path)
    elif file_path.endswith(('.xls', '.xlsx')):
        df = pd.read_excel(file_path)
    else:
        raise ValueError("Unsupported file format. Must be .csv or .xls/.xlsx")

    if date_col not in df.columns:
        raise KeyError(f"Date column '{date_col}' not found in data.")
    if target_col not in df.columns:
        raise KeyError(f"Target column '{target_col}' not found in data.")

    # Parse dates
    # Handle YYYYMMDD strings or YYYY-MM-DD formats natively
    df[date_col] = pd.to_datetime(df[date_col].astype(str), format='mixed', errors='coerce')
    
    # Drop rows with NaNs in dates or targets
    df = df.dropna(subset=[date_col, target_col]).sort_values(by=date_col)

    dates = [d.to_pydatetime() for d in df[date_col]]
    displacements = df[target_col].values.astype(np.float64)

    # Convert to meters internally
    if unit == 'mm':
        displacements *= 0.001

    # Reference the timeseries to the first date (displacements[0] = 0)
    displacements -= displacements[0]

    return dates, displacements

def write_report(report_lines: list, output_path: str):
    """
    Write the Markdown summary report.

    Args:
        report_lines (list of str): Lines to write to the report.
        output_path (str): File path for the output markdown report.
    """
    with open(output_path, "w") as f:
        f.write("\n".join(report_lines) + "\n")
