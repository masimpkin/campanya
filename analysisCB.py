#!/usr/bin/env python3

import csv
import os, glob, sys
import json
from datetime import datetime, timedelta

from facebook_business.api import FacebookAdsApi
from facebook_business.adobjects.adaccount import AdAccount
from facebook_business.adobjects.adaccountuser import AdAccountUser
from facebook_business.adobjects.campaign import Campaign as AdCampaign
from facebook_business.adobjects.adsinsights import AdsInsights

app_id = "1658242481750074"
app_secret = "REDACTED_CREDENTIAL"
access_token = "REDACTED_CREDENTIAL"
adaccount_ids = ["1142174234578496", "931427782315865", "409021982179331", "558595413621589"]

#def getFbData(fileList):
#
#  fbData = {}
#
#  for file in fileList:
#    with open(file) as csvfile:
#      data = csv.DictReader(csvfile)
#      for row in data:
#
#        adId = row['Ad ID']
#        if adId in fbData.keys():
#          print(f'Duplicate adId, {adId}', file=sys.stderr)
#        else:
#          adName = row['Ad name']
#          fbData[adId] = {
#                           'adName': adName,
#                           'uniqClicks': row['Unique link clicks']
#                         }
#
#  return fbData

def getFbData(tag):

  dateIn4 = '%m%d'
  dateIn8 = '%Y%m%d'
  dateOut = '%Y-%m-%d'

  fbData = {}

  FacebookAdsApi.init(app_id, app_secret, access_token)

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

    if datetime.strptime(start, dateIn8) > datetime.strptime(end, dateIn8):
      raise Exception

    startDate = datetime.strftime(datetime.strptime(start, dateIn8).date(), dateOut)
    endDate = datetime.strftime(datetime.strptime(end, dateIn8).date(), dateOut)

  except Exception as e:
    print('Could not get date range, using the last 7 days.', file=sys.stderr)
    endDate = datetime.strftime(datetime.today(), dateOut)
    startDate = datetime.strftime(datetime.today() - timedelta(7), dateOut)

  for adaccount_id in adaccount_ids:
    account = AdAccount(f'act_{adaccount_id}')

    params = {
               'time_range': { 'since': startDate, 'until': endDate},
               'level': 'ad'
             }

    fields = [
               AdsInsights.Field.ad_id,
               AdsInsights.Field.ad_name,
               AdsInsights.Field.spend,
               AdsInsights.Field.unique_clicks
            ]

    ads = account.get_insights(params=params, fields=fields)
    for ad in ads:
      fbData[ad['ad_id']] = {
                              'adName': ad['ad_name'],
                              'uniqClicks': ad['unique_clicks'],
                              'spend': ad['spend']
                            }

  return fbData

def getCbData(fileList, fbData):

  cbData = []

  with open(fileList[0]) as csvfile:
    data = csv.DictReader(csvfile)
    for row in data:

      tid = row['TID'].removeprefix('fb_')

      if tid == '120225163883060587':
        continue

      if tid in fbData.keys():
        adName = fbData[tid]['adName']
      else:
        continue

      uniqClicks = fbData[tid]['uniqClicks']
      spend = fbData[tid]['spend']

      copy, creative, header, lander, adNum, adAcct = adName.split('_')

      if adAcct == 'hc':
        adAcct = 'hc1'

      if creative == 'i1' and adAcct == 'hc2':
        creative = 'i21'

      if header == 'h1' and ( creative == 'v1' or creative == 'i30' ):
        header = 'h0'

      uniqHops = row['Unique Hops']
      if uniqClicks.isnumeric() and uniqHops.isnumeric():
        if not int(uniqClicks) > 0:
          uniqClicks = uniqHops
        clickRate = str(int(uniqHops)/int(uniqClicks))
      else:
        clickRate = ''

      if row['Unique Initial Order Form Impressions'].isnumeric():
        ordImpRate = int(row['Unique Initial Order Form Impressions'])/int(uniqHops)
        if ordImpRate == 0:
          ordImpRate = ''
      else:
        ordImpRate = ''

      if uniqClicks.isnumeric() and int(uniqClicks) > 0:
        clickCost = float(spend) / int(uniqClicks)
        if clickCost == 0:
          clickCost = ''
      else:
        clickCost = ''

      if uniqHops.isnumeric():
        hopCost = float(spend) / int(uniqHops)
        if hopCost == 0:
          hopCost = ''
      else:
        hopCost = ''

      uniqOrdImp = row['Unique Initial Order Form Impressions']
      if uniqOrdImp.isnumeric():
        ofiCost = (float(spend) / int(uniqOrdImp)) if int(uniqOrdImp) > 0 else 0
        if ofiCost == 0:
          ofiCost = ''
      else:
        ofiCost = ''

      if uniqOrdImp == '0':
        uniqOrdImp = ''

      initSales = row['Initial Sales']
      if initSales.isnumeric():
        convCost = (float(spend) / int(initSales)) if int(initSales) > 0 else ''
        if convCost == 0:
          convCost = ''
      else:
        convCost = ''

      if initSales == '0':
        initSales = ''

      hopConv = row['Hop Conversion Rate']
      if hopConv == '0':
        hopConv = ''

      ordConv = row['Initial Order Form Conversion Rate']
      if ordConv == '0':
        ordConv = ''

      netEarn = row['Net Earnings']
      if float(netEarn) > 0:
        epac = float(netEarn) / int(uniqClicks)
        roi = (float(netEarn) - float(spend)) / float(spend)
        roas = (float(netEarn) / float(spend))
      else:
        netEarn = ''
        epac = ''
        roi = ''
        roas = ''

      epc = row['EPC']
      if epc == '0':
        epc = ''

      epo = row['EPO']
      if epo == '0':
        epo = ''

      item = {
               'adId': tid,
               'adName': adName,
               'adAcct': adAcct,
               'copy': copy,
               'creative': creative,
               'header': header,
               'lander': lander,
               'uniqClicks': uniqClicks,
               'uniqHops': uniqHops,
               'uniqOrdImp': uniqOrdImp,
               'initSales': initSales,
               'clickRate': clickRate,
               'ordImpRate': ordImpRate,
               'hopConv': hopConv,
               'ordConv': ordConv,
               'roi': roi,
               'roas': roas,
               'spend': spend,
               'clickCost': clickCost,
               'hopCost': hopCost,
               'ofiCost': ofiCost,
               'convCost': convCost,
               'netEarn': netEarn,
               'epc': epc,
               'epo': epo,
               'epac': epac,
             }

      cbData.append(item)

  return cbData

