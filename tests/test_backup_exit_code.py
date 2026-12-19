"""Провал бэкапа обязан давать ненулевой код выхода.

S02 (19.12.2026): `obsidian-bridge backup` с пустым rclone remote печатал красную панель и выходил с 0,
healthchecks 38 ночей подряд показывал «up». Код выхода должен отражать провал.
"""
from click.testing import CliRunner

from obsidian_bridge.cli import cli


def _vault(tmp_path):
    v = tmp_path / "vault"
    v.mkdir()
    (v / "note.md").write_text("# x\n", encoding="utf-8")
    return v


def test_backup_with_empty_remote_exits_nonzero(tmp_path, monkeypatch):
    monkeypatch.setenv("OBSIDIAN_BRIDGE_BACKUP_RCLONE_REMOTE", "")
    result = CliRunner().invoke(cli, ["--vault", str(_vault(tmp_path)), "backup"])
    assert result.exit_code != 0


def test_backup_dry_run_without_rclone_exits_nonzero(tmp_path, monkeypatch):
    import obsidian_bridge.backup as b

    def no_rclone(self):
        raise RuntimeError("rclone not installed")

    monkeypatch.setattr(b.BackupManager, "check_rclone", no_rclone)
    result = CliRunner().invoke(cli, ["--vault", str(_vault(tmp_path)), "backup", "--dry-run"])
    assert result.exit_code != 0
