from __future__ import annotations

from pathlib import Path

from launcher.models import InstallProfile


class Installer:
    def install(self, profile: InstallProfile) -> Path:
        target = Path(profile.install_path)
        target.mkdir(parents=True, exist_ok=True)
        manifest = target / "profile.txt"
        manifest.write_text(
            "\n".join(
                [
                    f"minecraft_version={profile.minecraft_version}",
                    f"loader={profile.loader}",
                    f"loader_version={profile.loader_version or ''}",
                ]
            ),
            encoding="utf-8",
        )
        # Real implementation would download official installers and execute them.
        return manifest
