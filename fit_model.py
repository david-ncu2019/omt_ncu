import os
import argparse
import pandas as pd
import numpy as np

from data_io import load_timeseries
from model_fit import estimate_time_func

def main():
    parser = argparse.ArgumentParser(
        description="Fit a specific deformation model to a 1D timeseries and output the result.",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    # Input/Output
    parser.add_argument("input_file", help="Input CSV or Excel file")
    parser.add_argument("-o", "--output", dest="outfile", help="Output file name (default: input_modeled.csv)")
    
    # Data columns (optional overrides)
    parser.add_argument("--date-col", dest="date_column", help="Date column name in input file")
    parser.add_argument("--target-col", dest="target_column", help="Target displacement column name in input file")
    parser.add_argument("--unit", choices=['m', 'mm'], default='mm', help="Unit of target column (default: mm)")

    # Model parameters (CLI style like MintPy)
    parser.add_argument("--poly", type=int, default=1, help="Polynomial degree (0=offset, 1=velocity, 2=accel) (default: 1)")
    parser.add_argument("--period", type=float, nargs="*", default=[], help="Periodic components in years (e.g., 1.0 0.5)")
    parser.add_argument("--step", dest="stepDate", nargs="*", default=[], help="Step dates in YYYYMMDD")
    parser.add_argument("--polyline", nargs="*", default=[], help="Polyline break dates in YYYYMMDD")
    
    # Complex models
    parser.add_argument("--exp", nargs=2, action="append", metavar=("DATE", "TAU"), help="Exponential: onset (YYYYMMDD) and tau (days)")
    parser.add_argument("--log", nargs=2, action="append", metavar=("DATE", "TAU"), help="Logarithmic: onset (YYYYMMDD) and tau (days)")

    args = parser.parse_args()

    # 1. Prepare configuration object for data_io
    config = {
        'data': {
            'file_path': args.input_file,
            'date_column': args.date_column,
            'target_column': args.target_column,
            'unit': args.unit
        }
    }

    # Auto-detect columns if not explicitly provided
    print(f"Loading data from {args.input_file}...")
    try:
        if args.input_file.endswith('.csv'):
            df_in = pd.read_csv(args.input_file)
        elif args.input_file.endswith(('.xls', '.xlsx')):
            df_in = pd.read_excel(args.input_file)
        else:
            raise ValueError("Unsupported file format. Must be .csv or .xls/.xlsx")

        if not config['data']['date_column']:
            for c in ['date', 'Date', 'time', 'Time', 'datetime']:
                if c in df_in.columns:
                    config['data']['date_column'] = c
                    break
        if not config['data']['target_column']:
            for c in ['displacement_mm', 'disp', 'value', 'target', 'displacement']:
                if c in df_in.columns:
                    config['data']['target_column'] = c
                    break
                    
        if not config['data']['date_column'] or not config['data']['target_column']:
            raise ValueError("Could not auto-detect date or target columns. Please specify them using --date-col and --target-col.")

        dates, raw_disp = load_timeseries(config)
    except Exception as e:
        print(f"Error loading data: {e}")
        return

    # 2. Build model dictionary
    model = {
        'polynomial': args.poly,
        'periodic': args.period,
        'stepDate': args.stepDate,
        'polyline': args.polyline,
        'exp': {},
        'log': {}
    }
    
    if args.exp:
        for onset, tau in args.exp:
            if onset not in model['exp']:
                model['exp'][onset] = []
            model['exp'][onset].append(float(tau))
            
    if args.log:
        for onset, tau in args.log:
            if onset not in model['log']:
                model['log'][onset] = []
            model['log'][onset].append(float(tau))

    # 3. Fit Model
    print(f"Fitting model: {model}")
    try:
        G, m_est, e2, d_hat = estimate_time_func(model, dates, raw_disp)
    except Exception as e:
        print(f"Error fitting model: {e}")
        return
    
    # 4. Generate Output Dataframe
    # Convert d_hat back to original units for saving
    if config['data']['unit'] == 'mm':
        d_hat_out = d_hat * 1000.0
    else:
        d_hat_out = d_hat

    # Parse dates in original dataframe to align correctly
    date_col = config['data']['date_column']
    df_in[date_col] = pd.to_datetime(df_in[date_col].astype(str), format='mixed', errors='coerce')
    
    # Create modeled series
    modeled_series = pd.Series(index=df_in.index, dtype=float)
    
    # Map d_hat back to the valid indices
    valid_idx = df_in.dropna(subset=[date_col, config['data']['target_column']]).sort_values(by=date_col).index
    modeled_series.loc[valid_idx] = d_hat_out
    
    df_in['modeled'] = modeled_series

    # 5. Save Results
    if not args.outfile:
        base, ext = os.path.splitext(args.input_file)
        args.outfile = f"{base}_modeled{ext}"
    
    print(f"Saving results to {args.outfile}...")
    if args.outfile.endswith('.csv'):
        df_in.to_csv(args.outfile, index=False)
    else:
        df_in.to_excel(args.outfile, index=False)

    print("Done.")

if __name__ == "__main__":
    main()
