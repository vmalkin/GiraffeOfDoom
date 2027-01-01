import standard_stuff
import plotter_spectrum_quick
import plotter_stalta
import plotter_current_day
import time
import class_aggregator
import os
import constants as k
import numpy as np


if __name__ == "__main__":
    processing_start = time.time()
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

    # Split out the SEVEN DAY recorded temp
    data_7_day = np.array(data_7_day)
    data_7_utctimes = data_7_day[:, 0]

    data_7_tilt = data_7_day[:, 1]
    data_7_temp = data_7_day[:, 2]
    data_7_press = data_7_day[:, 3]
    data_7_utcobjects = []
    for item in data_7_utctimes:
        data_7_utcobjects.append(standard_stuff.return_utc_timeobject(item))


    # Split out the ONE DAY recorded temp
    data_1_day = data_7_day[-86400 * k.datapersecond:]
    data_1_day = np.array(data_1_day)

    data_1_utctimes = data_7_day[:, 0]
    data_1_tilt = data_7_day[:, 1]
    data_1_temp = data_7_day[:, 2]
    data_1_press = data_7_day[:, 3]
    data_1_utcobjects = []
    for item in data_1_utctimes:
        data_1_utcobjects.append(standard_stuff.return_utc_timeobject(item))


    # =========================================================
    # Create Spectrogram
    print(f'*** Spectrograms')
    plotter_spectrum_quick.wrapper(
        utc=data_1_utcobjects,
        data=data_1_tilt,
        fs=k.datapersecond,
        # nfft=8192,
        nfft=1024*4,
        fmin=10 ** -3,
        fmax=5 * 10 ** 0,
        vmin=-7,
        vmax=22,
        title="One Day Spectrum",
        savefile="spec_1_day.png"
    )

    plotter_spectrum_quick.wrapper(
        utc=data_7_utcobjects,
        data=data_7_tilt,
        fs=k.datapersecond,
        nfft=1024*6,
        fmin=10 ** -3,
        fmax=5 * 10 ** 0,
        vmin=-7,
        vmax=22,
        title="7 Day Spectrum",
        savefile="spec_7_day.png"
    )

    # =========================================================
    # One Day Plotter
    print(f'*** One-day plot.')
    half_window = 30
    step = half_window * 2
    binarray = class_aggregator.basic_aggregated_list(
        data=data_1_tilt,
        halfwindowseconds=half_window,
        stepseconds=step)

    utctimes = []
    data = []
    temperature = []
    pressure = []
    for item in binarray:
        dd = item.get_data_avg(item.data_seismo)
        tt = item.get_data_avg(item.data_temperature)
        pp = item.get_data_avg(item.data_pressure)
        to = item.return_utc_timeobject(item.get_avg_posix())
        data.append(dd)
        temperature.append(tt)
        pressure.append(pp)
        utctimes.append(to)
    deltapressure = []
    for i in range(1, len(pressure)):
        d = pressure[i] - pressure[i - 1]
        deltapressure.append(d)
    deltapressure.append(d)
    plotter_current_day.wrapper(
        utctimes=utctimes,
        data=data,
        temperature=temperature,
        pressure=pressure,
        deltapressure=deltapressure,
        title='One Day Plot. Original data decimated to 1 minute bins.',
        filename='one_day.png'
    )
    #
    # =========================================================
    # Seven Day Plotter
    print(f'*** Seven-day plot.')
    half_window = 30 * 5
    step = half_window * 2
    binarray = class_aggregator.basic_aggregated_list(
        data=data_7_tilt,
        halfwindowseconds=half_window,
        stepseconds=step)

    utctimes = []
    data = []
    temperature = []
    pressure = []
    for item in binarray:
        dd = item.get_data_avg(item.data_seismo)
        tt = item.get_data_avg(item.data_temperature)
        pp = item.get_data_avg(item.data_pressure)
        to = item.return_utc_timeobject(item.get_avg_posix())
        data.append(dd)
        temperature.append(tt)
        pressure.append(pp)
        utctimes.append(to)
    deltapressure = []
    for i in range(1, len(pressure)):
        d = pressure[i] - pressure[i - 1]
        deltapressure.append(d)
    deltapressure.append(d)
    plotter_current_day.wrapper(
        utctimes=utctimes,
        data=data,
        temperature=temperature,
        pressure=pressure,
        deltapressure=deltapressure,
        title='Seven Day Plot. Decimated to 1 minute bins.',
        filename='seven_day.png'
    )

    # # =========================================================
    # # Test helicorder with traditional readout.
    # print(f'*** Helicorder Low Frequency Plot.')
    # plotter_helicord.wrapper(
    #     utctimeobjects=utcobjects_1_day,
    #     data=tilt_1_day
    # )

    # =========================================================
    # STA / LTA plots
    print(f'*** STA/LTA')
    plotter_stalta.wrapper(
        utctimeobjects=data_1_utcobjects,
        data=data_1_tilt,
        sta_window_seconds=2,
        lta_window_seconds=30,
        inkcolour="green",
        filename='stalta_hi.png'
    )
    plotter_stalta.wrapper(
        utctimeobjects=data_1_utcobjects,
        data=data_1_tilt,
        sta_window_seconds=5,
        lta_window_seconds=30,
        inkcolour="black",
        filename='stalta_med.png'
    )
    plotter_stalta.wrapper(
        utctimeobjects=data_1_utcobjects,
        data=data_1_tilt,
        sta_window_seconds=10,
        lta_window_seconds=60,
        inkcolour="brown",
        filename='stalta_low.png'
    )

    # =========================================================
    # Some stats on processing time.
    data_end = masterlist[0][0]
    data_start = masterlist[-1][0]
    data_length = len(masterlist)
    readingspersecond = data_length / (data_start - data_end)
    elapsed_end = time.time()
    elapsed_time = elapsed_end - end_time
    print(f"\n")
    print(f'Sensor is running at {readingspersecond}  readings per second.')
    print(f"Elapsed time: {elapsed_time / 60:.2f} minutes.")
    print(f'\n*** END Plotter ***')
