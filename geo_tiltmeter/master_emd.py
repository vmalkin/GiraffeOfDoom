import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import find_peaks
from scipy.interpolate import CubicSpline
import constants as k
import os

# Example curve
x = np.linspace(0, 10, 1000)
y = np.sin(2 * np.pi * x) + 0.25 * np.sin(5 * np.pi * x)



# Find local maxima and minima
max_idx, _ = find_peaks(y)
min_idx, _ = find_peaks(-y)

# Include endpoints so the splines cover the full x-range
max_idx = np.unique(np.r_[0, max_idx, len(y) - 1])
min_idx = np.unique(np.r_[0, min_idx, len(y) - 1])

# Fit splines through the extrema
upper_spline = CubicSpline(x[max_idx], y[max_idx])
lower_spline = CubicSpline(x[min_idx], y[min_idx])

# Evaluate envelopes
upper = upper_spline(x)
lower = lower_spline(x)

print(len(x), len(upper), len(lower))
# Plot
fig, ax = plt.subplots(nrows=1, ncols=1, layout="constrained",figsize=(16, 8), dpi=250)
ax.plot(x, y, label="Curve")
ax.plot(x, upper, "--", label="Upper envelope")
ax.plot(x, lower, "--", label="Lower envelope")
savefile = k.dir_saves['images'] + os.sep + ("emd.png")
plt.savefig(savefile)