import matplotlib.pyplot as plt
from matplotlib.ticker import AutoMinorLocator
import matplotlib.dates as mdates
import numpy as np
import constants as k
import time
import os
import standard_stuff

ink_colour = ["#7a3f16", "red", "blue", "#ffffff"]
plotstyle = 'bmh'
df = "%d\n%H:%M"


def plot(
        utcobjects,
        plotdata,
        plottitle,
        savefile):
    plt.style.use(plotstyle)
    fig, ax = plt.subplots(nrows=1, ncols=1, layout="constrained", figsize=(30, 8), dpi=250)
    ax.plot(utcobjects, plotdata, c=ink_colour[1], linewidth=1)
    # ax.set_ylabel("Temperature. Deg C.", color=ink_colour[1])
    # ax[1].set_ylim([dx_ymin, dx_ymax])
    my_fmt = mdates.DateFormatter(df)
    ax.xaxis.set_major_formatter(my_fmt)
    # Major grid
    ax.grid(which='major', linestyle=':', color='black', alpha=1)
    ax.grid(which='minor', linestyle=':', color='black',alpha=0.5)
    # Minor ticks and grid
    ax.xaxis.set_minor_locator(AutoMinorLocator(6))
    ax.yaxis.set_minor_locator(AutoMinorLocator(1))
    plot_title = plottitle + " - " + standard_stuff.posix2utc(time.time(), '%Y-%m-%d %H:%M')
    plt.xlabel("UTC Datetime.")
    fig.suptitle(plot_title)
    savefolder = k.dir_saves['images'] + os.sep + savefile
    plt.savefig(savefolder)
    plt.close()


def wrapper(utctimeobjects, data, sta_window_seconds, lta_window_seconds):
    sta_halfwindow = int((k.datapersecond * sta_window_seconds) / 2)
    lta_halfwindow = int((k.datapersecond * lta_window_seconds) / 2)
    utcobj = utctimeobjects[lta_halfwindow: -lta_halfwindow]

    stalta = []
    for i in range(lta_halfwindow, len(data) - lta_halfwindow):
        # This is the mean, but it could also be stats functions.
        sta = np.mean(data[i-sta_halfwindow: i + sta_halfwindow])
        lta = np.mean(data[i-lta_halfwindow: i + lta_halfwindow])
        # We want to catch potential DIV/0 errors. Well set the saved value to zero if that's the case.
        if lta != 0:
            dd = sta / lta
            stalta.append(dd)
        else:
            stalta.append(0)
    plottext = f'sta:{sta_halfwindow} lta:{lta_halfwindow}'
    plot(utcobj, stalta, plottext, 'stalta.png')

    stdev = []
    for i in range(lta_halfwindow, len(data) - lta_halfwindow):
        # This is the mean, but it could also be stats functions.
        sta = np.std(data[i-sta_halfwindow: i + sta_halfwindow])
        lta = np.std(data[i-lta_halfwindow: i + lta_halfwindow])
        # We want to catch potential DIV/0 errors. Well set the saved value to zero if that's the case.
        if lta != 0:
            dd = sta / lta
            stdev.append(dd)
        else:
            stdev.append(0)
    plottext = f'sta:{sta_halfwindow} lta:{lta_halfwindow}'
    plot(utcobj, stdev, plottext, 'stlt_stdev.png')



