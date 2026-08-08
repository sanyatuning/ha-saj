"""Tests for pysaj package."""

import pytest
from aiohttp import web
from pytest_homeassistant_custom_component.common import load_fixture
from syrupy import SnapshotAssertion

from custom_components.saj.pysaj import SAJ, Sensors

testdata_eth = [
    "status1.xml",
    "status2.xml",
    "status3.xml",
]
testdata_wifi = [
    (0, "15020J2012EN02905"),
    (1, "21030G1628XXYYYYY"),
    (2, "14020G1728EN19744"),
]


async def _saj_server(aiohttp_server, routes):
    app = web.Application()
    for path, body in routes.items():

        async def handler(request, body=body):
            return web.Response(text=body)

        app.router.add_get(path, handler)
    server = await aiohttp_server(app)
    return f"{server.host}:{server.port}"


@pytest.mark.usefixtures("socket_enabled")
@pytest.mark.parametrize("name", testdata_eth)
async def test_eth(name, aiohttp_server, snapshot: SnapshotAssertion):
    wifi = False
    info_eth = load_fixture("info.xml")
    status_eth = load_fixture(name)
    host = await _saj_server(
        aiohttp_server,
        {
            "/equipment_data.xml": info_eth,
            "/real_time_data.xml": status_eth,
        },
    )

    sensors = Sensors(wifi)
    saj = SAJ(host, wifi)
    await saj.read(sensors)

    assert saj.serialnumber == "13020J2020EN09010"
    assert [s.name + ":" + str(s.value) for s in sensors] == snapshot


@pytest.mark.usefixtures("socket_enabled")
@pytest.mark.parametrize("index,serial", testdata_wifi)
async def test_wifi(index, serial, aiohttp_server, snapshot: SnapshotAssertion):
    wifi = True
    info_csv = load_fixture("info.csv")
    status_csv = load_fixture("status.csv")

    info_line = info_csv.split("\n")[index]
    status_line = status_csv.split("\n")[index]

    host = await _saj_server(
        aiohttp_server,
        {
            "/info.php": info_line,
            "/status/status.php": status_line,
        },
    )

    sensors = Sensors(wifi)
    saj = SAJ(host, wifi)
    await saj.read(sensors)

    enabled_count = len([s for s in sensors if s.enabled])
    if serial == "14020G1728EN19744":
        # invalid CSV
        assert enabled_count == 0
    else:
        assert enabled_count == 9
        assert [s.name + ":" + str(s.value) for s in sensors] == snapshot

    assert saj.serialnumber == serial
