from pathlib import Path

import pytest

from launcher.account_manager import AccountManager


def test_offline_requires_microsoft(tmp_path: Path):
    manager = AccountManager(str(tmp_path / "accounts.json"))
    with pytest.raises(ValueError):
        manager.add_offline_account("OfflinePlayer", None)


def test_offline_allowed_after_microsoft(tmp_path: Path):
    manager = AccountManager(str(tmp_path / "accounts.json"))
    manager.add_microsoft_account("MSUser", "a", "b", "ms-sub")
    account = manager.add_offline_account("OfflinePlayer", "ms-sub")
    assert account.account_type == "offline"
