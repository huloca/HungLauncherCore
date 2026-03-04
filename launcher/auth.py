from __future__ import annotations

import time
from dataclasses import dataclass

import requests


@dataclass
class MicrosoftAuthResult:
    access_token: str
    refresh_token: str
    username: str
    microsoft_sub: str


class Auth0MicrosoftLogin:
    """
    Uses Auth0 Device Authorization flow configured with a Microsoft social connection.

    Required Auth0 setup:
    - Native application enabled for Device Flow
    - Microsoft social connection linked to the application
    - Scopes include: openid profile offline_access
    """

    def __init__(self, domain: str, client_id: str, audience: str | None = None):
        self.domain = domain
        self.client_id = client_id
        self.audience = audience

    def login(self) -> MicrosoftAuthResult:
        device_code_payload = {
            "client_id": self.client_id,
            "scope": "openid profile offline_access",
        }
        if self.audience:
            device_code_payload["audience"] = self.audience

        auth_resp = requests.post(
            f"https://{self.domain}/oauth/device/code",
            data=device_code_payload,
            timeout=20,
        )
        auth_resp.raise_for_status()
        auth_data = auth_resp.json()

        print("Open this URL and enter the code to login with Microsoft via Auth0:")
        print(f"{auth_data['verification_uri_complete']}")

        interval = int(auth_data.get("interval", 5))
        while True:
            token_resp = requests.post(
                f"https://{self.domain}/oauth/token",
                data={
                    "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
                    "client_id": self.client_id,
                    "device_code": auth_data["device_code"],
                },
                timeout=20,
            )
            data = token_resp.json()

            if token_resp.status_code == 200:
                userinfo_resp = requests.get(
                    f"https://{self.domain}/userinfo",
                    headers={"Authorization": f"Bearer {data['access_token']}"},
                    timeout=20,
                )
                userinfo_resp.raise_for_status()
                user = userinfo_resp.json()
                return MicrosoftAuthResult(
                    access_token=data["access_token"],
                    refresh_token=data.get("refresh_token", ""),
                    username=user.get("name") or user.get("nickname") or user["sub"],
                    microsoft_sub=user["sub"],
                )

            error = data.get("error")
            if error in {"authorization_pending", "slow_down"}:
                time.sleep(interval)
                continue

            raise RuntimeError(f"Auth0 login failed: {data}")
