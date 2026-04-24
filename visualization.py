import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

def plot_iteration(dates, raw_disp, d_hat, residuals, iteration, omt_stats, config, output_path, title_suffix=""):
    """
    Generate a static PNG plot for a DIA iteration.

    Args:
        dates (list): Datetime objects.
        raw_disp (np.ndarray): Original displacements (meters).
        d_hat (np.ndarray): Model fit (meters).
        residuals (np.ndarray): Residuals (meters).
        iteration (int): Iteration number.
        omt_stats (tuple): (T_stat, omt, p_value, K_norm)
        config (dict): OMT configuration settings.
        output_path (str): File path for the PNG.
        title_suffix (str): Extra text for the title (e.g. indicating final model).
    """
    # Convert to mm for plotting clarity
    raw_disp_mm = raw_disp * 1000.0
    d_hat_mm = d_hat * 1000.0
    residuals_mm = residuals * 1000.0
    
    T_stat, omt, p_value, K_norm = omt_stats
    sigma_mm = config['omt']['sigma_mm']
    alpha = config['omt']['alpha']

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8), sharex=True)

    # Top panel: Data vs Model
    ax1.plot(dates, raw_disp_mm, 'k.', label='Data', alpha=0.5)
    ax1.plot(dates, d_hat_mm, 'r-', linewidth=2, label='Model Fit')
    ax1.set_ylabel("Displacement (mm)")
    ax1.set_title(f"Iteration {iteration}: Data vs Functional Model {title_suffix}")
    ax1.legend()
    ax1.grid(True, linestyle='--', alpha=0.5)

    # Bottom panel: Residuals
    ax2.plot(dates, residuals_mm, 'b.-', label='Residuals', alpha=0.7)
    ax2.axhline(y=0, color='k', linestyle='-')
    ax2.axhline(y=sigma_mm, color='gray', linestyle='--', label=r'$\pm 1\sigma$ Prior Noise')
    ax2.axhline(y=-sigma_mm, color='gray', linestyle='--')
    ax2.set_ylabel("Residual (mm)")
    ax2.set_xlabel("Date")
    
    # Stats Text Box
    stats_text = (
        rf"Prior $\sigma$: {sigma_mm} mm\n"
        f"Normalized OMT: {omt:.2f}\n"
        f"K/r (Threshold): {K_norm:.2f}\n"
        rf"p-value: {p_value:.4f} ($\alpha$={alpha})"
    )
    
    props = dict(boxstyle='round', facecolor='white', alpha=0.8)
    ax2.text(0.02, 0.05, stats_text, transform=ax2.transAxes, fontsize=10,
            verticalalignment='bottom', bbox=props)
            
    ax2.legend(loc='upper right')
    ax2.grid(True, linestyle='--', alpha=0.5)

    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close(fig)
