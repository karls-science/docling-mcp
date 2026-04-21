"""Unit tests for shared module helpers."""

import importlib

import pytest

from docling_mcp import shared


@pytest.fixture
def clean_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for var in (
        "DOCLING_MCP_ALLOWED_HOSTS",
        "DOCLING_MCP_ALLOWED_ORIGINS",
        "DOCLING_MCP_DISABLE_DNS_REBINDING_PROTECTION",
    ):
        monkeypatch.delenv(var, raising=False)


def test_transport_security_from_env_unset_returns_none(clean_env: None) -> None:
    assert shared._transport_security_from_env() is None


def test_transport_security_from_env_allowed_hosts(
    monkeypatch: pytest.MonkeyPatch, clean_env: None
) -> None:
    monkeypatch.setenv(
        "DOCLING_MCP_ALLOWED_HOSTS",
        "localhost:8000, 10.0.0.5:8000 ,example.com:*",
    )
    settings = shared._transport_security_from_env()
    assert settings is not None
    assert settings.enable_dns_rebinding_protection is True
    assert settings.allowed_hosts == [
        "localhost:8000",
        "10.0.0.5:8000",
        "example.com:*",
    ]
    assert settings.allowed_origins == []


def test_transport_security_from_env_allowed_origins_only(
    monkeypatch: pytest.MonkeyPatch, clean_env: None
) -> None:
    monkeypatch.setenv(
        "DOCLING_MCP_ALLOWED_ORIGINS",
        "http://localhost:8000,https://example.com",
    )
    settings = shared._transport_security_from_env()
    assert settings is not None
    assert settings.allowed_hosts == []
    assert settings.allowed_origins == [
        "http://localhost:8000",
        "https://example.com",
    ]


@pytest.mark.parametrize("value", ["1", "true", "TRUE", "Yes", "on"])
def test_transport_security_from_env_disable_flag(
    monkeypatch: pytest.MonkeyPatch, clean_env: None, value: str
) -> None:
    monkeypatch.setenv("DOCLING_MCP_DISABLE_DNS_REBINDING_PROTECTION", value)
    monkeypatch.setenv("DOCLING_MCP_ALLOWED_HOSTS", "ignored.example.com:8000")
    settings = shared._transport_security_from_env()
    assert settings is not None
    assert settings.enable_dns_rebinding_protection is False


def test_transport_security_from_env_disable_flag_falsy(
    monkeypatch: pytest.MonkeyPatch, clean_env: None
) -> None:
    monkeypatch.setenv("DOCLING_MCP_DISABLE_DNS_REBINDING_PROTECTION", "0")
    settings = shared._transport_security_from_env()
    assert settings is None


def test_split_csv_handles_empty_and_whitespace() -> None:
    assert shared._split_csv(None) == []
    assert shared._split_csv("") == []
    assert shared._split_csv(" , ,") == []
    assert shared._split_csv("a, b ,c") == ["a", "b", "c"]


def test_shared_mcp_instance_reflects_env_on_import(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv(
        "DOCLING_MCP_ALLOWED_HOSTS",
        "localhost:9999,10.1.2.3:9999",
    )
    monkeypatch.delenv("DOCLING_MCP_ALLOWED_ORIGINS", raising=False)
    monkeypatch.delenv("DOCLING_MCP_DISABLE_DNS_REBINDING_PROTECTION", raising=False)
    reloaded = importlib.reload(shared)
    try:
        transport_security = reloaded.mcp.settings.transport_security
        assert transport_security is not None
        assert transport_security.allowed_hosts == [
            "localhost:9999",
            "10.1.2.3:9999",
        ]
    finally:
        # Restore the module's default-env state for other tests
        monkeypatch.delenv("DOCLING_MCP_ALLOWED_HOSTS", raising=False)
        importlib.reload(shared)
