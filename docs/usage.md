# Usage

## CSV report workflow

1. Place a ClickBank export at the repository root, named `cb_<tag>.csv`.
2. Configure all required `FACEBOOK_*` environment variables.
3. Run `python getFB.py <tag>`.
4. Read `fileout_<tag>.csv`.

A tag can be `MMDD-MMDD` or `YYYYMMDD-YYYYMMDD`. Four-digit tags are resolved using the current year, with December-to-January ranges attributed to the previous year.

## API workflow

`lpCtr.py` retrieves ClickBank data directly and joins it to Facebook ad insight data:

```bash
python lpCtr.py 20250131 20250202
```

Set `CLICKBANK_API_KEY` and `CLICKBANK_ACCOUNT` before running it.

## Facebook utilities

- `python fbGetCampaigns.py` lists campaigns for the configured ad account.
- `python fbGetInsights.py` lists ad insights for its configured ad account and date range.

These small utilities are currently account/range-specific; set their values explicitly in the scripts if you need to change them.
