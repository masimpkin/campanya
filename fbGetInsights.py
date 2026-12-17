#!/usr/bin/env python3

from facebook_business.api import FacebookAdsApi
from facebook_business.adobjects.adaccount import AdAccount
from facebook_business.adobjects.adaccountuser import AdAccountUser
from facebook_business.adobjects.campaign import Campaign as AdCampaign
from facebook_business.adobjects.adsinsights import AdsInsights
import os

app_id = os.environ["FACEBOOK_APP_ID"]
app_secret = os.environ["FACEBOOK_APP_SECRET"]
access_token = os.environ["FACEBOOK_ACCESS_TOKEN"]
adaccount_id = os.environ["FACEBOOK_AD_ACCOUNT_IDS"].split(",", 1)[0].strip()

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
