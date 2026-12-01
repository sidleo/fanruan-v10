"""平台重定向出错页（404.cpt）：原因藏在隐藏 input，不是 detail-message。"""

import pytest

from frcli.client import _html_error_reason, assert_export_magic
from frcli.exceptions import ExportError

# 2026-12-01 真实会话产物形态（属性顺序 value 在 name 前，原因是数字实体编码）
REDIRECT_PAGE = """<html>
<head><meta http-equiv="Content-Type" content="text/html; charset=GBK"></head>
<body>
<form id="fine-redirect-defined-form" method="post" action="/webroot/decision/view/report?viewlet=404.cpt&op=write">
    <input value="&#38169;&#35823;&#20195;&#30721;&#58;11300004 &#27809;&#26377;&#25214;&#21040;&#27169;&#26495;&#25991;&#20214;&#58;reportlets&#47;demo&#47;x.cpt" type="hidden" name="message"/>
</form>
</body>
</html>"""


def test_redirect_form_reason_is_extracted():
    reason = _html_error_reason(REDIRECT_PAGE)
    assert "11300004" in reason
    assert "没有找到模板文件" in reason


def test_csv_export_redirect_page_reports_platform_reason(tmp_path):
    p = tmp_path / "x.csv"
    p.write_text(REDIRECT_PAGE, encoding="utf-8")
    with pytest.raises(ExportError) as ei:
        assert_export_magic(p, "csv")
    msg = str(ei.value)
    assert "11300004" in msg
    assert "没有找到模板文件" in msg
    assert "核对服务端路径" in msg
