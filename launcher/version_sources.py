from __future__ import annotations

import xml.etree.ElementTree as ET

import requests


def fetch_vanilla_versions(limit: int = 20) -> list[str]:
    data = requests.get("https://launchermeta.mojang.com/mc/game/version_manifest_v2.json", timeout=20).json()
    return [v["id"] for v in data["versions"][:limit]]


def fetch_fabric_versions(limit: int = 20) -> list[str]:
    data = requests.get("https://meta.fabricmc.net/v2/versions/loader", timeout=20).json()
    versions: list[str] = []
    for item in data[:limit]:
        versions.append(f"{item['intermediary']['version']}+fabric-{item['loader']['version']}")
    return versions


def _fetch_maven_versions(metadata_url: str, limit: int = 20) -> list[str]:
    raw = requests.get(metadata_url, timeout=20).text
    root = ET.fromstring(raw)
    versions = [e.text for e in root.findall(".//version") if e.text]
    return list(reversed(versions[-limit:]))


def fetch_forge_versions(limit: int = 20) -> list[str]:
    return _fetch_maven_versions("https://maven.minecraftforge.net/net/minecraftforge/forge/maven-metadata.xml", limit)


def fetch_neoforge_versions(limit: int = 20) -> list[str]:
    return _fetch_maven_versions("https://maven.neoforged.net/releases/net/neoforged/neoforge/maven-metadata.xml", limit)
