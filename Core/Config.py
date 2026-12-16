import numpy as np

SR = 48000 # Sample Rate
BPM = 130
STEP = 60 / BPM / 4 # Step duration in seconds
BAR = 16
rng = np.random.default_rng(1983) # Random number generator