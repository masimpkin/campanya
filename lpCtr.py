#!/usr/bin/env python3

import csv, json
import requests
import os, glob, sys, re
from datetime import datetime, timedelta

from facebook_business.api import FacebookAdsApi
from facebook_business.adobjects.adaccount import AdAccount
from facebook_business.adobjects.adaccountuser import AdAccountUser
from facebook_business.adobjects.campaign import Campaign as AdCampaign
from facebook_business.adobjects.adsinsights import AdsInsights
import os

app_id = os.environ["FACEBOOK_APP_ID"]
app_secret = os.environ["FACEBOOK_APP_SECRET"]
access_token = os.environ["FACEBOOK_ACCESS_TOKEN"]
adaccount_ids = [
    account_id.strip()
    for account_id in os.environ["FACEBOOK_AD_ACCOUNT_IDS"].split(",")
    if account_id.strip()
]

cbBaseUrl = 'https://api.clickbank.com/rest/1.3'
cbTracking = '/analytics/affiliate/tracking_id'
cbApiKey = os.environ["CLICKBANK_API_KEY"]

def mergeCbFbData(cbData, fbData):

  cbfbData = []

  for item in cbData:
    tid = item['adId']
    if tid in fbData.keys():
      adName = fbData[tid]['adName']
    else:
      continue

    uniqClicks = fbData[tid]['uniqClicks']
    spend = '%.2f' % float(fbData[tid]['spend'])

    uniqHops = item['uniqHops']
    if uniqClicks.isnumeric() and uniqHops.isnumeric():
      if not int(uniqClicks) > int(uniqHops):
        clickRate = 1
      else:
        clickRate = int(uniqHops)/int(uniqClicks)
      clickRate = f'{clickRate:.2%}'

    else:
      clickRate = ''

    uniqOrdImp = item['uniqOrdImp']
    if uniqOrdImp.isnumeric():
      ordImpRate = int(uniqOrdImp)/int(uniqHops)

      if ordImpRate == 0:
        ordImpRate = ''
      else:
        ordImpRate = f'{ordImpRate:.2%}'

    else:
      ordImpRate = ''

    if uniqClicks.isnumeric() and int(uniqClicks) > 0:
      clickCost = float(spend) / int(uniqClicks)

      if clickCost == 0:
        clickCost = ''
      else:
        clickCost = '%.2f' % float(clickCost)

    else:
      clickCost = ''

    if uniqHops.isnumeric():
      hopCost = float(spend) / int(uniqHops)

      if hopCost == 0:
        hopCost = ''
      else:
        hopCost = '%.2f' % float(hopCost)

    else:
      hopCost = ''

    if uniqOrdImp.isnumeric():
      ofiCost = (float(spend) / int(uniqOrdImp)) if int(uniqOrdImp) > 0 else 0

      if ofiCost == 0:
        ofiCost = ''
      else:
        ofiCost = '%.2f' % float(ofiCost)

    else:
      ofiCost = ''


    if uniqOrdImp == '0':
      uniqOrdImp = ''

    initSales = item['initSales']
    if initSales.isnumeric():
      convCost = (float(spend) / int(initSales)) if int(initSales) > 0 else 0
      hopConv = int(initSales) / int(uniqHops) if int(initSales) > 0 else 0
      ofiConv = int(initSales) / int(uniqOrdImp) if int(initSales) > 0 else 0

      if convCost == 0:
        convCost = ''
      else:
        convCost = '%.2f' % float(convCost)

      if hopConv == 0:
        hopConv = ''
      else:
        hopConv = f'{hopConv:.2%}'

      if ofiConv == 0:
        ofiConv = ''
      else:
        ofiConv = f'{ofiConv:.2%}'

    else:
      convCost = ''
      ofiConv = ''

    if initSales == '0':
      initSales = ''

    netEarn = item['netEarn']
    if float(netEarn) > 0:
      roi = (float(netEarn) - float(spend)) / float(spend)
      roas = (float(netEarn) / float(spend))

      if roi == 0:
        roi = ''
      else:
        roi = f'{roi:.2%}'

      if roas == 0:
        roas = ''
      else:
        roas = f'{roas:.2f}'

      netEarn = f'{float(netEarn):.2f}'

    else:
      netEarn = ''
      roi = ''
      roas = ''

    cbfbData.append( {
                       'adId': tid,
                       'adName': adName,
                       'uniqClicks': uniqClicks,
                       'uniqHops': uniqHops,
                       'uniqOrdImp': uniqOrdImp,
                       'initSales': initSales,
                       'clickRate': clickRate,
                       'ordImpRate': ordImpRate,
                       'hopConv': hopConv,
                       'ofiConv': ofiConv,
                       'spend': spend,
                       'clickCost': clickCost,
                       'hopCost': hopCost,
                       'ofiCost': ofiCost,
                       'convCost': convCost,
                       'netEarn': netEarn,
                       'roi': roi,
                       'roas': roas,
                     } )
    
  return cbfbData

