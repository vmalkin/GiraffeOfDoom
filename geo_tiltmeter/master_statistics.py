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


if __name__ == '__main__':
    # each entry in data is [posix, data1, data2, etc].
    # The size of the FFT data we want to process (6 hours)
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
    # startfile = '2026-10-22.csv'
    # endfile = '2026-10-24.csv'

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

    # Divide the list into seven day data and one day data
    chop = 86400 * k.datapersecond
    data_1_day = data_7_day[-chop:]

    # parse out separate data lists. Use numpy.
    data_7_day = np.array(data_7_day, dtype=float)
    data_1_day = np.array(data_1_day, dtype=float)

    posix_7_day = data_7_day[:, 0]
    seis_7_day = data_7_day[:, 1]
    temp_7_day = data_7_day[:, 2]
    pressure_7_day = data_7_day[:, 3]

    posix_1_day = data_1_day[:, 0]
    seis_1_day = data_1_day[:, 1]
    temp_1_day = data_1_day[:, 2]
    pressure_1_day = data_1_day[:, 3]

    # # detrend the seismic data
    seis_7_detrend = detrend(seis_7_day, type='linear')
    seis_1_detrend = detrend(seis_1_day, type='linear')

    # # =========================================================
    # # CREATE aggregated data
    # # Our stats are based on what is happening along a window
    # # [utc_object_time, seismic_data, temperature_data, pressure_data]
    # print(f'*** BEGIN Plotter ***\n')
    # start = time.time()
    #
    # # window of 10 minutes
    # aggregate_halfwindow = (60 * k.datapersecond) * 5
    # # Sequential steps. Overlap of one half bin
    # aggregate_step = aggregate_halfwindow
    #
    # aggregate_array = []
    # for i in range(aggregate_halfwindow, len(seis_data) - aggregate_halfwindow, aggregate_step):
    #     date_start = posix_data[i - aggregate_halfwindow]
    #     date_end = posix_data[i + aggregate_halfwindow]
    #     d = class_aggregator.Aggregator(date_start, date_end)
    #     d.data_seismo = seis_data[i - aggregate_halfwindow: i + aggregate_halfwindow + 1]
    #     d.data_pressure = pressure_data[i - aggregate_halfwindow: i + aggregate_halfwindow + 1]
    #     d.data_temperature = temp_data[i - aggregate_halfwindow: i + aggregate_halfwindow + 1]
    #     aggregate_array.append(d)
    #
    # # We now have an array of data objects with our total data windowed at set intervals.
    # # Let's extract plottable data
    #
    # utcobjects = []
    # for item in aggregate_array:
    #     utc = item.get_avg_posix()
    #     utcobj = item.return_utc_timeobject(utc)
    #     utcobjects.append(utcobj)
    #
    # data_mean = []
    # for item in aggregate_array:
    #     dmn = item.get_data_avg(item.data_seismo)
    #     data_mean.append(dmn)
    #
    # data_rms = []
    # for item in aggregate_array:
    #     dmn = item.get_rms(item.data_seismo)
    #     data_rms.append(dmn)
    #
    # data_3cm = []
    # for item in aggregate_array:
    #     cm3 = item.third_central_moment(item.data_seismo)
    #     data_3cm.append(cm3)
    #
    # data_skew_parsons = []
    # for item in aggregate_array:
    #     skp = item.get_skew_parsons(item.data_seismo)
    #     data_skew_parsons.append(skp)
    #
    # data_skew_3rdCM = []
    # for item in aggregate_array:
    #     sk3cm = item.get_skew_3rdCM(item.data_seismo)
    #     data_skew_3rdCM.append(sk3cm)
    #
    # data_stdev = []
    # for item in aggregate_array:
    #     d = item.get_stddev(item.data_seismo)
    #     data_stdev.append(d)
    #
    # temp = []
    # for item in aggregate_array:
    #     d = item.get_data_avg(item.data_temperature)
    #     temp.append(d)
    #
    # press = []
    # for item in aggregate_array:
    #     d = item.get_data_avg(item.data_pressure)
    #     press.append(d)
    #
    # spectrumdata = [
    #     utcobjects,
    #     data_mean,
    #     temp,
    #     press,
    #     data_3cm,
    #     data_skew_3rdCM,
    #     data_skew_parsons,
    #     data_rms,
    #     data_stdev
    # ]
    #
    # plotlabels = [
    #     '',
    #     'Mean of tilt data.',
    #     'Room temperature.',
    #     'Room pressure.',
    #     'Third Central Moment.',
    #     'Skew of 3rd Central Moment.',
    #     'Pearsons second coefficient of skewness.',
    #     'RMS - Changes in waveform strength.',
    #     'Standard Deviation - Changes in amplitude variability, so may track with StdDev.'
    # ]
    #
    # # =========================================================
    # # Statistical plots
    # # title = f'Stats. Window of {2 * halfwindow} samples every {step} samples. {lowvalue}hz to {highvalue}hz.'
    # title = f'Stats. Window of {2 * aggregate_halfwindow} samples every {aggregate_step} samples. Full Spectrum.'
    # plot(spectrumdata, plotlabels, df, filename=savefile, title=title)
    #
    # # # =========================================================
    # # # Scatterplots
    # # plot_scatter(data_stdev, data_rms, filename='sctr_7_stdv_rms', title='x: Std Dev, y: RMS')
    # # plot_scatter(data_rms, data_kurtosis, filename='sctr_7_rms_kurt', title='x: RMS, y: Kurtosis')
    # # plot_scatter(temp, data_mean, filename='sctr_7_temp_mean', title='x: Temperature, y: Mean')
    # # plot_scatter(temp, data_rms, filename='diag_tmp_prs', title='x: Temp, y: RMS')
    # # plot_scatter(temp, data_stdev, filename='diag_tmp_stdv', title='x: Temp, y: Std Dev')
    # # plot_scatter(temp, data_kurtosis, filename='diag_tmp_krt', title='x: Temp, y: Kurtosis')
    # # plot_scatter(press, data_rms, filename='diag_prs_prs', title='x: Pressure, y: RMS')
    # # plot_scatter(press, data_stdev, filename='diag_prs_stdv', title='x: Pressure, y: Std Dev')
    # # plot_scatter(press, data_kurtosis, filename='diag_prs_krt', title='x: Pressure, y: Kurtosis')

    # # =========================================================
    # # Some stats on processing time.
    # end = time.time()
    # elapsed_time = end - start
    # print(f"\n")
    # print(f"Elapsed time: {elapsed_time / 60:.2f} minutes.")
    # print(f'\n*** END Plotter ***')