#def getTotalAll(cbData):
#
#  uniqClicks = 0
#  uniqHops = 0
#  uniqOrdImp = 0
#  initSales = 0
#  spend = float(0)
#
#  for item in cbData:
#    uniqClicks += int(item['uniqClicks'])
#    uniqHops += int(item['uniqHops'])
#    uniqOrdImp += int(item['uniqOrdImp']) if item['uniqOrdImp'] != '' else 0
#    initSales += int(item['initSales']) if item['initSales'] != '' else 0
#    spend += float(item['spend']) if item['spend'] != '' else float(0)
#
#  clickRate = uniqHops / uniqClicks
#  ordImpRate = uniqOrdImp / uniqHops
#  hopConv = initSales / uniqHops
#  ordConv = (initSales / uniqOrdImp) if uniqOrdImp > 0 else 0
#
#  return {
#           'adId': 'all',
#           'adName': '',
#           'adAcct': '',
#           'copy': '',
#           'creative': '',
#           'header': '',
#           'lander': '',
#           'uniqClicks': str(uniqClicks),
#           'uniqHops': str(uniqHops),
#           'uniqOrdImp': str(uniqOrdImp) if uniqOrdImp != 0 else '',
#           'initSales': str(initSales) if initSales != 0 else '',
#           'clickRate': str(clickRate) if clickRate != 0 else '',
#           'ordImpRate': str(ordImpRate) if ordImpRate != 0 else '',
#           'hopConv': str(hopConv) if hopConv != 0 else '',
#           'ordConv': str(ordConv) if ordConv != 0 else '',
#           'spend': str(spend) if spend > 0 else ''
#         }

