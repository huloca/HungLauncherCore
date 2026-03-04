from __future__ import annotations

from dataclasses import asdict
from typing import Optional

from launcher.models import Account
from launcher.storage import JsonStore


class AccountManager:
    def __init__(self, db_path: str = ".launcher/accounts.json"):
        self.store = JsonStore(db_path)
        self.accounts: list[Account] = []
        self._load()

    def _load(self) -> None:
        payload = self.store.load()
        self.accounts = [Account(**item) for item in payload.get("accounts", [])]

    def _save(self) -> None:
        self.store.save({"accounts": [asdict(account) for account in self.accounts]})

    def add_microsoft_account(self, username: str, access_token: str, refresh_token: str, microsoft_sub: str) -> Account:
        account = Account(
            username=username,
            account_type="microsoft",
            access_token=access_token,
            refresh_token=refresh_token,
            microsoft_sub=microsoft_sub,
        )
        self.accounts.append(account)
        self._save()
        return account

    def add_offline_account(self, username: str, linked_microsoft_sub: Optional[str]) -> Account:
        if not linked_microsoft_sub:
            raise ValueError("Microsoft account login is required before creating offline profiles.")

        account = Account(username=username, account_type="offline", microsoft_sub=linked_microsoft_sub)
        self.accounts.append(account)
        self._save()
        return account

    def list_accounts(self) -> list[Account]:
        return list(self.accounts)

    def first_microsoft_account(self) -> Optional[Account]:
        return next((a for a in self.accounts if a.account_type == "microsoft"), None)
