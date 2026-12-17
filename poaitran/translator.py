import glob
import logging
import os

from babel import Locale
from babel.messages.pofile import read_po, write_po

from . import azure, google


logger = logging.getLogger(__name__)


def translate(bundle, lang, settings):
    logger.info(
        'Translating a batch of %d messages into %s', len(bundle), lang
    )
    request = []

    for msg in bundle:
        request.append(msg.id)

    if settings.backend == 'azure':
        response = azure.translate(request, lang)
    elif settings.backend == 'google':
        response = google.translate(request, lang)
    else:
        raise NotImplementedError(settings.backend)

    for msg, result in zip(bundle, response):
        msg.string = result


def translatefile(filename, settings, override=False):
    logger.info('Processing PO file: %s', filename)
    bundlesize = settings[settings.backend].bundlesize
    bundle = []
    count = 0

    with open(filename, 'r', encoding='utf-8') as f:
        catalog = read_po(f)

    locale = Locale.parse(catalog.locale_identifier)
    logger.info('PO file locale: %s', locale)

    def _translate():
        nonlocal bundle, count
        translate(bundle, locale.language, settings)
        bundle = []
        count = 0

    for message in catalog:
        # skip the blank header block
        if not message.id:
            continue

        if message.string.strip() and not override:
            continue

        print(f'{filename}:{message.lineno} translating: {message.id}')
        bundle.append(message)
        count += 1
        if count >= bundlesize:
            _translate()

    if count:
        _translate()

    with open(filename, 'wb') as f:
        write_po(f, catalog)


def translatedirectory(settings, override=False):
    patterns = (
        ('**/LC_MESSAGES/*.po', False),
        ('**/i18n/LC_MESSAGES/*/*.po', True),
        ('**/LC_MESSAGES/*/*.po', True),
    )
    logger.info(
        'Searching recursively for PO files matching %s in %s',
        ', '.join(pattern for pattern, _ in patterns), os.getcwd()
    )
    pofiles = list(dict.fromkeys(
        pofile
        for pattern, recursive in patterns
        for pofile in glob.glob(pattern, recursive=recursive)
    ))
    pofiles.sort(reverse=True)
    if not pofiles:
        logger.info('No PO files found')
        return

    directories = dict.fromkeys(
        os.path.dirname(pofile) for pofile in pofiles
    )
    for directory in directories:
        logger.info('Found matching translation directory: %s', directory)

    for pofile in pofiles:
        logger.info('Found PO file to translate: %s', pofile)
        translatefile(pofile, settings, override=override)
