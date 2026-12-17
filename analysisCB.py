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

app_id = os.environ["FACEBOOK_APP_ID"]
app_secret = os.environ["FACEBOOK_APP_SECRET"]
access_token = os.environ["FACEBOOK_ACCESS_TOKEN"]
adaccount_ids = [
    account_id.strip()
    for account_id in os.environ["FACEBOOK_AD_ACCOUNT_IDS"].split(",")
    if account_id.strip()
]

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

_ATTRIBUTE_DIMS = (
    ('copys', 'copy'),
    ('creatives', 'creative'),
    ('headers', 'header'),
    ('landers', 'lander'),
)


def _bucket_metrics_from_item(item):
  return {
      'uniqClicks': int(item['uniqClicks']),
      'uniqHops': int(item['uniqHops']),
      'uniqOrdImp': int(item['uniqOrdImp']) if item['uniqOrdImp'] != '' else 0,
      'initSales': int(item['initSales']) if item['initSales'] != '' else 0,
      'spend': float(item['spend']) if item['spend'] != '' else float(0),
      'netEarn': float(item['netEarn']) if item['netEarn'] != '' else float(0),
  }


def _rollup_top_level(node, item):
  node['uniqClicks'] += int(item['uniqClicks'])
  node['uniqHops'] += int(item['uniqHops'])
  node['spend'] += float(item['spend'])
  if item['netEarn'] != '':
    node['netEarn'] += float(item['netEarn'])
  if item['uniqOrdImp'] != '':
    node['uniqOrdImp'] += int(item['uniqOrdImp'])
  if item['initSales'] != '':
    node['initSales'] += int(item['initSales'])


def _merge_item_into_bucket(buckets, key, item):
  if key not in buckets:
    buckets[key] = _bucket_metrics_from_item(item)
    return
  b = buckets[key]
  b['uniqClicks'] += int(item['uniqClicks'])
  b['uniqHops'] += int(item['uniqHops'])
  b['spend'] += float(item['spend'])
  if item['netEarn'] != '':
    b['netEarn'] += float(item['netEarn'])
  if item['uniqOrdImp'] != '':
    b['uniqOrdImp'] += int(item['uniqOrdImp'])
  if item['initSales'] != '':
    b['initSales'] += int(item['initSales'])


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
    _rollup_top_level(attributes['all'], item)
    for dim, item_key in _ATTRIBUTE_DIMS:
      _merge_item_into_bucket(attributes['all'][dim], item[item_key], item)

    ad = item['adAcct']
    if ad not in attributes:
      node = {**_bucket_metrics_from_item(item),
              'copys': {},
              'creatives': {},
              'headers': {},
              'landers': {}}
      attributes[ad] = node
      for dim, item_key in _ATTRIBUTE_DIMS:
        attributes[ad][dim][item[item_key]] = _bucket_metrics_from_item(item).copy()
    else:
      _rollup_top_level(attributes[ad], item)
      for dim, item_key in _ATTRIBUTE_DIMS:
        _merge_item_into_bucket(attributes[ad][dim], item[item_key], item)

  return attributes


def _attrib_row_dict(ad_id, ad_name, ad_acct, copy, creative, header, lander, agg):
  uniqClicks = agg['uniqClicks']
  uniqHops = agg['uniqHops']
  uniqOrdImp = agg['uniqOrdImp']
  initSales = agg['initSales']
  spend = agg['spend']
  netEarn = agg['netEarn']
  clickRate = (uniqHops / uniqClicks) if uniqClicks > 0 else 0
  ordImpRate = (uniqOrdImp / uniqHops) if uniqOrdImp > 0 else 0
  hopConv = initSales / uniqHops
  ordConv = (initSales / uniqOrdImp) if uniqOrdImp > 0 else 0
  clickCost = (spend / uniqClicks) if uniqClicks > 0 else 0
  hopCost = spend / uniqHops
  ofiCost = (spend / uniqOrdImp) if uniqOrdImp > 0 else 0
  convCost = (spend / initSales) if initSales > 0 else 0
  epc = (netEarn / uniqHops) if initSales > 0 else 0
  epo = (netEarn / initSales) if initSales > 0 else 0
  epac = (netEarn / uniqClicks) if initSales > 0 else 0
  roi = ((netEarn - spend) / spend) if initSales > 0 else 0
  roas = (netEarn / spend) if initSales > 0 else 0

  return {
      'adId': ad_id,
      'adName': ad_name,
      'adAcct': ad_acct,
      'copy': copy,
      'creative': creative,
      'header': header,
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
  }


def _append_breakdown_rows(res_data, bucket_dict, ad_acct, label_field, label_values):
  if len(label_values) <= 1:
    return
  for value in label_values:
    agg = bucket_dict[value]
    labels = {'copy': '', 'creative': '', 'header': '', 'lander': ''}
    labels[label_field] = value
    res_data.append(_attrib_row_dict(
        '', '', ad_acct,
        labels['copy'], labels['creative'], labels['header'], labels['lander'],
        agg))


def makeAttribRows(attributes):

  resData = []
  all_node = attributes['all']
  resData.append(_attrib_row_dict(
      'Total', '', 'all', '', '', '', '',
      {k: all_node[k] for k in ('uniqClicks', 'uniqHops', 'uniqOrdImp', 'initSales', 'spend', 'netEarn')}))

  for dim, label_field in _ATTRIBUTE_DIMS:
    keys = list(all_node[dim].keys())
    _append_breakdown_rows(resData, all_node[dim], 'all', label_field, keys)

  ad_accts = list(attributes.keys())
  if len(ad_accts[1:]) > 1:
    for ad_acct in ad_accts[1:]:
      acct = attributes[ad_acct]
      resData.append(_attrib_row_dict(
          'Total', '', ad_acct, '', '', '', '',
          {k: acct[k] for k in ('uniqClicks', 'uniqHops', 'uniqOrdImp', 'initSales', 'spend', 'netEarn')}))

      for dim, label_field in _ATTRIBUTE_DIMS:
        keys = list(acct[dim].keys())
        _append_breakdown_rows(resData, acct[dim], ad_acct, label_field, keys)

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

