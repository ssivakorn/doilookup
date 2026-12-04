# doi-tools

A small command-line tool that finds the DOI (Digital Object Identifier) of a published paper from the author's last name and the paper's title.

Lookups use the [Crossref](https://www.crossref.org/) guest query service.

## Requirements

- Python 3
- [`requests`](https://pypi.org/project/requests/)

```sh
pip install requests
```

## Installation

```sh
git clone https://github.com/ssivakorn/doi-tools.git
cd doi-tools
```

## Usage

```sh
python3 doilookup.py -a <author-lastname> -t "<paper title>" [--html <file>]
```

| Option | Required | Description |
|---|---|---|
| `-a`, `--author` | yes | Last name of one of the paper's authors |
| `-t`, `--title` | yes | Paper title (case-insensitive) |
| `--html FILE` | no | Also save the raw HTML response from Crossref to `FILE` |
| `-h`, `--help` | no | Show help and exit |

### Output format

Each match is printed on its own line as:

```
author|title|doi_url
```

If Crossref returns several matches, you get one line per match.

### Notes

- **Results are written to stderr**, not stdout. To capture them in a file or pipe them to another command, redirect stderr:

  ```sh
  python3 doilookup.py -a "sivakorn" -t "I am Robot" 2> results.txt
  python3 doilookup.py -a "sivakorn" -t "I am Robot" 2>&1 | cut -d'|' -f3
  ```

- **No match means no output.** The tool still exits with status `0`, so check whether any output was produced rather than relying on the exit code.
- Every lookup sends a live request to Crossref, so you need network access. Please keep request volumes reasonable.
- Results come from parsing Crossref's HTML results page. If Crossref changes that page, the tool may stop returning results.

## Examples

All outputs below are from real runs against Crossref.

### Look up a single paper

```sh
$ python3 doilookup.py -a "sivakorn" -t "I am Robot: (Deep) Learning to Break Semantic Image CAPTCHAs"
sivakorn|I am Robot: (Deep) Learning to Break Semantic Image CAPTCHAs|http://dx.doi.org/10.1109/EuroSP.2016.37
```

```sh
$ python3 doilookup.py -a "He" -t "Deep Residual Learning for Image Recognition"
He|Deep Residual Learning for Image Recognition|http://dx.doi.org/10.1109/CVPR.2016.90
```

Titles are matched case-insensitively:

```sh
$ python3 doilookup.py -a "LeCun" -t "deep learning"
LeCun|deep learning|http://dx.doi.org/10.1038/nature14539
```

### Print only the DOI URL

```sh
$ python3 doilookup.py -a "sivakorn" -t "I am Robot: (Deep) Learning to Break Semantic Image CAPTCHAs" 2>&1 | cut -d'|' -f3
http://dx.doi.org/10.1109/EuroSP.2016.37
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
    python3 doilookup.py -a "$author" -t "$title" 2>&1
  done < papers.txt
sivakorn|I am Robot: (Deep) Learning to Break Semantic Image CAPTCHAs|http://dx.doi.org/10.1109/EuroSP.2016.37
He|Deep Residual Learning for Image Recognition|http://dx.doi.org/10.1109/CVPR.2016.90
```

The third paper printed nothing because Crossref returned no match for it (see [Notes](#notes) above).

### Save the raw Crossref response

```sh
python3 doilookup.py -a "sivakorn" -t "I am Robot" --html crossref.html
```

This is useful for debugging when a lookup returns nothing you expected.

## Using it from Python

```python
from doilookup import lookup

dois = lookup("sivakorn", "I am Robot: (Deep) Learning to Break Semantic Image CAPTCHAs")
print(dois)  # ['http://dx.doi.org/10.1109/EuroSP.2016.37']
```

`lookup(author, title, html=None)` returns a list of DOI URLs (empty if nothing was found). Pass a filename as `html` to also save the raw response.

## Citation

If you use doi-tools in your research, please cite it as:

> Suphannee Sivakorn. *doi-tools: DOI lookup from author and title*. 2015. https://github.com/ssivakorn/doi-tools

BibTeX:

```bibtex
@software{sivakorn_doi_tools,
  author = {Sivakorn, Suphannee},
  title  = {doi-tools: {DOI} lookup from author and title},
  year   = {2015},
  url    = {https://github.com/ssivakorn/doi-tools}
}
```

## Acknowledgments

DOI metadata is provided by [Crossref](https://www.crossref.org/). Thanks to Crossref for running the guest query service.

## License

Released under the [GNU General Public License v3.0 or later](https://www.gnu.org/licenses/gpl-3.0.html). See the header of `doilookup.py` for details.
