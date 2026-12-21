# from datetime import timezone, datetime
import time
import standard_stuff
import matplotlib.pyplot as plt
from matplotlib.ticker import AutoMinorLocator
import matplotlib.dates as mdates
import numpy as np
from scipy import signal
import os
import constants as k

ink_colour = ["#7a3f16", "red", "blue", "#ffffff"]
plotstyle = 'bmh'


def plot(df,
         utctimes,
         data,
         title,
         savefile):

    plt.style.use(plotstyle)
    fig, ax = plt.subplots(layout="constrained", figsize=(16, 6), dpi=250)

    # utcdates should be datetime objects, not POSIX floats
    ax.plot(utctimes, data, c=ink_colour[0], linewidth=1)
    ax.set_ylabel("Tiltmeter. Arbitrary Units.", color=ink_colour[0])
    # ax[0].set_ylim([sz_ymin, sz_ymax])
    my_fmt = mdates.DateFormatter(df)
    ax.xaxis.set_major_formatter(my_fmt)
    # Major grid
    ax.grid(which='major', linestyle=':', color='black', alpha=1)
    ax.grid(which='minor', linestyle=':', color='black',alpha=0.5)
    # Minor ticks and grid
    ax.xaxis.set_minor_locator(AutoMinorLocator(6))
    ax.yaxis.set_minor_locator(AutoMinorLocator(1))


    # # ax[1] = ax1.twinx()
    # ax[1].plot(utctimes, temperature, c=ink_colour[1], linewidth=1)
    # ax[1].set_ylabel("Temperature. Deg C.", color=ink_colour[1])
    # # ax[1].set_ylim([dx_ymin, dx_ymax])
    # my_fmt = mdates.DateFormatter(df)
    # ax[1].xaxis.set_major_formatter(my_fmt)
    # # Major grid
    # ax[1].grid(which='major', linestyle=':', color='black', alpha=1)
    # ax[1].grid(which='minor', linestyle=':', color='black',alpha=0.5)
    # # Minor ticks and grid
    # ax[1].xaxis.set_minor_locator(AutoMinorLocator(6))
    # ax[1].yaxis.set_minor_locator(AutoMinorLocator(1))

    # # ax[1] = ax1.twinx()
    # ax[2].plot(utctimes, pressure, c=ink_colour[2], linewidth=1)
    # axsec = ax[2].twinx()
    # deltpressure_clr = '#56566f'
    # axsec.plot(utctimes, deltapressure, c=deltpressure_clr, linewidth=1)
    # axsec.set_ylabel('Δ pressure', color=deltpressure_clr)
    # axsec.set_ylim([-20, 20])
    # axsec.grid(visible=False)
    #
    # ax[2].set_ylabel("Barometer. HPa.", color=ink_colour[2])
    # # ax[2].set_ylim([dx_ymin, dx_ymax])
    # my_fmt = mdates.DateFormatter(df)
    # ax[2].xaxis.set_major_formatter(my_fmt)
    # # Major grid
    # ax[2].grid(which='major', linestyle=':', color='black', alpha=1)
    # ax[2].grid(which='minor', linestyle=':', color='black',alpha=0.5)
    # # Minor ticks and grid
    # ax[2].xaxis.set_minor_locator(AutoMinorLocator(6))
    # ax[2].yaxis.set_minor_locator(AutoMinorLocator(1))

    plot_title = title + " - " + standard_stuff.posix2utc(time.time(), '%Y-%m-%d %H:%M')
    plt.xlabel("UTC Datetime.")
    fig.suptitle(plot_title)
    plt.savefig(savefile)
    plt.close()


def wrapper(utctimes, data, title, filename):
    # plots tilt, temp and pressure in a single graph.
    # Data is UTC time objects and flat data.
    # There may be gaps
    ticks = 20
    df = "%b %d \n%Hhr"

    lowvalue = 1.5 * 10 ** -2
    highvalue = 0.5 * 10 ** -1
    poles = 4
    nyq = 0.5 * k.datapersecond
    low = lowvalue / nyq
    high = highvalue / nyq
    sos = signal.butter(poles, [low, high], btype='band', output='sos')
    filtered_data = signal.sosfiltfilt(sos, data)

    savefolder = k.dir_saves['images'] + os.sep + filename
    plot(df,
         utctimes,
         filtered_data,
         title,
         savefolder)
