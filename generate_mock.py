import pandas as pd
import numpy as np

dates = pd.date_range(start='2015-01-01', end='2025-01-01', freq='M')
days = (dates - dates[0]).days.values

# 1. Linear velocity
disp = -0.05 * (days / 365.25)

# 2. Periodic
disp += 0.01 * np.sin(2 * np.pi * 1.0 * (days / 365.25))

# 3. Add noise
np.random.seed(42)
disp += np.random.normal(0, 0.005, len(dates))

# 4. Add a drop in 2021
drought_idx = dates >= '2021-03-01'
disp[drought_idx] += -0.05 * ((days[drought_idx] - days[drought_idx][0]) / 365.25)

df = pd.DataFrame({
    'date': dates,
    'displacement_mm': disp * 1000.0
})
df.to_csv('/home/davidncu/ISCE_MintPy_122025/ASC_DESC_MERGE/omt_standalone/input_timeseries.csv', index=False)
print("Mock data generated.")
