import matplotlib.pyplot as plt
from matplotlib.ticker import AutoMinorLocator
import matplotlib.dates as mdates
import numpy as np
from scipy.signal import detrend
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
    choplength = 15 * 60 * k.datapersecond
    # Row height in inches
    rowheight = 1.5
    rownum = int((len(plotdata) / choplength)) + 1

    plt.style.use(plotstyle)
    fig, ax = plt.subplots(nrows=rownum, layout="constrained", figsize=(20, rowheight*rownum), dpi=250)

    for i in range(0, rownum):
        startindex = i * choplength
        endindex = startindex + choplength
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
        # print(f'{i+1} / {rownum} - {startindex} {endindex} {len(plotdata)}')

    plot_title = plottitle + " - " + standard_stuff.posix2utc(time.time(), '%Y-%m-%d %H:%M')
    plt.xlabel("UTC Datetime.")
    fig.suptitle(plot_title)
    savefolder = k.dir_saves['images'] + os.sep + savefile
    plt.savefig(savefolder)
    plt.close()


def wrapper(utctimeobjects, data):
    # Convert data to dx/dt, as helicorder data is traditonally that
    # dxdt = []
    # data = np.asarray(data, dtype=np.float64)
    # for i in range(1, len(data)):
    #     dd = data[i] - data[i-1]
    #     dxdt.append(dd)
    # utctimeobjects.pop(0)
    # data2 = data.copy()

    halfwindow = k.datapersecond * 5
    filtered_sig = standard_stuff.filter_average(data, halfwindow)
    utctimeobjects = utctimeobjects[halfwindow:-halfwindow]
    # data2 = data2[halfwindow:-halfwindow]
    filtered_sig = standard_stuff.filter_average(filtered_sig, halfwindow)
    utctimeobjects = utctimeobjects[halfwindow:-halfwindow]
    # data2 = data2[halfwindow:-halfwindow]
    # data2 = np.delete(data2, 0, 0)

    # print(f'{len(data)} {len(data2)} {len(utctimeobjects)} {len(filtered_sig)}')
    plotdata = filtered_sig
    plot(
        utcobjects=utctimeobjects,
        plotdata=plotdata,
        ylimits=[None, None],
        plottitle = "Helicord Low Frequency Filtered",
        savefile = "helicord_LF.png"
    )

