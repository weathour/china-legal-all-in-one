"""Connector registry for optional legal sources."""

from __future__ import annotations

from .base import SourceConnector
from .official_web import OfficialPublicSourceConnector
from .pkulaw import PKULawMCPConnector


CONNECTOR_FACTORIES = {
    "official": OfficialPublicSourceConnector,
    "official-public": OfficialPublicSourceConnector,
    "official-public-sources": OfficialPublicSourceConnector,
    "pkulaw": PKULawMCPConnector,
    "pkulaw-mcp": PKULawMCPConnector,
    "beida-fabao": PKULawMCPConnector,
}


def get_connector(provider: str) -> SourceConnector:
    key = provider.strip().lower()
    try:
        return CONNECTOR_FACTORIES[key]()
    except KeyError as exc:
        raise ValueError(f"unknown source provider: {provider}") from exc


def list_connectors() -> list[SourceConnector]:
    return [OfficialPublicSourceConnector(), PKULawMCPConnector()]
