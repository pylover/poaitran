# poaitran
[![PyPI](http://img.shields.io/pypi/v/poaitran.svg)](https://pypi.python.org/pypi/poaitran)
[![Build](https://github.com/pylover/poaitran/actions/workflows/build.yml/badge.svg)](https://github.com/pylover/poaitran/actions/workflows/build.yml)
[![Coverage Status](https://coveralls.io/repos/github/pylover/poaitran/badge.svg?branch=master)](https://coveralls.io/github/pylover/poaitran?branch=master)
[![Documentation](https://img.shields.io/badge/Documentation-Ready-green.svg)](https://pylover.github.io/poaitran)
[![Downloads](https://pepy.tech/badge/poaitran)](https://pepy.tech/project/poaitran)
[![Downloads](https://pepy.tech/badge/poaitran/month)](https://pepy.tech/project/poaitran)
[![Downloads](https://pepy.tech/badge/poaitran/week)](https://pepy.tech/project/poaitran)


GNU gettext *.po file translator using AI

## Google Cloud Translation

Select Google Cloud Translation in your configuration file:

```yaml
backend: google
google:
  bundlesize: 100
  project: your-google-cloud-project-id
  location: global
```

You can also select a backend for a single run with
`poaitran translate --backend google` or `--backend azure`. Pass
`--override` to translate entries that already have a translation.

The client uses Google Application Default Credentials. Set up credentials
for the account that has access to Cloud Translation, and enable the Cloud
Translation API for the configured project. The project and location are used
to build the Translation API v3 parent resource.

