from talordata_google_play_serp.settings import TalorDataSerpSettings


def test_settings_reads_talordata_env_prefix(monkeypatch) -> None:
    monkeypatch.setenv("TALORDATA_SERP_API_TOKEN", "talordata-token")
    monkeypatch.setenv("TALORDATA_SERP_TIMEOUT_SECONDS", "12")

    settings = TalorDataSerpSettings()

    assert settings.serp_api_token == "talordata-token"
    assert settings.serp_timeout_seconds == 12
