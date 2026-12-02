import numpy as np
from scipy.stats import kurtosis, skew
from scipy.signal import welch, butter, sosfiltfilt, detrend
import constants as k
from datetime import datetime, timezone


class Aggregator:
    def __init__(self, posixstart, posixstop):
        # self.data_null = np.nan
        self.data_null = 0
        self.date_start = posixstart  # should be POSIX values
        self.date_stop = posixstop  # should be POSIX values
        self.data_seismo = []
        self.data_temperature = []
        self.data_pressure = []

    def get_data_avg(self, dataset):
        # return the median value of the data set. If the set is empty, return a null
        val_avg = self.data_null
        if len(dataset) >= 1:
            val_avg = round(np.mean(dataset), 4)
        if np.isnan(val_avg):
            val_avg = self.data_null
        return val_avg

    def get_avg_posix(self):
        avg_time = round((self.date_start + self.date_stop) / 2, 4)
        return avg_time

    def return_utc_timeobject(self, psx):
        tim = datetime.fromtimestamp(psx, tz=timezone.utc)
        return tim

    def third_central_moment(self, dataset):
        m3 = np.mean((dataset - np.mean(dataset)) ** 3)
        return m3

    def get_stddev(self, dataset):
        sd = np.std(dataset)
        return sd

    def get_mean(self, dataset):
        mn = np.mean(dataset)
        return mn

    def get_median(self, dataset):
        md = np.median(dataset)
        return md

    def get_rms(self, dataset):
        rms = np.sqrt(np.mean(np.square(dataset)))
        return rms

    def get_skew_parsons(self, dataset):
        # Pearson's second coefficient of skewness
        mn = np.mean(dataset)
        md = np.median(dataset)
        sd = np.std(dataset)
        if sd != 0:
            skewness = (mn - md) / sd
        else:
            skewness = 0
        return skewness

    def get_skew_3rdCM(self, dataset):
        # Skew using 3rd central moment
        skewness = skew(dataset, bias=False)
        return skewness


# a wee helper function to use the above class to decimate data and return it
def basic_aggregated_list(data, halfwindowseconds, stepseconds):
    print(f'... split out data.')
    data = np.array(data)
    posix_data = data[:, 0]
    seis_data = data[:, 1]
    temp_data = data[:, 2]
    pressure_data = data[:, 3]
    # # detrend the seismic data
    # seis_data = detrend(seis_data, type='linear')

    print(f'... create aggregated array.')
    print(f'Pass One - Create bins, bin width is {2 * halfwindowseconds} seconds at intervals of {stepseconds} seconds.')
    startdate = int(posix_data[0]) - 1
    enddate = int(posix_data[-1]) + 1
    binarray = []
    for i in range(startdate, enddate + 1, stepseconds):
        binstart = i
        binend = i + (2 * halfwindowseconds)
        d = Aggregator(binstart, binend)
        binarray.append(d)

    print(f'Pass Two - Add data to correct bin.')
    for h in range(0, len(binarray)):
        for i in range(0, len(posix_data) + 1):
            if posix_data[i] >= binarray[h].date_start:
                if posix_data[i] < binarray[h].date_stop:
                    binarray[h].data_seismo.append(seis_data[i])
                    binarray[h].data_temperature.append(temp_data[i])
                    binarray[h].data_pressure.append(pressure_data[i])
                else:
                    break
            else:
                break
        print(f'Bin {h} / {len(binarray) - 1} completed.')


    print(f'Bin Array Finished.')
    return binarray