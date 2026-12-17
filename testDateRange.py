#!/usr/bin/env python3

import csv
import os, glob, sys
import json
from datetime import datetime, timedelta

from campanya.dates import parse_date_range

if __name__ == '__main__':
  tag = '20250131-20250202'
  start, end = parse_date_range(tag)
  print(f'From {start:%Y-%m-%d} to {end:%Y-%m-%d}.')
