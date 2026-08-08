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


def pytest_collection_finish(session):
    """Temporary debug: print resolved snapshot dirname info."""
    import pathlib
    import pytest_homeassistant_custom_component

    test_file = pathlib.Path(__file__).parent / "test_pysaj.py"
    snap_dir = test_file.parent / "snapshots"
    print(f"DEBUG phacc_file={pytest_homeassistant_custom_component.__file__}")
    print(f"DEBUG cwd={pathlib.Path.cwd()}")
    print(f"DEBUG test_file={test_file} exists={test_file.exists()}")
    print(f"DEBUG snap_dir={snap_dir} exists={snap_dir.exists()}")
    if snap_dir.exists():
        print(f"DEBUG contents={list(snap_dir.iterdir())}")
        f = snap_dir / "test_pysaj.ambr"
        if f.exists():
            print(f"DEBUG ambr size={f.stat().st_size}")
