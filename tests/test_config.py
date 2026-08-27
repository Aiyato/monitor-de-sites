import json

import pytest

from site_monitor.config import load_config


def test_loads_valid_config(tmp_path):
    path = tmp_path / "config.json"
    path.write_text(json.dumps({
        "interval_seconds": 30,
        "timeout_seconds": 5,
        "sites": [{"name": "Example", "url": "https://example.com"}],
    }), encoding="utf-8")

    config = load_config(path)

    assert config.interval_seconds == 30
    assert config.timeout_seconds == 5
    assert config.sites[0].expected_status == 200


def test_rejects_invalid_url(tmp_path):
    path = tmp_path / "config.json"
    path.write_text(json.dumps({
        "sites": [{"name": "Inválido", "url": "example.com"}],
    }), encoding="utf-8")

    with pytest.raises(ValueError, match="URL inválida"):
        load_config(path)

