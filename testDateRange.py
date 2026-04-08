#!/usr/bin/env python3

import csv
import os, glob, sys
import json
from datetime import datetime, timedelta

if __name__ == '__main__':

  dateIn4 = '%m%d' 
  dateIn8 = '%Y%m%d'
  dateOut = '%Y-%m-%d'

  tag='20250131-20250123'

  try:
    start, end = tag.split('-')
    if len(start) == 4 and len(end) == 4:
      year = datetime.strftime(datetime.today(), '%Y')

      dayStart = datetime.strftime(datetime.strptime(start, dateIn4).date(), '%d')
      dayEnd = datetime.strftime(datetime.strptime(end, dateIn4).date(), '%d')
      monthStart = datetime.strftime(datetime.strptime(start, dateIn4).date(), '%m')
      monthEnd = datetime.strftime(datetime.strptime(end, dateIn4).date(), '%m')

      end = year + end
      if (monthStart > monthEnd) or (monthStart == monthEnd and dayStart > dayEnd):
        start = str(int(year) - 1) + start
      else:
        start = year + start

    if len(start) != 8 or len(end) != 8:
      raise Exception

    if datetime.strptime(start) > datetime.strptime(end):
      raise Exception

    startDate = datetime.strftime(datetime.strptime(start, dateIn8).date(), dateOut)
    endDate = datetime.strftime(datetime.strptime(end, dateIn8).date(), dateOut)

  except:
    print('Could not get date range, using the last 7 days.', file=sys.stderr)
    end = datetime.strftime(datetime.today(), dateOut)
    start = datetime.strftime(datetime.today() - timedelta(7), dateOut)

  print(f'From {start} to {end}.')
