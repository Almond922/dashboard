# Utility functions for metrics calculations

def compute_energy_per_token(df, energy_col='energy', token_col='tokens'):
    return df[energy_col] / df[token_col]

# Add more metric functions as needed