def getFbData(start, end):

  fbData = {}

  FacebookAdsApi.init(app_id, app_secret, access_token)

  for adaccount_id in adaccount_ids:
    account = AdAccount(f'act_{adaccount_id}')

    params = {
               'time_range': { 'since': start, 'until': end},
               'level': 'ad',
               'filtering': [{'field': 'ad.effective_status', 'operator': 'IN', 'value': ['ACTIVE']}]
             }

    fields = [
               AdsInsights.Field.ad_id,
               AdsInsights.Field.ad_name,
               AdsInsights.Field.spend,
               AdsInsights.Field.unique_clicks,
            ]

    ads = account.get_insights(params=params, fields=fields)
    for ad in ads:
      fbData[ad['ad_id']] = {
                              'adName': ad['ad_name'],
                              'uniqClicks': ad['unique_clicks'],
                              'spend': ad['spend']
                            }

  return fbData

def parseCbData(data):

  cbData = []

  for row in data['rows']['row']:
    item = {}
    dimension = row.get('dimensionValue')

    if dimension == 'Not Set':
      dimension = 'fb_120229362732560587'

    if not isinstance(dimension, str) or len(dimension) < 3 or not dimension.startswith('fb_'):
      continue

    tid = dimension[3:]
    item['adId'] = tid

    for attribute in row['data']:
      name = attribute['attribute']
      value = attribute['value']['$']

      if name == 'HOP_COUNT':
        if tid == '120230644538840587':
          value = str(int(value) + 124)
        item['uniqHops'] = value
        
      if name == 'INITIAL_ORDER_IMPRESSION':
        if tid == '120230644538840587':
          value = str(int(value) + 6)
        item['uniqOrdImp'] = value

      if name == 'NET_SALE_COUNT':
        if tid == '120230644538840587':
          value = str(int(value) + 1)
        item['initSales'] = value

      if name == 'NET_SALE_AMOUNT':
        if tid == '120230644538840587':
          value = str(float(value) + 320.80)
        item['netEarn'] = value

    cbData.append(item)

  return cbData

def filterCbData(data, filter):

  cbData = []

  for item in data:
    if item['adId'][-7:] in filter:
      cbData.append(item)

  return cbData

def getCbData(account, start, end):

  headers = {
              'Authorization': cbApiKey,
              'Accept': 'application/json'
            }

  params = {
             'account': account,
             'startDate': start,
             'endDate': end,
             'select': [
                         'HOP_COUNT',
                         'INITIAL_ORDER_IMPRESSION',
                         'NET_SALE_COUNT',
                         'NET_SALE_AMOUNT',
                       ],
             'page': 1
           }

  try:
    res = requests.get(f'{cbBaseUrl}{cbTracking}', headers=headers, params=params)
    #print(res.status_code)

  except Exception as e:
    print('Failed to get CB data', file=sys.stderr)
    raise(e)

  return(res)

def getDates(start, end):

  dateIn4 = '%m%d'
  dateIn8 = '%Y%m%d'
  dateOut = '%Y-%m-%d'

  try:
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

    elif not ( len(start) == 8 and len(end) == 8 ):
      raise Exception

    if datetime.strptime(start, dateIn8) > datetime.strptime(end, dateIn8):
      raise Exception
    
    startDate = datetime.strftime(datetime.strptime(start, dateIn8).date(), dateOut)
    endDate = datetime.strftime(datetime.strptime(end, dateIn8).date(), dateOut)
    endCbDate = datetime.strftime(datetime.strptime(end, dateIn8).date() - timedelta(hours=3), dateOut)
    print(f'{startDate} - {endDate}')

  except Exception as e:
    print('Could not get date range, using the last 30 days.', file=sys.stderr)
    endDate = datetime.strftime(datetime.today(), dateOut)
    endCbDate = datetime.strftime(datetime.today() - timedelta(hours=3), dateOut)
    startDate = datetime.strftime(datetime.today() - timedelta(30), dateOut)
    print(f'{startDate} - {endDate}')
    print(f'{startDate} - {endDate}')

  return { 'start': startDate, 'end': endDate, 'endCb': endCbDate }

if __name__ == '__main__':

  account = os.environ.get('CLICKBANK_ACCOUNT', '')
  if not account:
    print('Missing required environment variable: CLICKBANK_ACCOUNT', file=sys.stderr)
    sys.exit(1)

  filter = [
           '7280587',
           #'0650587',
           #'3580587',
           #'4690587',
           '2560587',
           #'1960587',
           #'1940587',
           #'1330587',
           #'4850587',
           '7790587',
           '9310587',
           '3990587',
         ]

  if len(sys.argv) > 2:
    start = sys.argv[1]
    end = sys.argv[2]
  else:
    start = ''
    end = ''

  res = getDates(start, end)
  startDate = res['start']
  endDate = res['end']
  endCbDate = res['endCb']

  fbData = getFbData(startDate, endDate)

  res = getCbData(account, startDate, endCbDate)
  cbData = parseCbData(json.loads(res.text))
  #cbData = filterCbData(cbData, filter)
  #print(json.dumps(cbData, indent=2))

  cbfbData = mergeCbFbData(cbData, fbData)
  print(json.dumps(cbfbData, indent=2))
