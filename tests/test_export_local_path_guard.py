"""export 只支持服务端模板路径：本地文件路径要在发请求前拦住。"""

import pytest
from click.testing import CliRunner

from frcli.commands import export as export_cmd
from frcli.exceptions import ExportError


def test_local_absolute_path_is_rejected():
    with pytest.raises(ExportError, match="只支持服务端模板路径"):
        export_cmd._assert_server_path("/tmp/any.cpt")


def test_local_relative_path_is_rejected(tmp_path, monkeypatch):
    f = tmp_path / "x.cpt"
    f.write_text("<WorkBook/>", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    with pytest.raises(ExportError, match="只支持服务端模板路径"):
        export_cmd._assert_server_path("x.cpt")


def test_server_path_is_allowed():
    export_cmd._assert_server_path("demo_group/demo_user/x.cpt")


def test_cli_blocks_local_path_with_actionable_message():
    """真实会话（2026-11-30）：传本地 .cpt 曾得到平台「当前账号无此接口权限」，白查权限。"""
    r = CliRunner().invoke(export_cmd.export_excel, ["/tmp/any.cpt"])
    assert r.exit_code == 1
    assert "只支持服务端模板路径" in r.output
    assert "report upload" in r.output
