from scipy.stats import pearsonr
from scipy.signal import welch, butter, sosfiltfilt, detrend
from scipy.ndimage import uniform_filter1d
import standard_stuff
import time
import class_aggregator
import os
import constants as k
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import AutoMinorLocator
from matplotlib import colors as mcolors
import matplotlib.dates as mdates
from datetime import datetime, timezone

plotstyle = 'Solarize_Light2'
df = "%b %d \n%Hhr"


def colour_list(size):
    returnlist = []
    # c = ['#c7a5aa', '#b19297', '#9c8185', '#877074', '#735e62', '#5e4d50', '#4a3c3f', '#352b2d', '#21191c', '#0c080a']
    c = ['#00202e', '#2c4875', '#8a508f', '#bc5090', '#ff6361', '#ff8531', '#ffa600', '#80d353', '#609f3f', '#406a2a']
    for i in range(0, size):
        j = int((i / size) * 10)
        returnlist.append(c[j])
    return returnlist


# def marker_list(size):
#     returnlist = []
#     m = ["$0$","$1$","$2$","$3$","$4$","$5$","$6$","$7$", "$8$","$9$"]
#     for i in range(0, size):
#         j = int((i / size) * 10)
#         returnlist.append(m[j])
#     return returnlist


def plot_scatter(x_data, y_data, filename, title):
    result = pearsonr(x_data, y_data)
    pearson_corr = round(result[0], 2)
    plt.style.use(plotstyle)
    fig, ax = plt.subplots(nrows=2, height_ratios=[10, 1], figsize=(10, 11))
    colours = colour_list(len(x_data))
    # markers = marker_list(len(x_data))
    ax[0].scatter(x_data, y_data, c=colours, marker='o', s=20, linewidth=1, alpha=0.7)
    ax[0].set_title(title)
    # plt.xlabel("UTC Datetime.")
    for i in range(0, len(colours)):
        ax[1].scatter(i, 1, c=colours[i], marker='o', s=20, linewidth=1, alpha=0.7)
    ax[1].set_xlabel(f"<-- Older Data       pearson_r={pearson_corr}       Newer Data -->")
    ax[1].set_xticks([])
    ax[1].set_yticks([])
    savefile = k.dir_saves['images'] + os.sep + filename + '.png'
    plt.savefig(savefile)
    plt.close()


def plot(spectrum_subarrays, plotlabels, dateformat, filename, title):
    plt.style.use(plotstyle)
    plotrows = len(spectrum_subarrays) - 1
    fig, ax = plt.subplots(plotrows, layout="constrained", figsize=(16, 32), dpi=250, sharex=False)

    my_fmt = mdates.DateFormatter(dateformat)
    for i in range(1, len(spectrum_subarrays)):
        utcdateobjects = spectrum_subarrays[0]
        data = spectrum_subarrays[i]
        plottitle = plotlabels[i]
        ax[i - 1].plot(utcdateobjects, data, c='black', linewidth=1)
        ax[i - 1].grid(which='major', linestyle=':', color='white', alpha=1)
        ax[i - 1].grid(which='minor', linestyle=':', color='white',alpha=0.5)
        # Minor ticks and grid
        ax[i - 1].xaxis.set_minor_locator(AutoMinorLocator(6))
        ax[i - 1].yaxis.set_minor_locator(AutoMinorLocator(1))
        ax[i - 1].xaxis.set_major_formatter(my_fmt)
        ax[i - 1].set_title(plottitle)
    fig.suptitle(title)
    savefile = k.dir_saves['images'] + os.sep + filename + '.png'
    plt.savefig(savefile)
    plt.close()


