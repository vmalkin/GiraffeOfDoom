# import standard_stuff
# import time
# import os
# import constants as k
import numpy as np
#
# interval_seconds = 86400 * 7
# end_time = int(time.time())
# endfile = standard_stuff.posix2utc(end_time, '%Y-%m-%d') + '.csv'
# start_time = int(end_time - interval_seconds)
# startfile = standard_stuff.posix2utc(start_time, '%Y-%m-%d') + '.csv'
#
# # # TO manually override file selection, do this:
# # startfile = '2026-10-23.csv'
# # endfile = '2026-11-30.csv'
#
# # Get the list of logfiles
# logfile_list = os.listdir(k.dir_saves['logs'])
# logfile_list.sort()
#
# # Item is the filename. We can just use comparisons to identify files that are alphabetically in range
# # Those that are will have their data appended to a master list.
# masterlist = []
# for item in logfile_list:
#     if item >= startfile:
#         # "item <= endfile" will include the current UTC day's data.
#         if item <= endfile:
#             # to load the file, dont forget to prepend the path to the file!
#             logfile = k.dir_saves['logs'] + os.sep + item
#             with open(logfile, 'r') as f:
#                 for line in f:
#                     # remove the carriage return
#                     line = line.strip()
#                     line = line.split(',')
#                     l = [float(line[0]), float(line[1]), float(line[2]), float(line[3])]
#                     masterlist.append(l)
#
# # We now have a master list of all data! Sort into order by posix time.
# masterlist.sort(key=lambda item: item[0])
# print(f'*** END load CSV data ***\n')
#
# # We do need to sanitise the master list. Nans must be deleted from seismic data
# data_7_day = []
# for item in masterlist:
#     if np.isnan(item[1]):
#         print(f'{item} is purged.')
#     else:
#         data_7_day.append(item)
#
# data_7_day = np.array(data_7_day)
# utctimes = data_7_day[:, 0]
# tilt = data_7_day[:, 1]
# temp = data_7_day[:, 2]
# press = data_7_day[:, 3]
#
# utcobjects = []
# # Matplot libe needs UTC time OBJECTS
# for item in utctimes:
#     utcobjects.append(standard_stuff.return_utc_timeobject(item))
#
# tilt_1_day = tilt[-86400*k.datapersecond:]
# utcobjects_1_day = utcobjects[-86400*k.datapersecond:]

j = [0,1,2,3,4,5,6,7,8,9,10]
j = np.asarray(j, dtype="int")
x = np.arange(0, len(j), 1)
print(x)
print(j)