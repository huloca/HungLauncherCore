from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Account:
    username: str
    account_type: str  # microsoft | offline
    access_token: Optional[str] = None
    refresh_token: Optional[str] = None
    microsoft_sub: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())


@dataclass
class InstallProfile:
    minecraft_version: str
    loader: str  # vanilla | forge | fabric | neoforge
    loader_version: Optional[str] = None
    install_path: str = "./instances/default"
