import requests

from unittest.mock import Mock

from site_monitor.alerts import send_discord_alert
from site_monitor.monitor import CheckResult



def test_sends_discord_alert():
    result = CheckResult(
        timestamp="2026-08-27T10:00:00+00:00",
        name="Site de teste",
        url="https://example.com",
        available=False,
        status_code=None,
        response_time_ms=500,
        error="sem conexão",
    )

    fake_response = Mock()
    http_post = Mock(return_value=fake_response)

    success = send_discord_alert(
        "https://discord.test/webhook",
        result,
        http_post=http_post,
    )

    assert success is True
    http_post.assert_called_once()
    fake_response.raise_for_status.assert_called_once()

    sent_json = http_post.call_args.kwargs["json"]
    assert "Site de teste" in sent_json["content"]
    assert "sem conexão" in sent_json["content"]

def test_discord_failure_does_not_raise_error():
    result = CheckResult(
        timestamp="2026-08-27T10:00:00+00:00",
        name="Site de teste",
        url="https://example.com",
        available=False,
        status_code=None,
        response_time_ms=500,
        error="sem conexão",
    )

    http_post = Mock(
        side_effect=requests.ConnectionError("Discord inacessível")
    )

    success = send_discord_alert(
        "https://discord.test/webhook",
        result,
        http_post=http_post,
    )

    assert success is False