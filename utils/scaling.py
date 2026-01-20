# Utility functions for scaling law analysis

def log_log_fit(x, y):
    import numpy as np
    from scipy.stats import linregress
    logx = np.log(x)
    logy = np.log(y)
    slope, intercept, r_value, p_value, std_err = linregress(logx, logy)
    return slope, intercept, r_value

# Add more scaling law utilities as needed
