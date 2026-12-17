import pytest

from campanya.config import FacebookConfig


def test_facebook_config_reads_environment(monkeypatch):
    monkeypatch.setenv("FACEBOOK_APP_ID", "app-id")
    monkeypatch.setenv("FACEBOOK_APP_SECRET", "app-secret")
    monkeypatch.setenv("FACEBOOK_ACCESS_TOKEN", "access-token")
    monkeypatch.setenv(
        "FACEBOOK_AD_ACCOUNT_IDS",
        " 111, 222 ",
    )

    config = FacebookConfig.from_env()

    assert config.app_id == "app-id"
    assert config.ad_account_ids == ("111", "222")


def test_facebook_config_reports_missing_values(monkeypatch):
    for name in (
        "FACEBOOK_APP_ID",
        "FACEBOOK_APP_SECRET",
        "FACEBOOK_ACCESS_TOKEN",
        "FACEBOOK_AD_ACCOUNT_IDS",
    ):
        monkeypatch.delenv(name, raising=False)

    with pytest.raises(RuntimeError, match="FACEBOOK_APP_ID"):
        FacebookConfig.from_env()
