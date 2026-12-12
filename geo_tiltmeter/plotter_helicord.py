import matplotlib.pyplot as plt
from matplotlib.ticker import AutoMinorLocator
import matplotlib.dates as mdates
import numpy as np
from scipy.signal import sosfiltfilt, butter, sosfreqz, detrend
import standard_stuff
import constants as k
import time
import os

ink_colour = ["#7a3f16", "red", "blue", "#ffffff"]
plotstyle = 'bmh'
df = "%d - %H:%M"


def plot(
        utcobjects,
        plotdata,
        ylimits,
        plottitle,
        savefile):
    # Dynamically scale height of plot according to how many hours of data we have.
    hourlength = 60 * 60 * k.datapersecond
    # Row height in inches
    rowheight = 1.5
    rownum = int((len(plotdata) / hourlength)) + 1
    plt.style.use(plotstyle)
    fig, ax = plt.subplots(nrows=rownum, layout="constrained", figsize=(16, rowheight*rownum), dpi=250)

    for i in range(0, rownum):
        startindex = i * hourlength
        endindex = startindex + hourlength
        pltutc = utcobjects[startindex: endindex]
        pltdta = plotdata[startindex: endindex]

        # utcdates should be datetime objects, not POSIX floats
        ax[i].plot(pltutc, pltdta, c=ink_colour[0], linewidth=1)
        ax[i].set_ylim(ylimits)
        my_fmt = mdates.DateFormatter(df)
        ax[i].xaxis.set_major_formatter(my_fmt)
        # Major grid
        ax[i].grid(which='major', linestyle=':', color='black', alpha=1)
        ax[i].grid(which='minor', linestyle=':', color='black',alpha=0.5)
        # Minor ticks and grid
        ax[i].xaxis.set_minor_locator(AutoMinorLocator(5))
        ax[i].yaxis.set_minor_locator(AutoMinorLocator(1))

    plot_title = plottitle + " - " + standard_stuff.posix2utc(time.time(), '%Y-%m-%d %H:%M')
    plt.xlabel("UTC Datetime.")
    fig.suptitle(plot_title)
    savefolder = k.dir_saves['images'] + os.sep + savefile
    plt.savefig(savefolder)
    plt.close()


def wrapper(utctimeobjects, data):
    # Convert data to dx/dt, as helicorder data is traditonally that
    # dxdt = []
    # for i in range(1, len(data)):
    #     dd = data[i] - data[i-1]
    #     dxdt.append(dd)
    # utctimeobjects.pop(0)
    data = np.asarray(data, dtype=np.float64)
    data = detrend(data)

    plot(
        utcobjects=utctimeobjects,
        plotdata=data,
        ylimits=[-50, 50],
        plottitle = "Helicord Data",
        savefile = "helicord_data.png"
    )

    # # Plot LF data
    # low_cut = 10**-6  # Lower cutoff frequency
    # high_cut = 10**-0.5  # Upper cutoff frequency
    # order = 4
    # fs = k.datapersecond
    # # Nyquist freq and normalise cutoffs
    # nyq = 0.5 * fs
    # low = low_cut / nyq
    # high = high_cut / nyq
    # sos = butter(order, [low, high], analog=False, btype="band", output='sos')
    # filtered_sig = sosfiltfilt(sos, data)
    # plot(
    #     utcobjects=utctimeobjects,
    #     plotdata=filtered_sig,
    #     ylimits=[-50, 50],
    #     plottitle = "Helicord Low Frequency Filtered",
    #     savefile = "helicord_LF.png"
    # )
    # halfwindow = k.datapersecond * 60
    # filtered_sig = standard_stuff.filter_average(dxdt, halfwindow)
    # utctimeobjects = utctimeobjects[halfwindow:-halfwindow]
    # plot(
    #     utcobjects=utctimeobjects,
    #     plotdata=filtered_sig,
    #     ylimits=[-0.5, 0.5],
    #     plottitle = "Helicord Low Frequency Filtered",
    #     savefile = "helicord_LF.png"
    # )

