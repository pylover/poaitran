import os

from google.cloud import translate_v3

from .settings import settings


def _validatesettings():
    cfg = settings.google
    project = cfg.project or os.environ.get('GOOGLE_CLOUD_PROJECT')
    if not project:
        raise ValueError(
            'google.project must be set or GOOGLE_CLOUD_PROJECT must be set'
        )

    if not cfg.location:
        raise ValueError('google.location must be set')

    return project, cfg.location


def translate(messages, lang):
    project, location = _validatesettings()
    client = translate_v3.TranslationServiceClient()
    response = client.translate_text(
        contents=messages,
        parent=f'projects/{project}/locations/{location}',
        mime_type='text/plain',
        source_language_code='en',
        target_language_code=lang,
    )

    if len(response.translations) != len(messages):
        raise ValueError(
            'Google Cloud Translation returned '
            f'{len(response.translations)} translations for '
            f'{len(messages)} messages'
        )

    return [
        translation.translated_text for translation in response.translations
    ]
