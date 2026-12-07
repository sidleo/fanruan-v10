"""REST reportlet 路径里的 `+` 不能直传：平台多层解码会把它当空格（11300004）。"""

import httpx
import pytest

from frcli.client import FineReportClient
from frcli.models import ServerConfig


def _client(seen):
    def handler(request):
        seen.append(str(request.url))
        return httpx.Response(200, text='<TableData name="ds1"/>')
    cfg = ServerConfig(name="x", url="https://example.invalid/webroot/decision",
                       username="u", password="p", workspace="/webroot/decision")
    c = FineReportClient(cfg)
    c._http = httpx.Client(base_url="https://example.invalid", transport=httpx.MockTransport(handler),
                               follow_redirects=False)
    c._authenticated = True
    return c


def test_rest_reportlet_encodes_plus_and_strips_slash():
    assert FineReportClient._rest_reportlet("/a/(1+2月).cpt") == "a/(1%252B2月).cpt"
    assert FineReportClient._rest_reportlet("a/b.cpt") == "a/b.cpt"


def test_report_info_request_encodes_plus():
    seen = []
    c = _client(seen)
    c.get_report_info("a/(1+2月).cpt")
    assert seen
    # httpx 再编码一层 → 线上 %25252B，平台解码后还原成 +
    assert "%25252B" in seen[0]
    assert "(1+2" not in seen[0]


def test_normal_path_is_unchanged():
    seen = []
    c = _client(seen)
    c.get_report_info("a/b.cpt")
    assert "a%2Fb.cpt" in seen[0]
    assert "%2525" not in seen[0]
