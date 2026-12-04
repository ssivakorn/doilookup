# AGENTS.md

This file provides guidance to AI coding agents working with code in this repository.

## Overview

`doilookup` is a Python library and CLI that looks up a paper's DOI from an author's last name and the paper title, using the Crossref guest query service (`https://doi.crossref.org/guestquery`). It's packaged with `pyproject.toml` (setuptools, `src/` layout). The version is set in two places that must stay in sync: `pyproject.toml` and `src/doilookup/__init__.py`.

## Commands

```sh
python3 -m venv .venv && . .venv/bin/activate
pip install -e '.[test]'                       # editable install + pytest
pytest                                         # all tests (offline)
pytest tests/test_doilookup.py::test_cli_not_found_exits_1   # one test
doilookup -a sivakorn -t "I am Robot: (Deep) Learning to Break Semantic Image CAPTCHAs"   # live request
python -m build                                # sdist + wheel (needs `pip install build`)
```

There is no linter configured.

## Layout and behavior

- `src/doilookup/core.py`: `lookup(author, title, html=None, timeout=30)`. It POSTs the `PAYLOAD` form (`queryType=author-title`, author and title lowercased) to Crossref, calls `raise_for_status()`, regex-scrapes every `<a href=...>` from the HTML and keeps links containing `http://dx.doi.org/`. Network/HTTP errors propagate as `requests.RequestException`.
- `src/doilookup/cli.py`: `main(argv=None)` returns an exit code (the console script `doilookup = doilookup.cli:main` passes it to `sys.exit`). Results go to **stdout** as `author|title|doi_url`; messages go to stderr. Exit codes: `0` found, `1` no match, `2` request failed. `__main__.py` enables `python -m doilookup`.
- Tests in `tests/` monkeypatch `doilookup.core.requests.post` with a fake response, so they never hit the network. Keep it that way.
- Parsing depends on Crossref's HTML page. If Crossref starts returning `https://doi.org/` links, the `DOI_URL_PREFIX` filter will silently drop them.
- License: GPLv3 or later (header in `core.py`).
