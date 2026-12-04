# doilookup

[![Tests](https://github.com/ssivakorn/doilookup/actions/workflows/tests.yml/badge.svg)](https://github.com/ssivakorn/doilookup/actions/workflows/tests.yml)
[![Release](https://img.shields.io/github/v/release/ssivakorn/doilookup)](https://github.com/ssivakorn/doilookup/releases)
[![License: GPL-3.0](https://img.shields.io/github/license/ssivakorn/doilookup)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)

A small Python library and command-line tool that finds the [DOI (Digital Object Identifier)](https://www.doi.org/) of a published paper from the author's last name and the paper's title.

Lookups use the [Crossref](https://www.crossref.org/) guest query service.

## Installation

Requires Python 3.10 or newer. Install straight from GitHub:

```sh
pip install git+https://github.com/ssivakorn/doilookup.git
```

This installs the `doilookup` package and the `doilookup` command. Its only dependency, [`requests`](https://pypi.org/project/requests/), is installed automatically.

## Command-line usage

```sh
doilookup -a <author-lastname> -t "<paper title>" [--html <file>]
```

`python -m doilookup ...` works the same way.

| Option | Required | Description |
|---|---|---|
| `-a`, `--author` | yes | Last name of one of the paper's authors |
| `-t`, `--title` | yes | Paper title (case-insensitive) |
| `--html FILE` | no | Also save the raw HTML response from Crossref to `FILE` |
| `-V`, `--version` | no | Show the version and exit |
| `-h`, `--help` | no | Show help and exit |

### Output and exit codes

Each match is printed to **stdout** on its own line as:

```
author|title|doi_url
```

If Crossref returns several matches, you get one line per match. Messages go to stderr.

| Exit code | Meaning |
|---|---|
| `0` | At least one DOI was found |
| `1` | No DOI was found |
| `2` | The request to Crossref failed (network or HTTP error) |

### Notes

- Every lookup sends a live request to Crossref, so you need network access. Please keep request volumes reasonable.
- Results come from parsing Crossref's HTML results page. If Crossref changes that page, the tool may stop returning results.

## Examples

All outputs below are from real runs against Crossref.

### Look up a single paper

```sh
$ doilookup -a "sivakorn" -t "I am Robot: (Deep) Learning to Break Semantic Image CAPTCHAs"
sivakorn|I am Robot: (Deep) Learning to Break Semantic Image CAPTCHAs|http://dx.doi.org/10.1109/EuroSP.2016.37
```

```sh
$ doilookup -a "He" -t "Deep Residual Learning for Image Recognition"
He|Deep Residual Learning for Image Recognition|http://dx.doi.org/10.1109/CVPR.2016.90
```

Titles are matched case-insensitively:

```sh
$ doilookup -a "LeCun" -t "deep learning"
LeCun|deep learning|http://dx.doi.org/10.1038/nature14539
```

### When nothing is found

```sh
$ doilookup -a "Vaswani" -t "Attention is all you need"
doilookup: no DOI found for author='Vaswani' title='Attention is all you need'
$ echo $?
1
```

### Print only the DOI URL

```sh
$ doilookup -a "LeCun" -t "deep learning" | cut -d'|' -f3
http://dx.doi.org/10.1038/nature14539
```

### Look up many papers from a file

Put one `author|title` pair on each line of `papers.txt`:

```
sivakorn|I am Robot: (Deep) Learning to Break Semantic Image CAPTCHAs
He|Deep Residual Learning for Image Recognition
Vaswani|Attention is all you need
```

Then run:

```sh
$ while IFS='|' read -r author title; do
    doilookup -a "$author" -t "$title" || echo "not found: $title" >> missing.txt
  done < papers.txt > results.txt
```

Found DOIs go to `results.txt` and titles with no match are listed in `missing.txt`.

### Save the raw Crossref response

```sh
doilookup -a "sivakorn" -t "I am Robot" --html crossref.html
```

This is useful for debugging when a lookup returns nothing you expected.

## Library usage

```python
from doilookup import lookup

dois = lookup("sivakorn", "I am Robot: (Deep) Learning to Break Semantic Image CAPTCHAs")
print(dois)  # ['http://dx.doi.org/10.1109/EuroSP.2016.37']
```

`lookup(author, title, html=None, timeout=30)`:

- returns a list of DOI URLs, which is empty if nothing was found
- saves the raw Crossref response to the file named by `html`, if given
- gives up after `timeout` seconds
- raises `requests.RequestException` on network or HTTP errors

Handling errors and empty results:

```python
import requests
from doilookup import lookup

try:
    dois = lookup("He", "Deep Residual Learning for Image Recognition", timeout=10)
except requests.RequestException as exc:
    print("Crossref request failed:", exc)
else:
    print(dois[0] if dois else "no match")
```

## Development

```sh
git clone https://github.com/ssivakorn/doilookup.git
cd doilookup
python3 -m venv .venv && . .venv/bin/activate
pip install -e '.[test]'
pytest
```

The tests are offline: they replace the HTTP call with canned Crossref responses.

## Citation

If you use doilookup in your research, please cite it as:

> Suphannee Sivakorn. *doilookup: DOI lookup from author and title* (version 0.0.1). 2015. https://github.com/ssivakorn/doilookup

BibTeX:

```bibtex
@software{sivakorn_doilookup,
  author  = {Sivakorn, Suphannee},
  title   = {doilookup: {DOI} lookup from author and title},
  version = {0.0.1},
  year    = {2015},
  url     = {https://github.com/ssivakorn/doilookup}
}
```

## Acknowledgments

DOI metadata is provided by [Crossref](https://www.crossref.org/). Thanks to Crossref for running the guest query service.

## License

Released under the [GNU General Public License v3.0 or later](https://www.gnu.org/licenses/gpl-3.0.html). See [`LICENSE`](LICENSE) for the full text.