def getAttributes(cbData):

  attributes = {}
  attributes['all'] = {
        'copys': {},
        'creatives': {},
        'headers': {},
        'landers': {},
        'uniqClicks': 0,
        'uniqHops': 0,
        'uniqOrdImp': 0,
        'initSales': 0,
        'spend': float(0),
        'netEarn': float(0)
      }

  for item in cbData:
    
    attributes['all']['uniqClicks'] += int(item['uniqClicks'])
    attributes['all']['uniqHops'] += int(item['uniqHops'])
    attributes['all']['spend'] += float(item['spend'])
    if item['netEarn'] != '':
      attributes['all']['netEarn'] += float(item['netEarn'])
    if item['uniqOrdImp'] != '':
      attributes['all']['uniqOrdImp'] += int(item['uniqOrdImp'])
    if item['initSales'] != '':
      attributes['all']['initSales'] += int(item['initSales'])

    if not item['copy'] in attributes['all']['copys']:
      attributes['all']['copys'][item['copy']] = {
          'uniqClicks': int(item['uniqClicks']),
          'uniqHops': int(item['uniqHops']),
          'uniqOrdImp': int(item['uniqOrdImp']) if item['uniqOrdImp'] != '' else 0,
          'initSales': int(item['initSales']) if item['initSales'] != '' else 0,
          'spend': float(item['spend']) if item['spend'] != '' else float(0),
          'netEarn': float(item['netEarn']) if item['netEarn'] != '' else float(0)
        }
    else:
      attributes['all']['copys'][item['copy']]['uniqClicks'] += int(item['uniqClicks'])
      attributes['all']['copys'][item['copy']]['uniqHops'] += int(item['uniqHops'])
      attributes['all']['copys'][item['copy']]['spend'] += float(item['spend'])
      if item['netEarn'] != '':
        attributes['all']['copys'][item['copy']]['netEarn'] += float(item['netEarn'])
      if item['uniqOrdImp'] != '':
        attributes['all']['copys'][item['copy']]['uniqOrdImp'] += int(item['uniqOrdImp'])
      if item['initSales'] != '':
        attributes['all']['copys'][item['copy']]['initSales'] += int(item['initSales'])
      
    if not item['creative'] in attributes['all']['creatives']:
      attributes['all']['creatives'][item['creative']] = {
          'uniqClicks': int(item['uniqClicks']),
          'uniqHops': int(item['uniqHops']),
          'uniqOrdImp': int(item['uniqOrdImp']) if item['uniqOrdImp'] != '' else 0,
          'initSales': int(item['initSales']) if item['initSales'] != '' else 0,
          'spend': float(item['spend']) if item['spend'] != '' else float(0),
          'netEarn': float(item['netEarn']) if item['netEarn'] != '' else float(0)
        }
    else:
      attributes['all']['creatives'][item['creative']]['uniqClicks'] += int(item['uniqClicks'])
      attributes['all']['creatives'][item['creative']]['uniqHops'] += int(item['uniqHops'])
      attributes['all']['creatives'][item['creative']]['spend'] += float(item['spend'])
      if item['netEarn'] != '':
        attributes['all']['creatives'][item['creative']]['netEarn'] += float(item['netEarn'])
      if item['uniqOrdImp'] != '':
        attributes['all']['creatives'][item['creative']]['uniqOrdImp'] += int(item['uniqOrdImp'])
      if item['initSales'] != '':
        attributes['all']['creatives'][item['creative']]['initSales'] += int(item['initSales'])
      
    if not item['header'] in attributes['all']['headers']:
      attributes['all']['headers'][item['header']] = {
          'uniqClicks': int(item['uniqClicks']),
          'uniqHops': int(item['uniqHops']),
          'uniqOrdImp': int(item['uniqOrdImp']) if item['uniqOrdImp'] != '' else 0,
          'initSales': int(item['initSales']) if item['initSales'] != '' else 0,
          'spend': float(item['spend']) if item['spend'] != '' else float(0),
          'netEarn': float(item['netEarn']) if item['netEarn'] != '' else float(0)
        }
    else:
      attributes['all']['headers'][item['header']]['uniqClicks'] += int(item['uniqClicks'])
      attributes['all']['headers'][item['header']]['uniqHops'] += int(item['uniqHops'])
      attributes['all']['headers'][item['header']]['spend'] += float(item['spend'])
      if item['netEarn'] != '':
        attributes['all']['headers'][item['header']]['netEarn'] += float(item['netEarn'])
      if item['uniqOrdImp'] != '':
        attributes['all']['headers'][item['header']]['uniqOrdImp'] += int(item['uniqOrdImp'])
      if item['initSales'] != '':
        attributes['all']['headers'][item['header']]['initSales'] += int(item['initSales'])
      
    if not item['lander'] in attributes['all']['landers']:
      attributes['all']['landers'][item['lander']] = {
          'uniqClicks': int(item['uniqClicks']),
          'uniqHops': int(item['uniqHops']),
          'uniqOrdImp': int(item['uniqOrdImp']) if item['uniqOrdImp'] != '' else 0,
          'initSales': int(item['initSales']) if item['initSales'] != '' else 0,
          'spend': float(item['spend']) if item['spend'] != '' else float(0),
          'netEarn': float(item['netEarn']) if item['netEarn'] != '' else float(0)
        }
    else:
      attributes['all']['landers'][item['lander']]['uniqClicks'] += int(item['uniqClicks'])
      attributes['all']['landers'][item['lander']]['uniqHops'] += int(item['uniqHops'])
      attributes['all']['landers'][item['lander']]['spend'] += float(item['spend'])
      if item['netEarn'] != '':
        attributes['all']['landers'][item['lander']]['netEarn'] += float(item['netEarn'])
      if item['uniqOrdImp'] != '':
        attributes['all']['landers'][item['lander']]['uniqOrdImp'] += int(item['uniqOrdImp'])
      if item['initSales'] != '':
        attributes['all']['landers'][item['lander']]['initSales'] += int(item['initSales'])

    if not item['adAcct'] in attributes.keys():
      attributes[item['adAcct']] = {
          'uniqClicks': int(item['uniqClicks']),
          'uniqHops': int(item['uniqHops']),
          'uniqOrdImp': int(item['uniqOrdImp']) if item['uniqOrdImp'] != '' else 0,
          'initSales': int(item['initSales']) if item['initSales'] != '' else 0,
          'spend': float(item['spend']) if item['spend'] != '' else float(0),
          'netEarn': float(item['netEarn']) if item['netEarn'] != '' else float(0),
          'copys': {},
          'creatives': {},
          'headers':   {},
          'landers':   {}
        }
      attributes[item['adAcct']]['copys'][item['copy']] = {
          'uniqClicks': int(item['uniqClicks']),
          'uniqHops': int(item['uniqHops']),
          'uniqOrdImp': int(item['uniqOrdImp']) if item['uniqOrdImp'] != '' else 0,
          'initSales': int(item['initSales']) if item['initSales'] != '' else 0,
          'spend': float(item['spend']) if item['spend'] != '' else float(0),
          'netEarn': float(item['netEarn']) if item['netEarn'] != '' else float(0),
        }
      attributes[item['adAcct']]['creatives'][item['creative']] = {
          'uniqClicks': int(item['uniqClicks']),
          'uniqHops': int(item['uniqHops']),
          'uniqOrdImp': int(item['uniqOrdImp']) if item['uniqOrdImp'] != '' else 0,
          'initSales': int(item['initSales']) if item['initSales'] != '' else 0,
          'spend': float(item['spend']) if item['spend'] != '' else float(0),
          'netEarn': float(item['netEarn']) if item['netEarn'] != '' else float(0),
        }
      attributes[item['adAcct']]['headers'][item['header']] = {
          'uniqClicks': int(item['uniqClicks']),
          'uniqHops': int(item['uniqHops']),
          'uniqOrdImp': int(item['uniqOrdImp']) if item['uniqOrdImp'] != '' else 0,
          'initSales': int(item['initSales']) if item['initSales'] != '' else 0,
          'spend': float(item['spend']) if item['spend'] != '' else float(0),
          'netEarn': float(item['netEarn']) if item['netEarn'] != '' else float(0),
        }
      attributes[item['adAcct']]['landers'][item['lander']] = {
          'uniqClicks': int(item['uniqClicks']),
          'uniqHops': int(item['uniqHops']),
          'uniqOrdImp': int(item['uniqOrdImp']) if item['uniqOrdImp'] != '' else 0,
          'initSales': int(item['initSales']) if item['initSales'] != '' else 0,
          'spend': float(item['spend']) if item['spend'] != '' else float(0),
          'netEarn': float(item['netEarn']) if item['netEarn'] != '' else float(0),
        }
    else:
      attributes[item['adAcct']]['uniqClicks'] += int(item['uniqClicks'])
      attributes[item['adAcct']]['uniqHops'] += int(item['uniqHops'])
      attributes[item['adAcct']]['spend'] += float(item['spend'])
      if item['netEarn'] != '':
        attributes[item['adAcct']]['netEarn'] += float(item['netEarn'])
      if item['uniqOrdImp'] != '':
        attributes[item['adAcct']]['uniqOrdImp'] += int(item['uniqOrdImp'])
      if item['initSales'] != '':
        attributes[item['adAcct']]['initSales'] += int(item['initSales'])

      if not item['copy'] in attributes[item['adAcct']]['copys']:
        attributes[item['adAcct']]['copys'][item['copy']] = {
            'uniqClicks': int(item['uniqClicks']),
            'uniqHops': int(item['uniqHops']),
            'uniqOrdImp': int(item['uniqOrdImp']) if item['uniqOrdImp'] != '' else 0,
            'initSales': int(item['initSales']) if item['initSales'] != '' else 0,
            'spend': float(item['spend']) if item['spend'] != '' else float(0),
            'netEarn': float(item['netEarn']) if item['netEarn'] != '' else float(0),
          }
      else:
        attributes[item['adAcct']]['copys'][item['copy']]['uniqClicks'] += int(item['uniqClicks'])
        attributes[item['adAcct']]['copys'][item['copy']]['uniqHops'] += int(item['uniqHops'])
        attributes[item['adAcct']]['copys'][item['copy']]['spend'] += float(item['spend'])
        if item['netEarn'] != '':
          attributes[item['adAcct']]['copys'][item['copy']]['netEarn'] += float(item['netEarn'])
        if item['uniqOrdImp'] != '':
          attributes[item['adAcct']]['copys'][item['copy']]['uniqOrdImp'] += int(item['uniqOrdImp'])
        if item['initSales'] != '':
          attributes[item['adAcct']]['copys'][item['copy']]['initSales'] += int(item['initSales'])
 
      if not item['creative'] in attributes[item['adAcct']]['creatives'].keys():
        attributes[item['adAcct']]['creatives'][item['creative']] = {
            'uniqClicks': int(item['uniqClicks']),
            'uniqHops': int(item['uniqHops']),
            'uniqOrdImp': int(item['uniqOrdImp']) if item['uniqOrdImp'] != '' else 0,
            'initSales': int(item['initSales']) if item['initSales'] != '' else 0,
            'spend': float(item['spend']) if item['spend'] != '' else float(0),
            'netEarn': float(item['netEarn']) if item['netEarn'] != '' else float(0),
          }
      else:
        attributes[item['adAcct']]['creatives'][item['creative']]['uniqClicks'] += int(item['uniqClicks'])
        attributes[item['adAcct']]['creatives'][item['creative']]['uniqHops'] += int(item['uniqHops'])
        attributes[item['adAcct']]['creatives'][item['creative']]['spend'] += float(item['spend'])
        if item['netEarn'] != '':
          attributes[item['adAcct']]['creatives'][item['creative']]['netEarn'] += float(item['netEarn'])
        if item['uniqOrdImp'] != '':
          attributes[item['adAcct']]['creatives'][item['creative']]['uniqOrdImp'] += int(item['uniqOrdImp'])
        if item['initSales'] != '':
          attributes[item['adAcct']]['creatives'][item['creative']]['initSales'] += int(item['initSales'])
 
      if not item['header'] in attributes[item['adAcct']]['headers']:
        attributes[item['adAcct']]['headers'][item['header']] = {
            'uniqClicks': int(item['uniqClicks']),
            'uniqHops': int(item['uniqHops']),
            'uniqOrdImp': int(item['uniqOrdImp']) if item['uniqOrdImp'] != '' else 0,
            'initSales': int(item['initSales']) if item['initSales'] != '' else 0,
            'spend': float(item['spend']) if item['spend'] != '' else float(0),
            'netEarn': float(item['netEarn']) if item['netEarn'] != '' else float(0),
          }
      else:
        attributes[item['adAcct']]['headers'][item['header']]['uniqClicks'] += int(item['uniqClicks'])
        attributes[item['adAcct']]['headers'][item['header']]['uniqHops'] += int(item['uniqHops'])
        attributes[item['adAcct']]['headers'][item['header']]['spend'] += float(item['spend'])
        if item['netEarn'] != '':
          attributes[item['adAcct']]['headers'][item['header']]['netEarn'] += float(item['netEarn'])
        if item['uniqOrdImp'] != '':
          attributes[item['adAcct']]['headers'][item['header']]['uniqOrdImp'] += int(item['uniqOrdImp'])
        if item['initSales'] != '':
          attributes[item['adAcct']]['headers'][item['header']]['initSales'] += int(item['initSales'])
 
      if not item['lander'] in attributes[item['adAcct']]['landers']:
        attributes[item['adAcct']]['landers'][item['lander']] = {
            'uniqClicks': int(item['uniqClicks']),
            'uniqHops': int(item['uniqHops']),
            'uniqOrdImp': int(item['uniqOrdImp']) if item['uniqOrdImp'] != '' else 0,
            'initSales': int(item['initSales']) if item['initSales'] != '' else 0,
            'spend': float(item['spend']) if item['spend'] != '' else float(0),
            'netEarn': float(item['netEarn']) if item['netEarn'] != '' else float(0),
          }
      else:
        attributes[item['adAcct']]['landers'][item['lander']]['uniqClicks'] += int(item['uniqClicks'])
        attributes[item['adAcct']]['landers'][item['lander']]['uniqHops'] += int(item['uniqHops'])
        attributes[item['adAcct']]['landers'][item['lander']]['spend'] += float(item['spend'])
        if item['netEarn'] != '':
          attributes[item['adAcct']]['landers'][item['lander']]['netEarn'] += float(item['netEarn'])
        if item['uniqOrdImp'] != '':
          attributes[item['adAcct']]['landers'][item['lander']]['uniqOrdImp'] += int(item['uniqOrdImp'])
        if item['initSales'] != '':
          attributes[item['adAcct']]['landers'][item['lander']]['initSales'] += int(item['initSales'])

  return attributes

