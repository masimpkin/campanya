#!/usr/bin/env python3

from facebook_business.api import FacebookAdsApi
from facebook_business.adobjects.adaccount import AdAccount
import os

app_id = os.environ["FACEBOOK_APP_ID"]
app_secret = os.environ["FACEBOOK_APP_SECRET"]
access_token = os.environ["FACEBOOK_ACCESS_TOKEN"]
adaccount_id = os.environ["FACEBOOK_AD_ACCOUNT_IDS"].split(",", 1)[0].strip()

my_app_id = app_id
my_app_secret = app_secret
my_access_token = access_token
FacebookAdsApi.init(my_app_id, my_app_secret, my_access_token)
my_account = AdAccount(f'act_{adaccount_id}')
campaigns = my_account.get_campaigns()
print(campaigns)

