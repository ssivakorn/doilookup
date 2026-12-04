"""Command-line interface: ``doilookup -a AUTHOR -t TITLE``."""

import argparse
import sys

import requests

from . import __version__
from .core import lookup

EXIT_NOT_FOUND = 1
EXIT_ERROR = 2


def build_parser():
    parser = argparse.ArgumentParser(
        prog="doilookup",
        description="Look up a paper's DOI from an author's last name and the title.",
    )
    parser.add_argument("-a", "--author", required=True, help="author's last name")
    parser.add_argument("-t", "--title", required=True, help="paper title")
    parser.add_argument(
        "--html", metavar="FILE", help="also save the raw Crossref HTML response to FILE"
    )
    parser.add_argument(
        "-V", "--version", action="version", version="%(prog)s " + __version__
    )
    return parser


def main(argv=None):
    """Run the CLI and return an exit code.

    Each match is printed to stdout as ``author|title|doi_url``.
    Exit codes: 0 found, 1 no match, 2 network/HTTP error.
    """
    args = build_parser().parse_args(argv)

    try:
        founds = lookup(args.author, args.title, args.html)
    except requests.RequestException as exc:
        print("doilookup: request to Crossref failed: {}".format(exc), file=sys.stderr)
        return EXIT_ERROR

    if not founds:
        print(
            "doilookup: no DOI found for author={!r} title={!r}".format(
                args.author, args.title
            ),
            file=sys.stderr,
        )
        return EXIT_NOT_FOUND

    for url in founds:
        print("{}|{}|{}".format(args.author, args.title, url))
    return 0


if __name__ == "__main__":
    sys.exit(main())
