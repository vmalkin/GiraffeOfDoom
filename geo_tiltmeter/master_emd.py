import numpy as np
import matplotlib.pyplot as plt
from contourpy.util import data
from scipy.signal import find_peaks
# from scipy.interpolate import CubicSpline
from scipy.interpolate import make_interp_spline
import constants as k
import os
import time
import standard_stuff

# # Example curve
# x = np.linspace(0, 10, 11)
# y = np.sin(2 * np.pi * x) + 0.25 * np.sin(5 * np.pi * x)
#
# for item in x:
#     print(item)

def calculate_imf(data):
# Find local maxima and minima
    x = np.arange(0, len(data), 1)
    data = np.asarray(data, np.float32)
    # Return indices of where max and min values are
    max_idx, _ = find_peaks(data)
    min_idx, _ = find_peaks(-data)

    # Include endpoints so the splines cover the full x-range
    max_idx = np.unique(np.r_[0, max_idx, len(data) - 1])
    min_idx = np.unique(np.r_[0, min_idx, len(data) - 1])

    print(len(data[max_idx]), len(data[min_idx]))

    # # Fit splines through the extrema
    # # upper_spline = CubicSpline(x[max_idx], data[max_idx], bc_type='natural')
    # # lower_spline = CubicSpline(x[min_idx], data[min_idx], bc_type='natural')
    # upper_spline = make_interp_spline(x, data[max_idx], k=3)
    # lower_spline = make_interp_spline(x, data[min_idx], k=3)
    #
    # # Evaluate envelopes
    # upper = upper_spline(x)
    # lower = lower_spline(x)
    # signalmean = (upper - lower) / 2.0
    # imf = data - signalmean
    # return x, upper, lower, imf




if __name__ == "__main__":
    print(f'*** BEGIN load CSV data ***')
    interval_seconds = 86400 * 7
    end_time = int(time.time())
    endfile = standard_stuff.posix2utc(end_time, '%Y-%m-%d') + '.csv'
    start_time = int(end_time - interval_seconds)
    startfile = standard_stuff.posix2utc(start_time, '%Y-%m-%d') + '.csv'

    # # TO manually override file selection, do this:
    # startfile = '2026-10-23.csv'
    # endfile = '2026-11-30.csv'

    # Get the list of logfiles
    logfile_list = os.listdir(k.dir_saves['logs'])
    logfile_list.sort()

    # Item is the filename. We can just use comparisons to identify files that are alphabetically in range
    # Those that are will have their data appended to a master list.
    masterlist = []
    for item in logfile_list:
        if item >= startfile:
            # "item <= endfile" will include the current UTC day's data.
            if item <= endfile:
                # to load the file, dont forget to prepend the path to the file!
                logfile = k.dir_saves['logs'] + os.sep + item
                with open(logfile, 'r') as f:
                    for line in f:
                        # remove the carriage return
                        line = line.strip()
                        line = line.split(',')
                        l = [float(line[0]), float(line[1]), float(line[2]), float(line[3])]
                        masterlist.append(l)

    # We now have a master list of all data! Sort into order by posix time.
    masterlist.sort(key=lambda item: item[0])
    print(f'*** END load CSV data ***\n')

    # We do need to sanitise the master list. Nans must be deleted from seismic data
    data_7_day = []
    for item in masterlist:
        if np.isnan(item[1]):
            print(f'{item} is purged.')
        else:
            data_7_day.append(item)

    # Split out the recorded temp, pressure and tilt data using numpy
    data_7_day = np.array(data_7_day)
    utctimes = data_7_day[:, 0]
    tilt = data_7_day[:, 1]
    temp = data_7_day[:, 2]
    press = data_7_day[:, 3]
    utcobjects = []

    # Matplot libe needs UTC time OBJECTS
    for item in utctimes:
        utcobjects.append(standard_stuff.return_utc_timeobject(item))

    # Create data for one day
    # tilt_1_day = tilt[-86400*k.datapersecond:]
    # utcobjects_1_day = utcobjects[-86400*k.datapersecond:]
    tilt_1_day = tilt[-(10) * k.datapersecond:]
    datatoprocess = tilt_1_day.copy()

    # The Sifting process
    for i in range(0, 10):
        print(f'IMF No {i}')
        x, upper, lower, imf = calculate_imf(datatoprocess)
        # # Plot
        # fig, ax = plt.subplots(nrows=1, ncols=1, layout="constrained",figsize=(20, 8), dpi=250)
        # ax.plot(x, upper, color="green")
        # ax.plot(x, datatoprocess, color="black")
        # ax.plot(x, lower, color="red")
        # savefile = k.dir_saves['images'] + os.sep + f'imf{i}.png'
        # plt.savefig(savefile)
        datatoprocess = imf