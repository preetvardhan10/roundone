from app.core.config import Settings


def test_environment_variables_use_the_roundone_prefix(monkeypatch):
    monkeypatch.setenv("ROUNDONE_ENVIRONMENT", "production")

    settings = Settings()

    assert settings.environment == "production"
    assert settings.is_production is True


def test_local_defaults_are_not_production():
    settings = Settings()

    assert settings.environment == "local"
    assert settings.is_production is False
