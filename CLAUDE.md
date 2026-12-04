# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

A single-file Python 3 CLI (`doilookup.py`) that looks up a paper's DOI from an author's last name and the paper title, using the Crossref guest query service (`https://doi.crossref.org/guestquery`).

## Running

The only third-party dependency is `requests` (there's no requirements file).

```sh
python3 doilookup.py -a "sivakorn" -t "I am Robot: (Deep) Learning to Break Semantic Image CAPTCHAs"
python3 doilookup.py -a <lastname> -t <title> --html out.html   # also save the raw Crossref HTML response
```

There are no tests, linters, or build steps. Every run makes a live request to Crossref.

## How it works

- `lookup(author, title, html=None)` POSTs a form (`PAYLOAD`, with `queryType=author-title`) to Crossref. It lowercases the author and title, then regex-scrapes every `<a href=...>` from the returned HTML and keeps only the links that contain `http://dx.doi.org/`. It returns a list of DOI URLs.
- `main()` parses the arguments and prints each result as `author|title|doi_url`.
- Things to keep in mind:
  - Results are printed to **stderr**, not stdout.
  - A search with no matches prints nothing. The `SEARCH_NOTFOUND` constant is defined but never used.
  - Parsing depends on the format of Crossref's HTML page. If Crossref starts returning `https://doi.org/` links, the `http://dx.doi.org/` filter will silently drop them.
- License: GPLv3 (header in `doilookup.py`).