def stats_analysis(binned_data):
    utcobjects = []
    for item in binned_data:
        utc = item.get_avg_posix()
        utcobj = item.return_utc_timeobject(utc)
        utcobjects.append(utcobj)

    data_mean = []
    for item in binned_data:
        dmn = item.get_data_avg(item.data_seismo)
        data_mean.append(dmn)

    data_rms = []
    for item in binned_data:
        dmn = item.get_rms(item.data_seismo)
        data_rms.append(dmn)

    data_3cm = []
    for item in binned_data:
        cm3 = item.third_central_moment(item.data_seismo)
        data_3cm.append(cm3)

    data_skew_parsons = []
    for item in binned_data:
        skp = item.get_skew_parsons(item.data_seismo)
        data_skew_parsons.append(skp)

    data_skew_3rdCM = []
    for item in binned_data:
        sk3cm = item.get_skew_3rdCM(item.data_seismo)
        data_skew_3rdCM.append(sk3cm)

    data_stdev = []
    for item in binned_data:
        d = item.get_stddev(item.data_seismo)
        data_stdev.append(d)

    temp = []
    for item in binned_data:
        d = item.get_data_avg(item.data_temperature)
        temp.append(d)

    press = []
    for item in binned_data:
        d = item.get_data_avg(item.data_pressure)
        press.append(d)

    spectrumdata = [
        utcobjects,
        data_mean,
        temp,
        press,
        data_3cm,
        data_skew_3rdCM,
        data_skew_parsons,
        data_rms,
        data_stdev
    ]

    plotlabels = [
        '',
        'Mean of tilt data.',
        'Room temperature.',
        'Room pressure.',
        'Third Central Moment.',
        'Skew of 3rd Central Moment.',
        'Pearsons second coefficient of skewness.',
        'RMS - Changes in waveform strength.',
        'Standard Deviation - Changes in amplitude variability, so may track with StdDev.'
    ]
    return plotlabels, spectrumdata


if __name__ == '__main__':
    # each entry in data is [posix, data1, data2, etc].
    # The size of the FFT data we want to process (6 hours)
    processing_start = time.time()
    print(f'*** BEGIN load CSV data ***')
    # Decide on time interval we are plotting for. We can split off smaller intervals based on a larger list
    # Parse logfile directory for file names that fit our interval
    # The Master List is no more ti86400 * 7
    interval_seconds = 86400 * 7
    end_time = int(time.time())
    endfile = standard_stuff.posix2utc(end_time, '%Y-%m-%d') + '.csv'
    start_time = int(end_time - interval_seconds)
    startfile = standard_stuff.posix2utc(start_time, '%Y-%m-%d') + '.csv'

    # # TO manually override file selection, do this:
    # startfile = '2026-11-24.csv'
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


    # =========================================================
    # Bin the data.
    # Divide the list into seven day data and one day data
    chop = 86400 * k.datapersecond
    data_1_day = data_7_day[-chop:]
    window = 60 * 5 # seconds
    steps = window * 2

    binned_7_data = class_aggregator.basic_aggregated_list(
        data=data_7_day,
        halfwindowseconds=window,
        stepseconds=steps
    )

    window = 60 # seconds
    steps = window * 2
    binned_1_data = class_aggregator.basic_aggregated_list(
        data=data_1_day,
        halfwindowseconds=window,
        stepseconds=steps
    )

    plotlabels1, spectrumdata1 = stats_analysis(binned_1_data)
    title = f'Stats. Window of {2 * window} seconds every {steps} seconds. Full Spectrum.'
    plot(spectrumdata1, plotlabels1, df, filename="days_1", title=title)

    plotlabels7, spectrumdata7 = stats_analysis(binned_7_data)
    title = f'Stats. Window of {2 * window} seconds every {steps} seconds. Full Spectrum.'
    plot(spectrumdata7, plotlabels7, df, filename="days_7", title=title)

    # =========================================================
    # Scatterplots
    data_mean = spectrumdata1[1]
    temp = spectrumdata1[2]
    press = spectrumdata1[3]
    data_rms = spectrumdata1[7]
    data_stdev = spectrumdata1[8]

    plot_scatter(data_stdev, data_rms, filename='sctr_7_stdv_rms', title='x: Std Dev, y: RMS')
    plot_scatter(temp, data_mean, filename='sctr_7_temp_mean', title='x: Temperature, y: Mean')
    plot_scatter(press, data_mean, filename='sctr_7_press_mean', title='x: Pressure, y: Mean')
    plot_scatter(temp, data_rms, filename='diag_tmp_rms', title='x: Temp, y: RMS')
    plot_scatter(temp, data_stdev, filename='diag_tmp_stdv', title='x: Temp, y: Std Dev')
    plot_scatter(press, data_rms, filename='diag_prs_rms', title='x: Pressure, y: RMS')
    plot_scatter(press, data_stdev, filename='diag_prs_stdv', title='x: Pressure, y: Std Dev')

    # =========================================================
    # Some stats on processing time.
    processing_end = time.time()
    elapsed_time = processing_end - processing_start
    print(f"\n")
    print(f"Elapsed time: {elapsed_time / 60:.2f} minutes.")
    print(f'\n*** END Plotter ***')
