# Copyright (c) 2015 Suphannee Sivakorn
#
# This program is free software; you can redistribute it and/or
# modify it under the terms of the GNU General Public License as
# published by the Free Software Foundation; either version 3 of the
# License, or (at your option) any later version.
#
# This program is distributed in the hope that it will be useful, but
# WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU
# General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program; if not, write to the Free Software
# Foundation, Inc., 59 Temple Place, Suite 330, Boston, MA 02111-1307
# USA

"""DOI lookup against the Crossref guest query service."""

import re

import requests

# Results generated from crossref.org database. Thank you!
SEARCH_URL = "https://doi.crossref.org/guestquery"
DOI_URL_PREFIX = "http://dx.doi.org/"
DEFAULT_TIMEOUT = 30  # seconds

# Form fields Crossref expects; "auth2" and "atitle2" are filled per query.
PAYLOAD = {
    "queryType": "author-title",
    "auth2": "",  # author
    "atitle2": "",  # title
    "multi_hit": "true",
    "article_title_search": "Search",
}

_HREF_RE = re.compile(r"""<a href="?'?([^"'>]*)""")


def lookup(author, title, html=None, timeout=DEFAULT_TIMEOUT):
    """Look up DOIs for a paper on Crossref.

    :param author:  last name of one of the paper's authors
    :param title:   paper title (case-insensitive)
    :param html:    optional file name to save the raw Crossref HTML response to
    :param timeout: request timeout in seconds

    :return: list of DOI URLs found (empty if there was no match)
    :raises requests.RequestException: on network or HTTP errors
    """
    payload = dict(PAYLOAD)
    payload["auth2"] = author.lower()
    payload["atitle2"] = title.lower()

    response = requests.post(SEARCH_URL, data=payload, timeout=timeout)
    response.raise_for_status()
    body = response.text

    if html:
        with open(html, "w", encoding="utf-8") as filep:
            filep.write(body)

    return [url for url in _HREF_RE.findall(body) if DOI_URL_PREFIX in url]
