from dataclasses import dataclass
import os


@dataclass(frozen=True)
class FacebookConfig:
    app_id: str
    app_secret: str
    access_token: str
    ad_account_ids: tuple[str, ...]

    @classmethod
    def from_env(cls) -> "FacebookConfig":
        app_id = os.environ.get("FACEBOOK_APP_ID")
        app_secret = os.environ.get("FACEBOOK_APP_SECRET")
        access_token = os.environ.get("FACEBOOK_ACCESS_TOKEN")
        accounts = os.environ.get("FACEBOOK_AD_ACCOUNT_IDS", "")

        missing = [
            name
            for name, value in (
                ("FACEBOOK_APP_ID", app_id),
                ("FACEBOOK_APP_SECRET", app_secret),
                ("FACEBOOK_ACCESS_TOKEN", access_token),
            )
            if not value
        ]
        if missing:
            raise RuntimeError(
                "Missing required environment variables: " + ", ".join(missing)
            )

        ad_account_ids = tuple(
            account_id.strip()
            for account_id in accounts.split(",")
            if account_id.strip()
        )
        if not ad_account_ids:
            raise RuntimeError("Missing required environment variable: FACEBOOK_AD_ACCOUNT_IDS")

        return cls(app_id, app_secret, access_token, ad_account_ids)
