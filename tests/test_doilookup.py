"""Offline tests: requests.post is replaced, so no network is used."""

import pytest
import requests

import doilookup
from doilookup import cli, core

SAMPLE_HTML = """
<html><body>
<a href="http://www.crossref.org/">Crossref</a>
<a href="http://dx.doi.org/10.1109/EuroSP.2016.37">10.1109/EuroSP.2016.37</a>
<a href='http://dx.doi.org/10.1000/second'>second</a>
</body></html>
"""


class FakeResponse:
    def __init__(self, text, status=200):
        self.text = text
        self.status = status

    def raise_for_status(self):
        if self.status >= 400:
            raise requests.HTTPError("{} error".format(self.status))


@pytest.fixture
def fake_post(monkeypatch):
    calls = []

    def install(text=SAMPLE_HTML, status=200, exc=None):
        def post(url, data=None, timeout=None):
            calls.append({"url": url, "data": data, "timeout": timeout})
            if exc:
                raise exc
            return FakeResponse(text, status)

        monkeypatch.setattr(core.requests, "post", post)
        return calls

    return install


def test_version():
    assert doilookup.__version__ == "0.0.1"


def test_lookup_returns_only_doi_links(fake_post):
    fake_post()
    assert doilookup.lookup("Sivakorn", "I am Robot") == [
        "http://dx.doi.org/10.1109/EuroSP.2016.37",
        "http://dx.doi.org/10.1000/second",
    ]


def test_lookup_sends_lowercased_query(fake_post):
    calls = fake_post()
    doilookup.lookup("Sivakorn", "I Am Robot", timeout=5)
    (call,) = calls
    assert call["url"] == core.SEARCH_URL
    assert call["data"]["auth2"] == "sivakorn"
    assert call["data"]["atitle2"] == "i am robot"
    assert call["data"]["queryType"] == "author-title"
    assert call["timeout"] == 5


def test_lookup_does_not_mutate_default_payload(fake_post):
    fake_post()
    doilookup.lookup("a", "b")
    assert core.PAYLOAD["auth2"] == "" and core.PAYLOAD["atitle2"] == ""


def test_lookup_no_match(fake_post):
    fake_post(text="<html>search not found</html>")
    assert doilookup.lookup("x", "y") == []


def test_lookup_saves_html(fake_post, tmp_path):
    fake_post()
    out = tmp_path / "out.html"
    doilookup.lookup("a", "b", html=str(out))
    assert out.read_text(encoding="utf-8") == SAMPLE_HTML


def test_lookup_raises_on_http_error(fake_post):
    fake_post(status=503)
    with pytest.raises(requests.HTTPError):
        doilookup.lookup("a", "b")


def test_cli_found_prints_to_stdout(fake_post, capsys):
    fake_post()
    assert cli.main(["-a", "sivakorn", "-t", "I am Robot"]) == 0
    out, err = capsys.readouterr()
    assert out.splitlines() == [
        "sivakorn|I am Robot|http://dx.doi.org/10.1109/EuroSP.2016.37",
        "sivakorn|I am Robot|http://dx.doi.org/10.1000/second",
    ]
    assert err == ""


def test_cli_not_found_exits_1(fake_post, capsys):
    fake_post(text="<html></html>")
    assert cli.main(["-a", "x", "-t", "y"]) == cli.EXIT_NOT_FOUND
    out, err = capsys.readouterr()
    assert out == ""
    assert "no DOI found" in err


def test_cli_network_error_exits_2(fake_post, capsys):
    fake_post(exc=requests.ConnectionError("boom"))
    assert cli.main(["-a", "x", "-t", "y"]) == cli.EXIT_ERROR
    assert "request to Crossref failed" in capsys.readouterr().err


def test_cli_version(capsys):
    with pytest.raises(SystemExit) as info:
        cli.main(["--version"])
    assert info.value.code == 0
    assert "doilookup 0.0.1" in capsys.readouterr().out