def makeAttribRows(attributes):

  resData = []

  uniqClicks = attributes['all']['uniqClicks']
  uniqHops = attributes['all']['uniqHops']
  uniqOrdImp = attributes['all']['uniqOrdImp']
  initSales = attributes['all']['initSales']
  spend = attributes['all']['spend']
  clickRate = (uniqHops / uniqClicks) if uniqClicks > 0 else 0
  ordImpRate = (uniqOrdImp / uniqHops) if uniqOrdImp > 0 else 0
  hopConv = initSales / uniqHops
  ordConv = (initSales / uniqOrdImp) if uniqOrdImp > 0 else 0
  clickCost = (spend / uniqClicks) if uniqClicks > 0 else 0
  hopCost = spend / uniqHops
  ofiCost = (spend / uniqOrdImp) if uniqOrdImp > 0 else 0
  convCost = (spend / initSales) if initSales > 0 else 0
  netEarn = attributes['all']['netEarn']
  epc = (netEarn / uniqHops) if initSales > 0 else 0
  epo = (netEarn / initSales) if initSales > 0 else 0
  epac = (netEarn / uniqClicks) if initSales > 0 else 0
  roi = ((netEarn - spend) / spend) if initSales > 0 else 0
  roas = (netEarn / spend) if initSales > 0 else 0
    
  resData.append({
      'adId': 'Total',
      'adName': '',
      'adAcct': 'all',
      'copy': '',
      'creative': '',
      'header': '',
      'lander': '',
      'uniqClicks': str(uniqClicks),
      'uniqHops': str(uniqHops),
      'uniqOrdImp': str(uniqOrdImp) if uniqOrdImp != 0 else '',
      'initSales': str(initSales) if initSales != 0 else '',
      'clickRate': str(clickRate) if clickRate != 0 else '',
      'ordImpRate': str(ordImpRate) if ordImpRate != 0 else '',
      'hopConv': str(hopConv) if hopConv != 0 else '',
      'ordConv': str(ordConv) if ordConv != 0 else '',
      'roi': str(roi) if not roi == 0 else '',
      'roas': str(roas) if not roas == 0 else '',
      'spend': str(spend) if spend > 0 else '',
      'clickCost': str(clickCost) if clickCost > 0 else '',
      'hopCost': str(hopCost) if hopCost > 0 else '',
      'ofiCost': str(ofiCost) if ofiCost > 0 else '',
      'convCost': str(convCost) if convCost > 0 else '',
      'netEarn': str(netEarn) if netEarn > 0 else '',
      'epc': str(epc) if epc > 0 else '',
      'epo': str(epo) if epo > 0 else '',
      'epac': str(epac) if epac > 0 else '',
    })

  copys = list(attributes['all']['copys'].keys())
  if len(copys) > 1:
    for copy in copys:
      uniqClicks = attributes['all']['copys'][copy]['uniqClicks']
      uniqHops = attributes['all']['copys'][copy]['uniqHops']
      uniqOrdImp = attributes['all']['copys'][copy]['uniqOrdImp']
      initSales = attributes['all']['copys'][copy]['initSales']
      spend = attributes['all']['copys'][copy]['spend']
      clickRate = (uniqHops / uniqClicks) if uniqClicks > 0 else 0
      ordImpRate = (uniqOrdImp / uniqHops) if uniqOrdImp > 0 else 0
      hopConv = initSales / uniqHops
      ordConv = (initSales / uniqOrdImp) if uniqOrdImp > 0 else 0
      clickCost = (spend / uniqClicks) if uniqClicks > 0 else 0
      hopCost = spend / uniqHops
      ofiCost = (spend / uniqOrdImp) if uniqOrdImp > 0 else 0
      convCost = (spend / initSales) if initSales > 0 else 0
      netEarn = attributes['all']['copys'][copy]['netEarn']
      epc = (netEarn / uniqHops) if initSales > 0 else 0
      epo = (netEarn / initSales) if initSales > 0 else 0
      epac = (netEarn / uniqClicks) if initSales > 0 else 0
      roi = ((netEarn - spend) / spend) if initSales > 0 else 0
      roas = (netEarn / spend) if initSales > 0 else 0

      resData.append({
          'adId': '',
          'adName': '',
          'adAcct': 'all',
          'copy': copy,
          'creative': '',
          'header': '',
          'lander': '',
          'uniqClicks': str(uniqClicks),
          'uniqHops': str(uniqHops),
          'uniqOrdImp': str(uniqOrdImp) if uniqOrdImp != 0 else '',
          'initSales': str(initSales) if initSales != 0 else '',
          'clickRate': str(clickRate) if clickRate != 0 else '',
          'ordImpRate': str(ordImpRate) if ordImpRate != 0 else '',
          'hopConv': str(hopConv) if hopConv != 0 else '',
          'ordConv': str(ordConv) if ordConv != 0 else '',
          'roi': str(roi) if not roi == 0 else '',
          'roas': str(roas) if not roas == 0 else '',
          'spend': str(spend) if spend > 0 else '',
          'clickCost': str(clickCost) if clickCost > 0 else '',
          'hopCost': str(hopCost) if hopCost > 0 else '',
          'ofiCost': str(ofiCost) if ofiCost > 0 else '',
          'convCost': str(convCost) if convCost > 0 else '',
          'netEarn': str(netEarn) if netEarn > 0 else '',
          'epc': str(epc) if epc > 0 else '',
          'epo': str(epo) if epo > 0 else '',
          'epac': str(epac) if epac > 0 else '',
        })

  creatives = list(attributes['all']['creatives'].keys())
  if len(creatives) > 1:
    for creative in creatives:
      uniqClicks = attributes['all']['creatives'][creative]['uniqClicks']
      uniqHops = attributes['all']['creatives'][creative]['uniqHops']
      uniqOrdImp = attributes['all']['creatives'][creative]['uniqOrdImp']
      initSales = attributes['all']['creatives'][creative]['initSales']
      spend = attributes['all']['creatives'][creative]['spend']
      clickRate = (uniqHops / uniqClicks) if uniqClicks > 0 else 0
      ordImpRate = (uniqOrdImp / uniqHops) if uniqOrdImp > 0 else 0
      hopConv = initSales / uniqHops
      ordConv = (initSales / uniqOrdImp) if uniqOrdImp > 0 else 0
      clickCost = (spend / uniqClicks) if uniqClicks > 0 else 0
      hopCost = spend / uniqHops
      ofiCost = (spend / uniqOrdImp) if uniqOrdImp > 0 else 0
      convCost = (spend / initSales) if initSales > 0 else 0
      netEarn = attributes['all']['creatives'][creative]['netEarn']
      epc = (netEarn / uniqHops) if initSales > 0 else 0
      epo = (netEarn / initSales) if initSales > 0 else 0
      epac = (netEarn / uniqClicks) if initSales > 0 else 0
      roi = ((netEarn - spend) / spend) if initSales > 0 else 0
      roas = (netEarn / spend) if initSales > 0 else 0

      resData.append({
          'adId': '',
          'adName': '',
          'adAcct': 'all',
          'creative': creative,
          'header': '',
          'lander': '',
          'uniqClicks': str(uniqClicks),
          'uniqHops': str(uniqHops),
          'uniqOrdImp': str(uniqOrdImp) if uniqOrdImp != 0 else '',
          'initSales': str(initSales) if initSales != 0 else '',
          'clickRate': str(clickRate) if clickRate != 0 else '',
          'ordImpRate': str(ordImpRate) if ordImpRate != 0 else '',
          'hopConv': str(hopConv) if hopConv != 0 else '',
          'ordConv': str(ordConv) if ordConv != 0 else '',
          'roi': str(roi) if not roi == 0 else '',
          'roas': str(roas) if not roas == 0 else '',
          'spend': str(spend) if spend > 0 else '',
          'clickCost': str(clickCost) if clickCost > 0 else '',
          'hopCost': str(hopCost) if hopCost > 0 else '',
          'ofiCost': str(ofiCost) if ofiCost > 0 else '',
          'convCost': str(convCost) if convCost > 0 else '',
          'netEarn': str(netEarn) if netEarn > 0 else '',
          'epc': str(epc) if epc > 0 else '',
          'epo': str(epo) if epo > 0 else '',
          'epac': str(epac) if epac > 0 else '',
        })

  headers = list(attributes['all']['headers'].keys())
  if len(headers) > 1:
    for header in headers:
      uniqClicks = attributes['all']['headers'][header]['uniqClicks']
      uniqHops = attributes['all']['headers'][header]['uniqHops']
      uniqOrdImp = attributes['all']['headers'][header]['uniqOrdImp']
      initSales = attributes['all']['headers'][header]['initSales']
      spend = attributes['all']['headers'][header]['spend']
      clickRate = (uniqHops / uniqClicks) if uniqClicks > 0 else 0
      ordImpRate = (uniqOrdImp / uniqHops) if uniqOrdImp > 0 else 0
      hopConv = initSales / uniqHops
      ordConv = (initSales / uniqOrdImp) if uniqOrdImp > 0 else 0
      clickCost = (spend / uniqClicks) if uniqClicks > 0 else 0
      hopCost = spend / uniqHops
      ofiCost = (spend / uniqOrdImp) if uniqOrdImp > 0 else 0
      convCost = (spend / initSales) if initSales > 0 else 0
      netEarn = attributes['all']['headers'][header]['netEarn']
      epc = (netEarn / uniqHops) if initSales > 0 else 0
      epo = (netEarn / initSales) if initSales > 0 else 0
      epac = (netEarn / uniqClicks) if initSales > 0 else 0
      roi = ((netEarn - spend) / spend) if initSales > 0 else 0
      roas = (netEarn / spend) if initSales > 0 else 0

      resData.append({
          'adId': '',
          'adName': '',
          'adAcct': 'all',
          'creative': '',
          'header': header,
          'lander': '',
          'uniqClicks': str(uniqClicks),
          'uniqHops': str(uniqHops),
          'uniqOrdImp': str(uniqOrdImp) if uniqOrdImp != 0 else '',
          'initSales': str(initSales) if initSales != 0 else '',
          'clickRate': str(clickRate) if clickRate != 0 else '',
          'ordImpRate': str(ordImpRate) if ordImpRate != 0 else '',
          'hopConv': str(hopConv) if hopConv != 0 else '',
          'ordConv': str(ordConv) if ordConv != 0 else '',
          'roi': str(roi) if not roi == 0 else '',
          'roas': str(roas) if not roas == 0 else '',
          'spend': str(spend) if spend > 0 else '',
          'clickCost': str(clickCost) if clickCost > 0 else '',
          'hopCost': str(hopCost) if hopCost > 0 else '',
          'ofiCost': str(ofiCost) if ofiCost > 0 else '',
          'convCost': str(convCost) if convCost > 0 else '',
          'netEarn': str(netEarn) if netEarn > 0 else '',
          'epc': str(epc) if epc > 0 else '',
          'epo': str(epo) if epo > 0 else '',
          'epac': str(epac) if epac > 0 else '',
        })

  landers = list(attributes['all']['landers'].keys())
  if len(landers) > 1:
    for lander in landers:
      uniqClicks = attributes['all']['landers'][lander]['uniqClicks']
      uniqHops = attributes['all']['landers'][lander]['uniqHops']
      uniqOrdImp = attributes['all']['landers'][lander]['uniqOrdImp']
      initSales = attributes['all']['landers'][lander]['initSales']
      spend = attributes['all']['landers'][lander]['spend']
      clickRate = (uniqHops / uniqClicks) if uniqClicks > 0 else 0
      ordImpRate = (uniqOrdImp / uniqHops) if uniqOrdImp > 0 else 0
      hopConv = initSales / uniqHops
      ordConv = (initSales / uniqOrdImp) if uniqOrdImp > 0 else 0
      clickCost = (spend / uniqClicks) if uniqClicks > 0 else 0
      hopCost = spend / uniqHops
      ofiCost = (spend / uniqOrdImp) if uniqOrdImp > 0 else 0
      convCost = (spend / initSales) if initSales > 0 else 0
      netEarn = attributes['all']['landers'][lander]['netEarn']
      epc = (netEarn / uniqHops) if initSales > 0 else 0
      epo = (netEarn / initSales) if initSales > 0 else 0
      epac = (netEarn / uniqClicks) if initSales > 0 else 0
      roi = ((netEarn - spend) / spend) if initSales > 0 else 0
      roas = (netEarn / spend) if initSales > 0 else 0

      resData.append({
          'adId': '',
          'adName': '',
          'adAcct': 'all',
          'creative': '',
          'header': '',
          'lander': lander,
          'uniqClicks': str(uniqClicks),
          'uniqHops': str(uniqHops),
          'uniqOrdImp': str(uniqOrdImp) if uniqOrdImp != 0 else '',
          'initSales': str(initSales) if initSales != 0 else '',
          'clickRate': str(clickRate) if clickRate != 0 else '',
          'ordImpRate': str(ordImpRate) if ordImpRate != 0 else '',
          'hopConv': str(hopConv) if hopConv != 0 else '',
          'ordConv': str(ordConv) if ordConv != 0 else '',
          'roi': str(roi) if not roi == 0 else '',
          'roas': str(roas) if not roas == 0 else '',
          'spend': str(spend) if spend > 0 else '',
          'clickCost': str(clickCost) if clickCost > 0 else '',
          'hopCost': str(hopCost) if hopCost > 0 else '',
          'ofiCost': str(ofiCost) if ofiCost > 0 else '',
          'convCost': str(convCost) if convCost > 0 else '',
          'netEarn': str(netEarn) if netEarn > 0 else '',
          'epc': str(epc) if epc > 0 else '',
          'epo': str(epo) if epo > 0 else '',
          'epac': str(epac) if epac > 0 else '',
        })

  adAccts = list(attributes.keys())
  if len(adAccts[1:]) > 1:
    for adAcct in adAccts[1:]:
      uniqClicks = attributes[adAcct]['uniqClicks']
      uniqHops = attributes[adAcct]['uniqHops']
      uniqOrdImp = attributes[adAcct]['uniqOrdImp']
      initSales = attributes[adAcct]['initSales']
      spend = attributes[adAcct]['spend']
      clickRate = (uniqHops / uniqClicks) if uniqClicks > 0 else 0
      ordImpRate = (uniqOrdImp / uniqHops) if uniqOrdImp > 0 else 0
      hopConv = initSales / uniqHops
      ordConv = (initSales / uniqOrdImp) if uniqOrdImp > 0 else 0
      clickCost = (spend / uniqClicks) if uniqClicks > 0 else 0
      hopCost = spend / uniqHops
      ofiCost = (spend / uniqOrdImp) if uniqOrdImp > 0 else 0
      convCost = (spend / initSales) if initSales > 0 else 0
      netEarn = attributes[adAcct]['netEarn']
      epc = (netEarn / uniqHops) if initSales > 0 else 0
      epo = (netEarn / initSales) if initSales > 0 else 0
      epac = (netEarn / uniqClicks) if initSales > 0 else 0
      roi = ((netEarn - spend) / spend) if initSales > 0 else 0
      roas = (netEarn / spend) if initSales > 0 else 0
    
      resData.append({
          'adId': 'Total',
          'adName': '',
          'adAcct': adAcct,
          'copy': '',
          'creative': '',
          'header': '',
          'lander': '',
          'uniqClicks': str(uniqClicks),
          'uniqHops': str(uniqHops),
          'uniqOrdImp': str(uniqOrdImp) if uniqOrdImp != 0 else '',
          'initSales': str(initSales) if initSales != 0 else '',
          'clickRate': str(clickRate) if clickRate != 0 else '',
          'ordImpRate': str(ordImpRate) if ordImpRate != 0 else '',
          'hopConv': str(hopConv) if hopConv != 0 else '',
          'ordConv': str(ordConv) if ordConv != 0 else '',
          'roi': str(roi) if not roi == 0 else '',
          'roas': str(roas) if not roas == 0 else '',
          'spend': str(spend) if spend > 0 else '',
          'clickCost': str(clickCost) if clickCost > 0 else '',
          'hopCost': str(hopCost) if hopCost > 0 else '',
          'ofiCost': str(ofiCost) if ofiCost > 0 else '',
          'convCost': str(convCost) if convCost > 0 else '',
          'netEarn': str(netEarn) if netEarn > 0 else '',
          'epc': str(epc) if epc > 0 else '',
          'epo': str(epo) if epo > 0 else '',
          'epac': str(epac) if epac > 0 else '',
        })

      copys = list(attributes[adAcct]['copys'].keys())
      if len(copys) > 1:
        for copy in copys:
          uniqClicks = attributes[adAcct]['copys'][copy]['uniqClicks']
          uniqHops = attributes[adAcct]['copys'][copy]['uniqHops']
          uniqOrdImp = attributes[adAcct]['copys'][copy]['uniqOrdImp']
          initSales = attributes[adAcct]['copys'][copy]['initSales']
          spend = attributes[adAcct]['copys'][copy]['spend']
          clickRate = (uniqHops / uniqClicks) if uniqClicks > 0 else 0
          ordImpRate = (uniqOrdImp / uniqHops) if uniqOrdImp > 0 else 0
          hopConv = initSales / uniqHops
          ordConv = (initSales / uniqOrdImp) if uniqOrdImp > 0 else 0
          clickCost = (spend / uniqClicks) if uniqClicks > 0 else 0
          hopCost = spend / uniqHops
          ofiCost = (spend / uniqOrdImp) if uniqOrdImp > 0 else 0
          convCost = (spend / initSales) if initSales > 0 else 0
          netEarn = attributes[adAcct]['copys'][copy]['netEarn']
          epc = (netEarn / uniqHops) if initSales > 0 else 0
          epo = (netEarn / initSales) if initSales > 0 else 0
          epac = (netEarn / uniqClicks) if initSales > 0 else 0
          roi = ((netEarn - spend) / spend) if initSales > 0 else 0
          roas = (netEarn / spend) if initSales > 0 else 0
    
          resData.append({
              'adId': '',
              'adName': '',
              'adAcct': adAcct,
              'copy': copy,
              'creative': '',
              'header': '',
              'lander': '',
              'uniqClicks': str(uniqClicks),
              'uniqHops': str(uniqHops),
              'uniqOrdImp': str(uniqOrdImp) if uniqOrdImp != 0 else '',
              'initSales': str(initSales) if initSales != 0 else '',
              'clickRate': str(clickRate) if clickRate != 0 else '',
              'ordImpRate': str(ordImpRate) if ordImpRate != 0 else '',
              'hopConv': str(hopConv) if hopConv != 0 else '',
              'ordConv': str(ordConv) if ordConv != 0 else '',
              'roi': str(roi) if not roi == 0 else '',
              'roas': str(roas) if not roas == 0 else '',
              'spend': str(spend) if spend > 0 else '',
              'clickCost': str(clickCost) if clickCost > 0 else '',
              'hopCost': str(hopCost) if hopCost > 0 else '',
              'ofiCost': str(ofiCost) if ofiCost > 0 else '',
              'convCost': str(convCost) if convCost > 0 else '',
              'netEarn': str(netEarn) if netEarn > 0 else '',
              'epc': str(epc) if epc > 0 else '',
              'epo': str(epo) if epo > 0 else '',
              'epac': str(epac) if epac > 0 else '',
            })

      creatives = list(attributes[adAcct]['creatives'].keys())
      if len(creatives) > 1:
        for creative in creatives:
          uniqClicks = attributes[adAcct]['creatives'][creative]['uniqClicks']
          uniqHops = attributes[adAcct]['creatives'][creative]['uniqHops']
          uniqOrdImp = attributes[adAcct]['creatives'][creative]['uniqOrdImp']
          initSales = attributes[adAcct]['creatives'][creative]['initSales']
          spend = attributes[adAcct]['creatives'][creative]['spend']
          clickRate = (uniqHops / uniqClicks) if uniqClicks > 0 else 0
          ordImpRate = (uniqOrdImp / uniqHops) if uniqOrdImp > 0 else 0
          hopConv = initSales / uniqHops
          ordConv = (initSales / uniqOrdImp) if uniqOrdImp > 0 else 0
          clickCost = (spend / uniqClicks) if uniqClicks > 0 else 0
          hopCost = spend / uniqHops
          ofiCost = (spend / uniqOrdImp) if uniqOrdImp > 0 else 0
          convCost = (spend / initSales) if initSales > 0 else 0
          netEarn = attributes[adAcct]['creatives'][creative]['netEarn']
          epc = (netEarn / uniqHops) if initSales > 0 else 0
          epo = (netEarn / initSales) if initSales > 0 else 0
          epac = (netEarn / uniqClicks) if initSales > 0 else 0
          roi = ((netEarn - spend) / spend) if initSales > 0 else 0
          roas = (netEarn / spend) if initSales > 0 else 0
    
          resData.append({
              'adId': '',
              'adName': '',
              'adAcct': adAcct,
              'copy': '',
              'creative': creative,
              'header': '',
              'lander': '',
              'uniqClicks': str(uniqClicks),
              'uniqHops': str(uniqHops),
              'uniqOrdImp': str(uniqOrdImp) if uniqOrdImp != 0 else '',
              'initSales': str(initSales) if initSales != 0 else '',
              'clickRate': str(clickRate) if clickRate != 0 else '',
              'ordImpRate': str(ordImpRate) if ordImpRate != 0 else '',
              'hopConv': str(hopConv) if hopConv != 0 else '',
              'ordConv': str(ordConv) if ordConv != 0 else '',
              'roi': str(roi) if not roi == 0 else '',
              'roas': str(roas) if not roas == 0 else '',
              'spend': str(spend) if spend > 0 else '',
              'clickCost': str(clickCost) if clickCost > 0 else '',
              'hopCost': str(hopCost) if hopCost > 0 else '',
              'ofiCost': str(ofiCost) if ofiCost > 0 else '',
              'convCost': str(convCost) if convCost > 0 else '',
              'netEarn': str(netEarn) if netEarn > 0 else '',
              'epc': str(epc) if epc > 0 else '',
              'epo': str(epo) if epo > 0 else '',
              'epac': str(epac) if epac > 0 else '',
            })

      headers = list(attributes[adAcct]['headers'].keys())
      if len(headers) > 1:
        for header in headers:
          uniqClicks = attributes[adAcct]['headers'][header]['uniqClicks']
          uniqHops = attributes[adAcct]['headers'][header]['uniqHops']
          uniqOrdImp = attributes[adAcct]['headers'][header]['uniqOrdImp']
          initSales = attributes[adAcct]['headers'][header]['initSales']
          spend = attributes[adAcct]['headers'][header]['spend']
          clickRate = (uniqHops / uniqClicks) if uniqClicks > 0 else 0
          ordImpRate = (uniqOrdImp / uniqHops) if uniqOrdImp > 0 else 0
          hopConv = initSales / uniqHops
          ordConv = (initSales / uniqOrdImp) if uniqOrdImp > 0 else 0
          clickCost = (spend / uniqClicks) if uniqClicks > 0 else 0
          hopCost = spend / uniqHops
          ofiCost = (spend / uniqOrdImp) if uniqOrdImp > 0 else 0
          convCost = (spend / initSales) if initSales > 0 else 0
          netEarn = attributes[adAcct]['headers'][header]['netEarn']
          epc = (netEarn / uniqHops) if initSales > 0 else 0
          epo = (netEarn / initSales) if initSales > 0 else 0
          epac = (netEarn / uniqClicks) if initSales > 0 else 0
          roi = ((netEarn - spend) / spend) if initSales > 0 else 0
          roas = (netEarn / spend) if initSales > 0 else 0
    
          resData.append({
              'adId': '',
              'adName': '',
              'adAcct': adAcct,
              'copy': '',
              'creative': '',
              'header': header,
              'lander': '',
              'uniqClicks': str(uniqClicks),
              'uniqHops': str(uniqHops),
              'uniqOrdImp': str(uniqOrdImp) if uniqOrdImp != 0 else '',
              'initSales': str(initSales) if initSales != 0 else '',
              'clickRate': str(clickRate) if clickRate != 0 else '',
              'ordImpRate': str(ordImpRate) if ordImpRate != 0 else '',
              'hopConv': str(hopConv) if hopConv != 0 else '',
              'ordConv': str(ordConv) if ordConv != 0 else '',
              'roi': str(roi) if not roi == 0 else '',
              'roas': str(roas) if not roas == 0 else '',
              'spend': str(spend) if spend > 0 else '',
              'clickCost': str(clickCost) if clickCost > 0 else '',
              'hopCost': str(hopCost) if hopCost > 0 else '',
              'ofiCost': str(ofiCost) if ofiCost > 0 else '',
              'convCost': str(convCost) if convCost > 0 else '',
              'netEarn': str(netEarn) if netEarn > 0 else '',
              'epc': str(epc) if epc > 0 else '',
              'epo': str(epo) if epo > 0 else '',
              'epac': str(epac) if epac > 0 else '',
            })

      landers = list(attributes[adAcct]['landers'].keys())
      if len(landers) > 1:
        for lander in landers:
          uniqClicks = attributes[adAcct]['landers'][lander]['uniqClicks']
          uniqHops = attributes[adAcct]['landers'][lander]['uniqHops']
          uniqOrdImp = attributes[adAcct]['landers'][lander]['uniqOrdImp']
          initSales = attributes[adAcct]['landers'][lander]['initSales']
          spend = attributes[adAcct]['landers'][lander]['spend']
          clickRate = (uniqHops / uniqClicks) if uniqClicks > 0 else 0
          ordImpRate = (uniqOrdImp / uniqHops) if uniqOrdImp > 0 else 0
          hopConv = initSales / uniqHops
          ordConv = (initSales / uniqOrdImp) if uniqOrdImp > 0 else 0
          clickCost = (spend / uniqClicks) if uniqClicks > 0 else 0
          hopCost = spend / uniqHops
          ofiCost = (spend / uniqOrdImp) if uniqOrdImp > 0 else 0
          convCost = (spend / initSales) if initSales > 0 else 0
          netEarn = attributes[adAcct]['landers'][lander]['netEarn']
          epc = (netEarn / uniqHops) if initSales > 0 else 0
          epo = (netEarn / initSales) if initSales > 0 else 0
          epac = (netEarn / uniqClicks) if initSales > 0 else 0
          roi = ((netEarn - spend) / spend) if initSales > 0 else 0
          roas = (netEarn / spend) if initSales > 0 else 0
    
          resData.append({
              'adId': '',
              'adName': '',
              'adAcct': adAcct,
              'copy': '',
              'creative': '',
              'header': '',
              'lander': lander,
              'uniqClicks': str(uniqClicks),
              'uniqHops': str(uniqHops),
              'uniqOrdImp': str(uniqOrdImp) if uniqOrdImp != 0 else '',
              'initSales': str(initSales) if initSales != 0 else '',
              'clickRate': str(clickRate) if clickRate != 0 else '',
              'ordImpRate': str(ordImpRate) if ordImpRate != 0 else '',
              'hopConv': str(hopConv) if hopConv != 0 else '',
              'ordConv': str(ordConv) if ordConv != 0 else '',
              'roi': str(roi) if not roi == 0 else '',
              'roas': str(roas) if not roas == 0 else '',
              'spend': str(spend) if spend > 0 else '',
              'clickCost': str(clickCost) if clickCost > 0 else '',
              'hopCost': str(hopCost) if hopCost > 0 else '',
              'ofiCost': str(ofiCost) if ofiCost > 0 else '',
              'convCost': str(convCost) if convCost > 0 else '',
              'netEarn': str(netEarn) if netEarn > 0 else '',
              'epc': str(epc) if epc > 0 else '',
              'epo': str(epo) if epo > 0 else '',
              'epac': str(epac) if epac > 0 else '',
            })

  return resData

