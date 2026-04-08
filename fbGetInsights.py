#!/usr/bin/env python3

from facebook_business.api import FacebookAdsApi
from facebook_business.adobjects.adaccount import AdAccount
from facebook_business.adobjects.adaccountuser import AdAccountUser
from facebook_business.adobjects.campaign import Campaign as AdCampaign
from facebook_business.adobjects.adsinsights import AdsInsights

app_id = "1658242481750074"
app_secret = "REDACTED_CREDENTIAL"
access_token = "REDACTED_CREDENTIAL"
access_token = "REDACTED_CREDENTIAL"
adaccount_id = "1142174234578496"
adaccount_id = "931427782315865"

FacebookAdsApi.init(app_id, app_secret, access_token)

account = AdAccount(f'act_{adaccount_id}')

params = {
           'time_range': { 'since': '2025-04-17', 'until': '2025-04-20'},
           'level': 'ad'
         }

fields = [
           AdsInsights.Field.ad_id,
           AdsInsights.Field.ad_name,
           AdsInsights.Field.cost_per_unique_click,
           AdsInsights.Field.spend,
           AdsInsights.Field.unique_clicks
        ]

ads = account.get_insights(params=params, fields=fields)
for ad in ads:

  print(f"{ad['ad_id']}, {ad['ad_name']}, {ad['unique_clicks']}")
