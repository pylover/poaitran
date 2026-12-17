import pytest
import requests

from poaitran import azure
from poaitran.settings import settings


def _set_azure_settings(monkeypatch, **values):
    defaults = {
        'endpoint': 'https://translator.example.test',
        'region': 'test-region',
        'apiversion': '3.0',
        'key': 'test-key',
        'clientid': None,
    }
    defaults.update(values)
    for name, value in defaults.items():
        monkeypatch.setitem(settings.azure, name, value)


class FakeResponse:
    def __init__(self, payload, ok=True, status_code=200, reason='OK'):
        self.payload = payload
        self.ok = ok
        self.status_code = status_code
        self.reason = reason

    def json(self):
        if isinstance(self.payload, Exception):
            raise self.payload
        return self.payload

    def raise_for_status(self):
        if not self.ok:
            raise requests.HTTPError(f'{self.status_code} {self.reason}')


def test_translate(monkeypatch):
    _set_azure_settings(monkeypatch, clientid='trace-id')
    request = {}
    response = FakeResponse([
        {'translations': [{'text': 'bonjour'}]},
        {'translations': [{'text': 'salut'}]},
    ])

    def post(url, **kwargs):
        request.update(url=url, **kwargs)
        return response

    monkeypatch.setattr(azure.requests, 'post', post)

    assert azure.translate(['hello', 'hi'], 'fr') == ['bonjour', 'salut']
    assert request == {
        'url': 'https://translator.example.test/translate',
        'params': {'api-version': '3.0', 'from': 'en', 'to': 'fr'},
        'headers': {
            'Ocp-Apim-Subscription-Key': 'test-key',
            'Ocp-Apim-Subscription-Region': 'test-region',
            'Content-type': 'application/json',
            'X-ClientTraceId': 'trace-id',
        },
        'json': [{'text': 'hello'}, {'text': 'hi'}],
    }


def test_translate_requires_endpoint(monkeypatch):
    _set_azure_settings(monkeypatch, endpoint=None)

    with pytest.raises(ValueError, match='azure.endpoint must be set'):
        azure.translate([], 'fr')


def test_translate_requires_region(monkeypatch):
    _set_azure_settings(monkeypatch, region=None)

    with pytest.raises(ValueError, match='azure.region must be set'):
        azure.translate([], 'fr')


def test_translate_reports_invalid_json(monkeypatch):
    _set_azure_settings(monkeypatch)
    monkeypatch.setattr(
        azure.requests,
        'post',
        lambda *args, **kwargs: FakeResponse(ValueError()),
    )

    with pytest.raises(ValueError, match='invalid JSON response'):
        azure.translate(['hello'], 'fr')


def test_translate_reports_http_error(monkeypatch):
    _set_azure_settings(monkeypatch)
    response = FakeResponse(
        {'error': {'message': 'invalid subscription key'}},
        ok=False,
        status_code=401,
        reason='Unauthorized',
    )
    monkeypatch.setattr(
        azure.requests, 'post', lambda *args, **kwargs: response
    )

    with pytest.raises(requests.HTTPError, match='invalid subscription key'):
        azure.translate(['hello'], 'fr')


def test_translate_rejects_api_error_payload(monkeypatch):
    _set_azure_settings(monkeypatch)
    monkeypatch.setattr(
        azure.requests, 'post',
        lambda *args, **kwargs: FakeResponse(
            {'error': {'message': 'invalid request'}}
        ),
    )

    with pytest.raises(ValueError, match='invalid request'):
        azure.translate(['hello'], 'fr')


@pytest.mark.parametrize('payload, message', [
    (['not an object'], 'expected an object'),
    ([{'translations': []}], 'no translations'),
    ([{'translations': ['not an object']}], 'invalid translation'),
    ([{'translations': [{}]}], 'invalid translated text'),
])
def test_translate_rejects_malformed_translation(
    monkeypatch, payload, message
):
    _set_azure_settings(monkeypatch)
    monkeypatch.setattr(
        azure.requests, 'post',
        lambda *args, **kwargs: FakeResponse(payload),
    )

    with pytest.raises(ValueError, match=message):
        azure.translate(['hello'], 'fr')
