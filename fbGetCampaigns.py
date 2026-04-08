#!/usr/bin/env python3

from facebook_business.api import FacebookAdsApi
from facebook_business.adobjects.adaccount import AdAccount

app_id = "1658242481750074"
app_secret = "REDACTED_CREDENTIAL"
access_token = "REDACTED_CREDENTIAL"
access_token = "REDACTED_CREDENTIAL"
access_token = "REDACTED_CREDENTIAL"
adaccount_id = "1142174234578496"

my_app_id = app_id
my_app_secret = app_secret
my_access_token = access_token
FacebookAdsApi.init(my_app_id, my_app_secret, my_access_token)
my_account = AdAccount(f'act_{adaccount_id}')
campaigns = my_account.get_campaigns()
print(campaigns)

