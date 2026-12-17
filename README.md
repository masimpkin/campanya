# Campanya

Campanya combines Facebook Ads delivery data with ClickBank affiliate reporting data and produces campaign-level CSV exports and rollups.

> **Security:** Never commit API keys or access tokens. Configure credentials through environment variables as described below.

## Features

- Fetch ad-level Facebook insights across configured ad accounts
- Merge Facebook spend/click data with ClickBank tracking data
- Produce copy, creative, header, lander, and ad-account breakdowns
- Support `MMDD-MMDD` and `YYYYMMDD-YYYYMMDD` date ranges

## Requirements

- Python 3.9 or newer
- A Meta for Developers app and access token
- Facebook ad account IDs
- A ClickBank API key for the scripts that use the ClickBank API

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
cp .env.example .env
```

Fill in `.env`, then export it in your shell. For example:

```bash
set -a
source .env
set +a
```

Environment variables:

| Variable | Purpose |
| --- | --- |
| `FACEBOOK_APP_ID` | Meta application ID |
| `FACEBOOK_APP_SECRET` | Meta application secret |
| `FACEBOOK_ACCESS_TOKEN` | Meta Marketing API access token |
| `FACEBOOK_AD_ACCOUNT_IDS` | Comma-separated ad account IDs |
| `CLICKBANK_API_KEY` | ClickBank API key |
| `CLICKBANK_ACCOUNT` | Optional ClickBank account/nickname |

## Usage

Generate the main CSV report using a date tag:

```bash
python getFB.py 20250131-20250202
```

If no tag is supplied, the script discovers the newest `cb_*.csv` file. Invalid or missing date ranges fall back to the previous seven days.

Run the date-range check:

```bash
python testDateRange.py
```

Run tests:

```bash
pytest
```

## Repository layout

```text
campanya/
├── src/campanya/       Shared configuration and date utilities
├── tests/              Automated tests
├── docs/               Detailed project documentation
├── getFB.py            Facebook/ClickBank CSV report entry point
├── lpCtr.py            ClickBank API and Facebook join entry point
├── analysisCB.py       ClickBank analysis entry point
├── fbGetCampaigns.py   Facebook campaign listing utility
├── fbGetInsights.py    Facebook ad insight utility
└── testDateRange.py    Date range smoke check
```

## Input conventions

- ClickBank CSV exports should be named `cb_<date-tag>.csv`.
- Facebook ad names are expected to use underscore-separated dimensions:
  `copy_creative_header_lander_ad_number_ad_account`
- Report exports are written as `fileout_<date-tag>.csv`.

## Development

See [docs/usage.md](docs/usage.md) for the script workflows and [docs/security.md](docs/security.md) for credential handling.
