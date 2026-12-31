"""Tests for pysaj package."""

from datetime import datetime

import pytest
from aiohttp import web
from pytest_homeassistant_custom_component.common import load_fixture
from syrupy import SnapshotAssertion

from custom_components.saj.pysaj import SAJ, Sensors
from custom_components.saj.pysaj.faults import (
    decode_fault_codes,
    describe_fault_codes,
    parse_latest_fault,
)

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
        assert enabled_count == 10
        assert [s.name + ":" + str(s.value) for s in sensors] == snapshot

    assert saj.serialnumber == serial


LOG_PAGE = (
    "0;2026-12-26 13:43:29,0,0,2048;2026-12-21 15:01:44,0,8388608,0;"
    "2026-12-21 15:00:39,0,512,8388608"
)


def test_parse_latest_fault():
    time, codes = parse_latest_fault(LOG_PAGE)
    assert time == datetime(2026, 12, 26, 13, 43, 29)
    assert codes == [61]
    assert parse_latest_fault("n") is None
    assert decode_fault_codes([0, 512, 8388608]) == [10, 73]
    assert describe_fault_codes([10, 73]) == (
        "Code 10: Master Phase1 Voltage Low, Code 73: Slave Phase1 No Grid Error"
    )


@pytest.mark.usefixtures("socket_enabled")
async def test_wifi_fault_log(aiohttp_server):
    app = web.Application()
    info_line = load_fixture("info.csv").split("\n")[0]
    status_line = load_fixture("status.csv").split("\n")[0]

    async def log_handler(request):
        assert (await request.post())["p"] == "1"
        return web.Response(text=LOG_PAGE)

    async def info_handler(request):
        return web.Response(text=info_line)

    async def status_handler(request):
        return web.Response(text=status_line)

    app.router.add_get("/info.php", info_handler)
    app.router.add_get("/status/status.php", status_handler)
    app.router.add_post("/log.php", log_handler)
    server = await aiohttp_server(app)

    sensors = Sensors(True)
    assert await SAJ(f"{server.host}:{server.port}", True).read(sensors)

    assert sensors["grid_frequency"].value == 49.98
    assert sensors["last_fault"].value == "Code 61: Slave Phase1 Voltage High"
    assert sensors["last_fault_time"].value == datetime(2026, 12, 26, 13, 43, 29)
