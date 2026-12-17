# Credential and data handling

API credentials belong in environment variables, never in source files or committed `.env` files.

Before running a Meta or ClickBank script:

```bash
set -a
source .env
set +a
```

Do not print credentials, access tokens, or API responses containing account identifiers. If an existing token is exposed, revoke it and replace it.

CSV exports may contain campaign and financial information. Keep generated `cb_*.csv` and `fileout_*.csv` files out of version control.
