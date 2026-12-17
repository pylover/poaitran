import requests

from .settings import settings


def _validatesettings():
    cfg = settings.azure
    if cfg.endpoint is None:
        raise ValueError('azure.endpoint must be set')

    if cfg.region is None:
        raise ValueError('azure.region must be set')

    return cfg


def translate(messages, lang):
    cfg = _validatesettings()
    url = f'{cfg.endpoint.rstrip("/")}/translate'

    params = {
        'api-version': cfg.apiversion,
        'from': 'en',
        'to': lang,
    }

    headers = {
        'Ocp-Apim-Subscription-Key': cfg.key,
        'Ocp-Apim-Subscription-Region': cfg.region,
        'Content-type': 'application/json',
    }

    if cfg.clientid:
        headers['X-ClientTraceId'] = cfg.clientid

    body = []
    for msg in messages:
        body.append(dict(text=msg))

    response = requests.post(url, params=params, headers=headers, json=body)
    try:
        payload = response.json()
    except ValueError as exc:
        response.raise_for_status()
        raise ValueError(
            'Azure Translator API returned an invalid JSON response'
        ) from exc

    if not response.ok:
        error = payload.get('error') if isinstance(payload, dict) else None
        if isinstance(error, dict):
            error = error.get('message')
        detail = error or response.reason
        raise requests.HTTPError(
            f'Azure Translator API returned HTTP {response.status_code}: '
            f'{detail}',
            response=response,
        )

    if not isinstance(payload, list):
        error = payload.get('error') if isinstance(payload, dict) else None
        if isinstance(error, dict):
            error = error.get('message')
        detail = f': {error}' if error else ''
        raise ValueError(
            'Azure Translator API returned an unexpected response'
            f'{detail} (expected a list of translations)'
        )

    result = []
    for index, item in enumerate(payload):
        if not isinstance(item, dict):
            raise ValueError(
                'Azure Translator API returned an unexpected translation '
                f'at index {index} (expected an object)'
            )

        translations = item.get('translations')
        if not isinstance(translations, list) or not translations:
            raise ValueError(
                'Azure Translator API returned no translations '
                f'at index {index}'
            )

        first_translation = translations[0]
        if not isinstance(first_translation, dict):
            raise ValueError(
                'Azure Translator API returned an invalid translation '
                f'at index {index}'
            )

        text = first_translation.get('text')
        if not isinstance(text, str):
            raise ValueError(
                'Azure Translator API returned an invalid translated text '
                f'at index {index}'
            )
        result.append(text)

    return result
