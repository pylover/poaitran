from types import SimpleNamespace

import pytest

from poaitran import google
from poaitran.settings import settings


def _set_google_settings(
    monkeypatch, project='test-project', location='global'
):
    monkeypatch.setitem(settings.google, 'project', project)
    monkeypatch.setitem(settings.google, 'location', location)


def test_google_translate(monkeypatch):
    _set_google_settings(
        monkeypatch, project='project-123', location='us-central1'
    )
    request = {}

    class FakeClient:
        def translate_text(self, **kwargs):
            request.update(kwargs)
            return SimpleNamespace(translations=[
                SimpleNamespace(translated_text='bonjour'),
                SimpleNamespace(translated_text='salut'),
            ])

    monkeypatch.setattr(
        google.translate_v3, 'TranslationServiceClient', FakeClient
    )

    assert google.translate(['hello', 'hi'], 'fr') == ['bonjour', 'salut']
    assert request == {
        'contents': ['hello', 'hi'],
        'parent': 'projects/project-123/locations/us-central1',
        'mime_type': 'text/plain',
        'source_language_code': 'en',
        'target_language_code': 'fr',
    }


def test_google_translate_uses_project_environment_variable(monkeypatch):
    _set_google_settings(monkeypatch, project=None)
    monkeypatch.setenv('GOOGLE_CLOUD_PROJECT', 'environment-project')

    assert google._validatesettings() == ('environment-project', 'global')


def test_google_translate_requires_project(monkeypatch):
    _set_google_settings(monkeypatch, project=None)
    monkeypatch.delenv('GOOGLE_CLOUD_PROJECT', raising=False)

    with pytest.raises(ValueError, match='google.project must be set'):
        google._validatesettings()


def test_google_translate_requires_location(monkeypatch):
    _set_google_settings(monkeypatch, location=None)

    with pytest.raises(ValueError, match='google.location must be set'):
        google._validatesettings()


def test_google_translate_rejects_incomplete_response(monkeypatch):
    _set_google_settings(monkeypatch)

    class FakeClient:
        def translate_text(self, **kwargs):
            return SimpleNamespace(translations=[])

    monkeypatch.setattr(
        google.translate_v3, 'TranslationServiceClient', FakeClient
    )

    with pytest.raises(ValueError, match='0 translations for 1 messages'):
        google.translate(['hello'], 'fr')
