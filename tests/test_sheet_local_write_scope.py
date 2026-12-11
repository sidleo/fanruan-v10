"""`report sheet --local --apply` 写的是本地文件，不应要求服务端写范围。"""

from click.testing import CliRunner

from frcli.commands import report as report_cmd
from frcli.exceptions import ApiError


def _run(monkeypatch, args):
    monkeypatch.setattr(report_cmd, "_template_config", lambda *a, **k: object())
    monkeypatch.setattr(report_cmd.reportops, "edit_sheet",
                        lambda *a, **k: {"status": "ok", "changed": True, "changes": []})
    return CliRunner().invoke(report_cmd.report_sheet, args)


def test_local_apply_does_not_require_write_scope(monkeypatch):
    def boom(*a, **k):
        raise ApiError("写操作未指定范围，已拒绝")
    monkeypatch.setattr(report_cmd, "assert_write_scope", boom)
    r = _run(monkeypatch, ["/tmp/x.cpt", "--add", "S2", "--apply", "--local", "-o", "/tmp/out.cpt"])
    assert r.exit_code == 0, r.output
    assert "写操作未指定范围" not in r.output


def test_remote_apply_still_requires_write_scope(monkeypatch):
    called = {}
    def guard(path, any_path=False):
        called["path"] = path
        raise ApiError("写操作未指定范围，已拒绝")
    monkeypatch.setattr(report_cmd, "assert_write_scope", guard)
    r = _run(monkeypatch, ["demo_group/demo_user/x.cpt", "--add", "S2", "--apply"])
    assert r.exit_code == 1
    assert "写操作未指定范围" in r.output
    assert called["path"] == "demo_group/demo_user/x.cpt"
