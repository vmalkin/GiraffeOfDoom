"""
This file contains any global constants as well as standard methods that I use all the time.
"""
from datetime import datetime, timezone
import time
from statistics import mean, median
from calendar import timegm
import numpy as np


# ##############################################################################
# general utility methods
def posix2utc(posixtime, timeformat):
    # '%Y-%m-%d %H:%M'
    utctime = datetime.fromtimestamp(posixtime, tz=timezone.utc).strftime(timeformat)
    return utctime


def utc2posix(utcstring, timeformat):
    utc_time = time.strptime(utcstring, timeformat)
    epoch_time = timegm(utc_time)
    return epoch_time


def return_utc_timeobject(psx):
    tim = datetime.fromtimestamp(psx, tz=timezone.utc)
    return tim


def filter_median(numerical_data, filter_halfwindow):
    # Takes in an array of csv data. single values only.
    returnarray = []
    if len(numerical_data) > 2 * filter_halfwindow + 1:
        for i in range(filter_halfwindow, len(numerical_data) - filter_halfwindow):
            # t = []
            # for j in range(-filter_halfwindow, filter_halfwindow):
            #     t.append(numerical_data[i + j])
            t = numerical_data[i - filter_halfwindow : i + filter_halfwindow]
            v = np.median(t)
            returnarray.append(v)
    else:
        returnarray = numerical_data
    return returnarray


def filter_average(numerical_data, filter_halfwindow):
    # Takes in an array of csv data. single values only.
    returnarray = []
    if len(numerical_data) > 2 * filter_halfwindow + 1:
        for i in range(filter_halfwindow, len(numerical_data) - filter_halfwindow):
            # t = []
            # for j in range(-filter_halfwindow, filter_halfwindow):
            #     # if isinstance(numerical_data[i + j], str) is False:
            #     t.append(float(numerical_data[i + j]))
            t = numerical_data[i - filter_halfwindow : i + filter_halfwindow]
            v = np.mean(t)
            v = round(v, 8)
            returnarray.append(v)
    else:
        returnarray = numerical_data
    return returnarray

