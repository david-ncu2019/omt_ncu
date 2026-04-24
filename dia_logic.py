import numpy as np
from scipy.stats import chi2
from scipy.fft import rfft, rfftfreq
from scipy.signal import find_peaks

def calculate_omt(residuals, m_obs, n_param, sigma_m, alpha=0.05):
    """
    Compute OMT statistics for a 1D timeseries.

    Args:
        residuals (np.ndarray): 1D array of residuals in meters.
        m_obs (int): Number of observations.
        n_param (int): Number of model parameters.
        sigma_m (float): Prior noise standard deviation in meters.
        alpha (float): Significance level.

    Returns:
        tuple: (T_stat, omt, p_value, K_norm)
    """
    r = m_obs - n_param
    if r <= 0:
        return np.inf, np.inf, 0.0, 0.0
    
    ssr = np.sum(residuals**2)
    T_stat = ssr / (sigma_m**2)
    omt = T_stat / r
    
    p_value = 1.0 - chi2.cdf(T_stat, df=r)
    K = chi2.ppf(1.0 - alpha, df=r)
    K_norm = K / r
    
    return T_stat, omt, p_value, K_norm

def analyze_residuals(residuals, dates):
    """
    DIA Identification Phase: Analyze the 1D residuals to find missing kinematic signals.

    Args:
        residuals (np.ndarray): 1D array of residuals.
        dates (list): List of datetime objects.

    Returns:
        tuple: (adapt_type, adapt_val)
            adapt_type (str): "period", "polyline", or "None".
            adapt_val (str): The value to add (e.g., 1.0, 0.5, or "YYYYMMDD").
    """
    days = np.array([(d - dates[0]).days for d in dates])
    
    # 1. FFT for periodic signals
    yf = rfft(residuals)
    xf = rfftfreq(len(residuals), d=np.mean(np.diff(days))) # 1/days
    
    power = np.abs(yf)
    # Ignore DC component (0 freq)
    if len(power) > 0:
        power[0] = 0
        
    peaks, _ = find_peaks(power, height=np.max(power)*0.2)
    
    dominant_periods_years = []
    for p in peaks:
        if xf[p] > 0:
            period_days = 1.0 / xf[p]
            period_years = period_days / 365.25
            dominant_periods_years.append(period_years)
            
    for p_yr in dominant_periods_years:
        if 0.85 < p_yr < 1.15:
            return "period", 1.0
        if 0.4 < p_yr < 0.6:
            return "period", 0.5

    # 2. Derivative check for kinematic breaks (extreme drops/jumps)
    velocity = np.diff(residuals) / np.diff(days)
    
    # Find most extreme negative or positive velocity anomaly
    min_vel_idx = np.argmin(velocity)
    max_vel_idx = np.argmax(velocity)
    
    # Check if the extreme is beyond 2 sigma of the residual velocity
    std_vel = np.std(velocity)
    mean_vel = np.mean(velocity)
    
    if velocity[min_vel_idx] < mean_vel - 2.5 * std_vel:
        extreme_date = dates[min_vel_idx].strftime("%Y%m%d")
        return "polyline", extreme_date
    elif velocity[max_vel_idx] > mean_vel + 2.5 * std_vel:
        extreme_date = dates[max_vel_idx].strftime("%Y%m%d")
        return "polyline", extreme_date

    return "None", None
