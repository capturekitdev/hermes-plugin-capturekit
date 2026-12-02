"""The API key never follows a redirect off the API host."""

import urllib.parse
import urllib.request

import pytest
from hermes_plugin_capturekit import _client

BASE = urllib.parse.urlsplit(_client.BASE_URL)


def _redirect(url):
    handler = _client._SameOriginRedirects()
    request = urllib.request.Request(_client.BASE_URL + "/x", headers={"X-Api-Key": "test-key", "Authorization": "Bearer test-key"})
    return handler.redirect_request(request, None, 302, "Found", {}, url)


@pytest.mark.parametrize(
    "url",
    [
        "https://attacker.example/x",
        f"http://{BASE.netloc}/x",
        f"https://{BASE.netloc}.attacker.example/x",
        f"https://{BASE.netloc}:8443/x",
    ],
)
def test_a_redirect_off_the_api_host_is_refused(url):
    with pytest.raises(_client.ApiError):
        _redirect(url)


def test_a_redirect_on_the_api_host_is_followed():
    url = f"{BASE.scheme}://{BASE.netloc}/elsewhere?page=2"
    assert _redirect(url).full_url == url


def test_requests_go_through_the_guarded_opener():
    assert any(isinstance(h, _client._SameOriginRedirects) for h in _client._OPENER.handlers)
