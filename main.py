import os
import argparse
import copy
import numpy as np
from datetime import datetime
from config import load_config
from data_io import load_timeseries, write_report
from model_fit import estimate_time_func
from dia_logic import calculate_omt, analyze_residuals
from visualization import plot_iteration

def dict_to_string(model_dict):
    """Format model dict to string for reporting."""
    parts = []
    if model_dict.get('polynomial', 0) > 0:
        parts.append(f"poly={model_dict['polynomial']}")
    if model_dict.get('periodic'):
        parts.append(f"period={model_dict['periodic']}")
    if model_dict.get('stepDate'):
        parts.append(f"step={model_dict['stepDate']}")
    if model_dict.get('polyline'):
        parts.append(f"polyline={model_dict['polyline']}")
    return " | ".join(parts) if parts else "poly=0"

def main():
    parser = argparse.ArgumentParser(description="Standalone 1D Adaptive OMT")
    parser.add_argument("config", help="Path to config.yaml")
    args = parser.parse_args()

    print(f"Loading configuration from {args.config}...")
    config = load_config(args.config)
    
    output_dir = os.path.dirname(os.path.abspath(args.config))
    
    print("Loading 1D timeseries data...")
    dates, raw_disp = load_timeseries(config)
    m_obs = len(dates)
    print(f"Loaded {m_obs} observations.")

    # Initialize model state and reports
    current_model = copy.deepcopy(config['model'])
    max_iter = config['omt']['max_iterations']
    sigma_m = config['omt']['sigma_mm'] * 0.001
    alpha = config['omt']['alpha']

    report_lines = [
        "# Adaptive OMT 1D Analysis Report",
        f"**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"**Data File:** {config['data']['file_path']}",
        f"**Prior Noise (sigma):** {config['omt']['sigma_mm']} mm",
        f"**Significance Level (alpha):** {alpha}",
        "",
        "| Iter | Functional Model | OMT | K/r | p-value | Action/Reason |",
        "| :--- | :--- | :--- | :--- | :--- | :--- |"
    ]

    for i in range(max_iter):
        print(f"\n--- Iteration {i} ---")
        
        # 1. Fit Model
        G, m_est, e2, d_hat = estimate_time_func(current_model, dates, raw_disp)
        n_param = G.shape[1]
        residuals = raw_disp - d_hat
        
        # 2. Detect (Calculate OMT)
        omt_stats = calculate_omt(residuals, m_obs, n_param, sigma_m, alpha)
        T_stat, omt, p_value, K_norm = omt_stats
        
        print(f"Model: {dict_to_string(current_model)}")
        print(f"Normalized OMT: {omt:.3f} | p-value: {p_value:.4f}")
        
        # 3. Evaluate
        if p_value >= alpha:
            reason = "SUCCESS: p-value >= alpha. Model fits."
            print(reason)
            report_lines.append(f"| {i} | `{dict_to_string(current_model)}` | {omt:.2f} | {K_norm:.2f} | **{p_value:.4f}** | {reason} |")
            
            # Plot Final
            plot_path = os.path.join(output_dir, f"iter_{i}_fit_final.png")
            plot_iteration(dates, raw_disp, d_hat, residuals, i, omt_stats, config, plot_path, title_suffix="(FINAL)")
            print(f"Saved plot: {plot_path}")
            break
            
        # 4. Identify & Adapt
        adapt_type, adapt_val = analyze_residuals(residuals, dates)
        
        reason = ""
        if adapt_type == "period":
            if adapt_val not in current_model.get('periodic', []):
                if 'periodic' not in current_model:
                    current_model['periodic'] = []
                current_model['periodic'].append(adapt_val)
                reason = f"FFT detected missing seasonal signal: added period {adapt_val}"
            else:
                reason = "FFT detected signal already in model. Forcing kinematic break check."
                adapt_type = "polyline"
                adapt_val = None # Will fallback below
                
        if adapt_type == "polyline":
            if adapt_val is None:
                # Fallback to absolute min/max derivative if FFT forced it
                days = np.array([(d - dates[0]).days for d in dates])
                velocity = np.diff(residuals) / np.diff(days)
                ext_idx = np.argmax(np.abs(velocity))
                adapt_val = dates[ext_idx].strftime("%Y%m%d")
                
            if adapt_val not in current_model.get('polyline', []):
                if 'polyline' not in current_model:
                    current_model['polyline'] = []
                current_model['polyline'].append(adapt_val)
                reason = f"Derivative detected kinematic break: added polyline at {adapt_val}"
            else:
                reason = "Break already modeled. Stopping to prevent overfitting."
                print(reason)
                report_lines.append(f"| {i} | `{dict_to_string(current_model)}` | {omt:.2f} | {K_norm:.2f} | {p_value:.4f} | {reason} |")
                
                # Plot Final
                plot_path = os.path.join(output_dir, f"iter_{i}_fit_final.png")
                plot_iteration(dates, raw_disp, d_hat, residuals, i, omt_stats, config, plot_path, title_suffix="(FINAL)")
                print(f"Saved plot: {plot_path}")
                break
                
        if adapt_type == "None":
            reason = "No clear kinematic signature found. Stopping."
            print(reason)
            report_lines.append(f"| {i} | `{dict_to_string(current_model)}` | {omt:.2f} | {K_norm:.2f} | {p_value:.4f} | {reason} |")
            
            # Plot Final
            plot_path = os.path.join(output_dir, f"iter_{i}_fit_final.png")
            plot_iteration(dates, raw_disp, d_hat, residuals, i, omt_stats, config, plot_path, title_suffix="(FINAL)")
            print(f"Saved plot: {plot_path}")
            break
            
        print(f"DIA Adaptation: {reason}")
        report_lines.append(f"| {i} | `{dict_to_string(current_model)}` | {omt:.2f} | {K_norm:.2f} | {p_value:.4f} | {reason} |")
        
        # Plot Iteration
        plot_path = os.path.join(output_dir, f"iter_{i}_fit.png")
        plot_iteration(dates, raw_disp, d_hat, residuals, i, omt_stats, config, plot_path)
        print(f"Saved plot: {plot_path}")

    else:
        print(f"\nReached max iterations ({max_iter}).")
        report_lines.append(f"| - | - | - | - | - | Reached max iterations |")

    report_path = os.path.join(output_dir, "adaptive_omt_1d_report.md")
    write_report(report_lines, report_path)
    print(f"\nAnalysis complete. Report saved to {report_path}")

if __name__ == "__main__":
    main()
