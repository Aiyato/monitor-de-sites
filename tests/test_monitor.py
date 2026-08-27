import requests

from site_monitor.config import SiteConfig
from site_monitor.monitor import check_site


class FakeResponse:
    def __init__(self, status):
        self.status_code = status


def test_available_site():
    site = SiteConfig("Example", "https://example.com")

    result = check_site(site, timeout=1, http_get=lambda *_args, **_kwargs: FakeResponse(200))

    assert result.available is True
    assert result.status_code == 200
    assert result.error is None


def test_unexpected_status_is_unavailable():
    site = SiteConfig("Example", "https://example.com")

    result = check_site(site, timeout=1, http_get=lambda *_args, **_kwargs: FakeResponse(503))

    assert result.available is False
    assert result.status_code == 503


def test_connection_error_is_recorded():
    site = SiteConfig("Example", "https://example.com")

    def failing_get(*_args, **_kwargs):
        raise requests.ConnectionError("sem conexão")

    result = check_site(site, timeout=1, http_get=failing_get)

    assert result.available is False
    assert result.status_code is None
    assert "sem conexão" in result.error


def test_timeout_is_recorded():
    site = SiteConfig("Example", "https://example.com")

    def timing_out_get(*_args, **_kwargs):
        raise requests.Timeout("tempo limite excedido")

    result = check_site(site, timeout=1, http_get=timing_out_get)

    assert result.available is False
    assert result.status_code is None
    assert "Timeout" in result.error
