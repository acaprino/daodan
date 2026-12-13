"""Network policy and transfer limits tested entirely with in-memory HTTP responses."""
import http.client
import io
import urllib.error
import urllib.request

import pytest

from daodan.security import sources, transport


@pytest.mark.parametrize("base", [
    "http://example.org", "https://10.2.3.4", "https://name:secret@example.org", "https://example.org/feed?q=x",
    "https://example.org/#token", "https://updates.example.org/../other", "file:///tmp/catalog", "https://host:0",
])
def test_bad_mirror_configuration_is_rejected_before_io(base):
    with pytest.raises(ValueError):
        transport.subscriber(base)


def test_update_and_mirror_have_separate_scopes(monkeypatch):
    calls = []
    monkeypatch.setattr(transport, "_get", lambda url, stream, **options: calls.append((url, options)))
    base = "https://updates.example.org/team"
    fetch = transport.subscriber(base + "/")
    fetch(base + "/v1/index.json", None)
    fetch(base + "/v1/npm.jsonl.gz", None)
    transport.download(sources.FEEDS["kev"], None)
    for url in (sources.FEEDS["npm"], base + "/signing.key", base + "/v1/index.json?query", base + "/v1/other.jsonl.gz"):
        with pytest.raises(ValueError):
            fetch(url, None)
    with pytest.raises(ValueError):
        transport.download(base + "/v1/index.json", None)
    assert len(calls) == 3 and calls[0][1]["limit"] == 65536
    assert calls[1][1]["local"] is False
    transport.subscriber("http://127.0.0.1:8765")("http://127.0.0.1:8765/v1/index.json", None)
    assert calls[-1][1]["local"] is True


def test_only_the_dated_epss_redirect_is_accepted():
    original = urllib.request.Request(sources.FEEDS["epss"])
    redirect = transport._Redirect().redirect_request
    dated = redirect(original, None, 302, "", {}, "/epss_scores-2026-03-14.csv.gz")
    assert dated.full_url == original.full_url.replace("current", "2026-03-14")
    for start, target in [(original, "/epss_scores-2026-02-31.csv.gz"), (original, dated.full_url + "?extra"),
                          (original, "https://other.example.org/epss_scores-2026-03-14.csv.gz"),
                          (dated, original.full_url), (urllib.request.Request(sources.FEEDS["kev"]), dated.full_url)]:
        with pytest.raises(ValueError):
            redirect(start, None, 302, "", {}, target)


class Response(io.BytesIO):
    status = 200

    def __init__(self, body, length=None):
        super().__init__(body)
        self.headers = {"Content-Length": str(length)} if length is not None else {}


def test_retry_resets_destination_and_honors_retry_after(monkeypatch):
    delays = []
    monkeypatch.setattr(transport.time, "sleep", delays.append)
    replies = iter([urllib.error.HTTPError("", 429, "", {"Retry-After": "2"}, None),
                    Response(b"incomplete", 13), Response(b"good", 4)])

    def open_response(*args, **kwargs):
        reply = next(replies)
        if isinstance(reply, Exception):
            raise reply
        return reply

    monkeypatch.setattr(urllib.request.OpenerDirector, "open", open_response)
    output = io.BytesIO()
    transport.download(sources.FEEDS["pypi"], output)
    assert output.read() == b"good" and len(delays) == 2 and delays[0] == 2
    assert transport._delay(urllib.error.HTTPError("", 403, "", {}, None), 0) is None
    assert transport._delay(urllib.error.HTTPError("", 503, "", {"Retry-After": "120"}, None), 0) is None


def test_limits_cover_short_oversized_and_decompressed_streams():
    for response in (Response(b"ok", 4), Response(b"oversized")):
        with pytest.raises(ValueError, match="too large"):
            transport._copy(response, io.BytesIO(), 3, float("inf"))
    with pytest.raises(http.client.IncompleteRead):
        transport._copy(Response(b"a", 3), io.BytesIO(), 3, float("inf"))
    with pytest.raises(TimeoutError):
        transport._copy(Response(b"x"), io.BytesIO(), 3, 0)
    for body in (b"long line", b"a\nb\nc\n"):
        with pytest.raises(ValueError, match="too large"):
            list(sources.bounded_lines(io.BytesIO(body), width=4, total=5))


def test_direct_tls_does_not_dial_a_nonpublic_answer(monkeypatch):
    monkeypatch.setattr(transport, "connect_public", lambda *args, **kw: None)
    with pytest.raises(ValueError, match="public address"):
        transport._dial(("updates.example.org", 443), 5)


def test_subscription_token_stays_on_the_mirror_and_only_known_digests_are_requested(monkeypatch):
    requests = []

    def respond(self, request, **kwargs):
        requests.append((request.full_url, request.get_header("Authorization")))
        return Response(b"ok")

    monkeypatch.setattr(urllib.request.OpenerDirector, "open", respond)
    base = "https://updates.example.org/team"
    fetch = transport.subscriber(base, token="subscription")
    digest = "f" * 64
    url = f"{base}/v1/by-sha256/{digest}/npm.jsonl.gz"
    fetch(url, io.BytesIO())
    for bad in (url.replace(digest, digest[1:]), url.replace(digest, "z" * 64),
                url.replace("npm.", "unknown."), url + "?query", sources.FEEDS["epss"]):
        with pytest.raises(ValueError):
            fetch(bad, io.BytesIO())
    transport.download(sources.FEEDS["kev"], io.BytesIO())
    assert requests == [(url, "Bearer subscription"), (sources.FEEDS["kev"], None)]
