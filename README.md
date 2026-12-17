# poaitran
[![PyPI](http://img.shields.io/pypi/v/poaitran.svg)](https://pypi.python.org/pypi/poaitran)
[![Build](https://github.com/pylover/poaitran/actions/workflows/build.yml/badge.svg)](https://github.com/pylover/poaitran/actions/workflows/build.yml)
[![Coverage Status](https://coveralls.io/repos/github/pylover/poaitran/badge.svg?branch=master)](https://coveralls.io/github/pylover/poaitran?branch=master)
[![Documentation](https://img.shields.io/badge/Documentation-Ready-green.svg)](https://pylover.github.io/poaitran)
[![Downloads](https://pepy.tech/badge/poaitran)](https://pepy.tech/project/poaitran)
[![Downloads](https://pepy.tech/badge/poaitran/month)](https://pepy.tech/project/poaitran)
[![Downloads](https://pepy.tech/badge/poaitran/week)](https://pepy.tech/project/poaitran)


GNU gettext *.po file translator using AI

## Command-line usage

Create `~/.config/poaitran.yml` before translating. The CLI reads the selected
backend and its provider settings from this file.

```text
poaitran translate [FILENAME] [-C DIRECTORY] [-b {azure,google}] [-o] [-v]
```

Pass a PO file as `FILENAME` to translate that file. Omit it to search
recursively for PO files under `LC_MESSAGES` directories. `-C` changes the
search directory.

- `-b`, `--backend`: use Azure or Google Cloud Translation for this run.
- `-o`, `--override`: translate entries that already have a translation.
- `-v`, `--verbose`: show details about the translation run.

For example, `poaitran translate -b google -o -v` searches the current
directory, uses Google Cloud Translation, retranslates existing entries, and
shows verbose logs. Run `poaitran translate --help` to see all options.

For Azure, set `azure.endpoint`, `azure.key`, and `azure.region` in the
configuration file. The [Azure Translator REST quickstart](https://learn.microsoft.com/en-us/azure/ai-services/translator/text-translation/quickstart/rest-api)
explains where to get the key and how to authenticate requests.

## Google Cloud Translation

Select Google Cloud Translation in `~/.config/poaitran.yml`:

```yaml
backend: google
google:
  bundlesize: 100
  project: your-google-cloud-project-id
  location: global
```

The client uses Google Application Default Credentials. See [Google Cloud
Translation v3 authentication](https://docs.cloud.google.com/translate/docs/authentication)
for credential setup. Enable the Cloud Translation API for the configured
project. The project and location are used to build the Translation API v3
parent resource.

