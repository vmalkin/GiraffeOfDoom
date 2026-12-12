import matplotlib.pyplot as plt
from matplotlib.ticker import AutoMinorLocator
import matplotlib.dates as mdates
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
         plottitle,
         savefile):
    # Dynamically scale height of plot according to how many hours of data we have.
    hourlength = 60 * 60 * k.datapersecond
    # Row height in inches
    rowheight = 1
    rownum = int((len(plotdata) / hourlength)) + 1
    plt.style.use(plotstyle)
    fig, ax = plt.subplots(nrows=rownum, layout="constrained", figsize=(16, rowheight*rownum), dpi=250)

    for i in range(0, rownum):
        startindex = i * hourlength
        endindex = startindex + hourlength
        print(startindex, endindex)
        pltutc = utcobjects[startindex: endindex]
        pltdta = plotdata[startindex: endindex]

        # utcdates should be datetime objects, not POSIX floats
        ax[i].plot(pltutc, pltdta, c=ink_colour[0], linewidth=1)
        # ax[0].set_ylim([sz_ymin, sz_ymax])
        my_fmt = mdates.DateFormatter(df)
        ax[i].xaxis.set_major_formatter(my_fmt)
        # Major grid
        ax[i].grid(which='major', linestyle=':', color='black', alpha=1)
        ax[i].grid(which='minor', linestyle=':', color='black',alpha=0.5)
        # Minor ticks and grid
        ax[i].xaxis.set_minor_locator(AutoMinorLocator(6))
        ax[i].yaxis.set_minor_locator(AutoMinorLocator(1))

    plot_title = plottitle + " - " + standard_stuff.posix2utc(time.time(), '%Y-%m-%d %H:%M')
    plt.xlabel("UTC Datetime.")
    fig.suptitle(plot_title)
    savefolder = k.dir_saves['images'] + os.sep + savefile
    plt.savefig(savefolder)
    plt.close()


def wrapper(utctimeobjects, data):
    print(len(utctimeobjects), len(data))

    plot(
        utcobjects=utctimeobjects,
        plotdata=data,
        plottitle = "Helicord Data",
        savefile = "helicord_data.png"
    )



