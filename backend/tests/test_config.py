import pytest

from pydantic import ValidationError

from app.core.config import Settings


def test_valid_configuration():

    config = Settings(
        _env_file=None,
        environment="development",
        api_timeout=15,
        max_workers=4,
        cache_ttl=3600
    )

    assert config.environment == "development"
    assert config.api_timeout == 15
    assert config.max_workers == 4
    assert config.cache_ttl == 3600


def test_invalid_api_timeout():

    with pytest.raises(ValidationError):

        Settings(api_timeout=0)


def test_invalid_worker_count():

    with pytest.raises(ValidationError):

        Settings(max_workers=20)


def test_invalid_environment():

    with pytest.raises(ValidationError):

        Settings(environment="invalid")


def test_invalid_request_size():

    with pytest.raises(ValidationError):

        Settings(max_request_size=0)