"""Fixtures for testing."""
from unittest.mock import Mock, patch

import pytest
from pytest_homeassistant_custom_component.syrupy import HomeAssistantSnapshotExtension


@pytest.fixture
def snapshot(snapshot):
    """Pin the HA snapshot extension.

    syrupy's built-in "snapshot" fixture and this plugin's override share a
    name; which one wins depends on pytest plugin registration order, which
    isn't stable across environments. Redefining it here in conftest.py
    forces the HA extension deterministically, since conftest fixtures
    always take precedence over plugin-provided ones.
    """
    return snapshot.use_extension(HomeAssistantSnapshotExtension)


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    yield


@pytest.fixture(name="inverter", scope="module")
def remote_fixture():
    """Patch the SAJDataUpdateCoordinator."""

    with patch(
        "custom_components.saj.config_flow.SAJDataUpdateCoordinator"
    ) as inverter_class, patch(
        "custom_components.saj.async_setup_entry", return_value=True
    ):
        inverter = Mock()
        inverter.error = None

        async def mock_connect():
            if inverter.error:
                err = inverter.error
                inverter.error = None
                raise err

        inverter.connect = mock_connect
        inverter.get_enabled_sensors = lambda: ["a", "b"]
        inverter.name = "mock inverter name"
        inverter.serialnumber = "mock_serial_123"
        inverter_class.return_value = inverter
        yield inverter