def createCsv(resData, tag):

  with open('fileout_' + tag + '.csv', 'w') as csvfile:
    fieldnames = list(resData[0].keys())
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

    writer.writeheader()
    writer.writerow({'adId': tag})
    for row in resData:
      writer.writerow(row)

  return True

def findFiles(tag):

  fileList = {
               'tag': '',
               'cb': []
             }

  files = list(filter(os.path.isfile, glob.glob('./' + "cb_*.csv")))
  files.sort(key=os.path.getctime, reverse=True)

  if tag == '':
    tag = files[0].split('/')[1].split('.')[0].split('_')[1]
  print(tag)
  fileList['tag'] = tag

  files = list(filter(os.path.isfile, glob.glob('./' + "cb_" + tag + "*.csv")))

  for file in files:
    if file.split('/')[1].split('.')[0].split('_')[0] == 'cb':
      fileList['cb'].append(file)

  if not len(fileList['cb']) > 0:
    print('No ClickBank file detected', file=sys.stderr)
    sys.exit(1)

  if len(fileList['cb']) > 1:
    print('Conflicting ClickBank files detected', file=sys.stderr)
    sys.exit(1)

  return fileList

def main(parameters):

  resData = []

  if 'tag' in parameters.keys():
    tag = parameters['tag']
  else:
    tag = ''

  fileList = findFiles(tag)

  fbData = getFbData(fileList['tag'])
  cbData = getCbData(fileList['cb'], fbData)

  resData.extend(cbData)
  resData.extend(makeAttribRows(getAttributes(cbData)))

  createCsv(resData, fileList['tag'])

  return True

if __name__ == '__main__':

  if len(sys.argv) > 1:
    tag = sys.argv[1]
  else:
    tag = ''

  parameters = {
                 'tag': tag
               }

  result = main(parameters)

