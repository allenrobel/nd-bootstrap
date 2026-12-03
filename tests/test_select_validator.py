"""Unit tests for NdBootstrap.select_validator (pre-flight validator choice per ND firmware version)."""

import pytest

from nd_bootstrap.bootstrap import NdBootstrap
from nd_bootstrap.ntp import NdNtpServersValidate
from nd_bootstrap.remote_services import NdVerifyRemoteServices


@pytest.fixture(name="bootstrap")
def fixture_bootstrap() -> NdBootstrap:
    """An NdBootstrap with only what select_validator reads (no session, no config)."""
    instance = NdBootstrap.__new__(NdBootstrap)
    instance.class_name = "NdBootstrap"
    return instance


def test_select_validator_44_is_recognized(bootstrap: NdBootstrap, capsys: pytest.CaptureFixture[str]) -> None:
    """ND 4.4.1.93 serves /v2/bootstrap/verifyntp (dry run, 2026-12-03) and is a known version."""
    validator = bootstrap.select_validator("4.4.1.93")
    out = capsys.readouterr().out
    assert isinstance(validator, NdNtpServersValidate)
    assert "ND 4.4.1.93: using NTP pre-flight validation." in out
    assert "unrecognized" not in out


@pytest.mark.parametrize("version", ["4.2.1.4", "4.2.1.10"])
def test_select_validator_421_uses_remote_services(bootstrap: NdBootstrap, version: str) -> None:
    assert isinstance(bootstrap.select_validator(version), NdVerifyRemoteServices)


def test_select_validator_43_uses_ntp(bootstrap: NdBootstrap, capsys: pytest.CaptureFixture[str]) -> None:
    assert isinstance(bootstrap.select_validator("4.3.1.175"), NdNtpServersValidate)
    assert "unrecognized" not in capsys.readouterr().out


def test_select_validator_unknown_version_warns(bootstrap: NdBootstrap, capsys: pytest.CaptureFixture[str]) -> None:
    assert isinstance(bootstrap.select_validator("5.0.1.1"), NdNtpServersValidate)
    assert "unrecognized version" in capsys.readouterr().out
