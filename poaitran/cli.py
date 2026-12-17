import argparse
import logging
import os

import easycli

from . import translator
from .settings import settings


class TranslateCommand(easycli.SubCommand):
    __command__ = 'translate'
    __aliases__ = ['t']
    __arguments__ = [
        easycli.Argument(
            'filename',
            nargs='?',
            metavar='FILENAME',
            help='PO file to translate and modify, if not given, it will '
                 'search recursively for PO files under any '
                 '"LC_MESSAGES" directory in the current directory'
        ),
        easycli.Argument(
            '-C', '--directory',
            default='.',
            help='Change to this path before starting, default is: `.`'
        ),
        easycli.Argument(
            '-b', '--backend',
            choices=('azure', 'google'),
            default=settings.backend,
            help=f'Translation backend to use, default: {settings.backend}'
        ),
        easycli.Argument(
            '-o', '--override',
            action='store_true',
            help='Translate entries that already have a translation'
        ),
        easycli.Argument(
            '-v', '--verbose',
            action='store_true',
            default=argparse.SUPPRESS,
            help='Show details about the translation run'
        ),
    ]

    def __call__(self, args):
        settings.backend = args.backend

        if args.verbose:
            logging.basicConfig(
                level=logging.INFO,
                format='%(levelname)s: %(message)s'
            )
            logging.info('Using %s backend', settings.backend)
            logging.info(
                'Translation bundle size: %s',
                settings[settings.backend].bundlesize
            )

        if args.filename:
            translator.translatefile(
                args.filename, settings, override=args.override
            )

        else:
            if args.directory != '.':
                os.chdir(args.directory)

            translator.translatedirectory(settings, override=args.override)


class Main(easycli.Root):
    __completion__ = True
    __arguments__ = [
        easycli.Argument('--version', action='store_true'),
        easycli.Argument(
            '-v', '--verbose',
            action='store_true',
            help='Show details about the translation run'
        ),
        TranslateCommand,
    ]

    def __call__(self, args):
        if args.version:
            from poaitran import __version__
            print(__version__)
            return

        self._parser.print_help()
