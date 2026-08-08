"""Tests for safe mode integration."""
from unittest.mock import AsyncMock, patch

from homeassistant.const import (
    CONF_HOST,
    CONF_NAME,
    CONF_PASSWORD,
    CONF_TYPE,
    CONF_USERNAME,
)
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.saj import DOMAIN, SAJDataUpdateCoordinator
from homeassistant.config_entries import ConfigEntryState


async def test_setup_and_unload(hass):
    """Test entry setup and unload."""
    config_entry = MockConfigEntry(
        domain=DOMAIN,
        data={
            CONF_NAME: "",
            CONF_TYPE: "wifi",
            CONF_HOST: "192.168.0.32",
            CONF_USERNAME: "admin",
            CONF_PASSWORD: "admin",
        },
    )
    config_entry.add_to_hass(hass)
    with patch(
        "custom_components.saj.coordinator._init_pysaj", return_value=AsyncMock()
    ):
        assert await hass.config_entries.async_setup(config_entry.entry_id)
        assert config_entry.state is ConfigEntryState.LOADED
        inverter = hass.data[DOMAIN][config_entry.entry_id]
        assert isinstance(inverter, SAJDataUpdateCoordinator)

        assert await hass.config_entries.async_unload(config_entry.entry_id)
        assert config_entry.state is ConfigEntryState.NOT_LOADED
        assert hass.data[DOMAIN] == {}
