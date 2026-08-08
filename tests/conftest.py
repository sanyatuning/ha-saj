"""Fixtures for testing."""
from unittest.mock import Mock, patch

import pytest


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


import sys
from syrupy.extensions.amber.serializer import AmberDataSerializer

_orig_read_file = AmberDataSerializer.read_file.__func__


def _debug_read_file(cls, filepath):
    import pathlib

    p = pathlib.Path(filepath)
    result = _orig_read_file(cls, filepath)
    print(
        f"DEBUG read_file path={filepath} exists={p.exists()} "
        f"has_snapshots={result.has_snapshots} names={[s.name for s in result]}",
        file=sys.stderr,
    )
    return result


AmberDataSerializer.read_file = classmethod(_debug_read_file)
