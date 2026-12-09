"""Run against the ZHA quirk supplied via its file path in an isolated HA process with a temporary config."""
import asyncio
import importlib.util
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry, entity_registry
from zigpy.zcl import foundation


async def exercise(module):
    ieee = "00:11:22:33:44:55:66:77"
    endpoint = SimpleNamespace(device=SimpleNamespace(model="SWV-ZF2", ieee=ieee), endpoint_id=2)
    raw = [0] * 28
    raw[0] = 3
    with tempfile.TemporaryDirectory() as tmp:
        hass = HomeAssistant(tmp)
        await device_registry.async_load(hass)
        await entity_registry.async_load(hass)
        cache = module.ValveScheduleCache.for_endpoint(endpoint)
        assert cache is not None
        # The radio has delivered a valid report before storage has finished loading.
        cache.report(ieee, 1, 3, raw)
        await cache.ready
        assert hass.services.has_service(module.SCHEDULE_DOMAIN, "send")
        assert not hass.services.has_service("swv_schedule_cache", "send")
        assert cache.records[ieee]["1:3"]["latest"] == "reported"

        cluster = object.__new__(module.SonoffWaterValveCluster)
        cluster._endpoint = endpoint
        cluster._schedule_cache = cache

        async def mock_zha(call):
            d = call.data
            assert d["cluster_id"] == 0xfc11 and d["endpoint_id"] == 2
            await cluster.command(d["command"], **d["params"])

        hass.services.async_register("zha", "issue_zigbee_cluster_command", mock_zha)
        request = {"ieee": ieee, "endpoint": 2, "slot": 3, "payload": raw, "name": "Garden"}
        with patch.object(module.CustomCluster, "command", new=AsyncMock(return_value=None)):
            await hass.services.async_call(module.SCHEDULE_DOMAIN, "send", request, blocking=True)
        row = cache.records[ieee]["2:3"]
        assert row["sent"]["payload"] == raw and row["name"] == "Garden"
        with patch.object(module.CustomCluster, "command", new=AsyncMock(side_effect=TimeoutError)):
            try:
                await cluster.command(7, index=3)
            except TimeoutError:
                pass
            else:
                raise AssertionError("A failed delivery must surface the transport failure")
        assert cache.records[ieee]["2:3"] == row

        # Feed a decoded wire report into the real quirk dispatch method.
        definition = cluster.ClientCommandDefs.irrigation_plan_report
        args, rest = definition.schema.deserialize(bytes(raw))
        assert not rest
        with patch.object(module.CustomCluster, "handle_cluster_request", new=Mock()):
            cluster.handle_cluster_request(SimpleNamespace(command_id=9), args)
        assert cache.records[ieee]["2:3"]["latest"] == "reported"
        with patch.object(module.CustomCluster, "command", new=AsyncMock(return_value=None)):
            await cluster.command(7, index=3)
        assert cache.records[ieee]["2:3"]["sent"]["payload"] is None
        assert cache.records[ieee]["1:3"]["reported"]["payload"] == raw
        assert (Path(tmp) / ".storage" / module.SCHEDULE_DOMAIN).is_file()

        # New HA runtime and quirk instance, same persisted configuration directory.
        fresh = HomeAssistant(tmp)
        await device_registry.async_load(fresh)
        await entity_registry.async_load(fresh)
        restored = module.ValveScheduleCache.for_endpoint(endpoint)
        await restored.ready
        state = fresh.states.get("sensor.swv_valve_schedule_" + ieee.replace(":", ""))
        assert state.attributes["slots"] == cache.records[ieee]
        print("PASS: standalone service, early report, card write and name, failed delete, wire report, successful delete, isolated endpoints, disk restore")


if __name__ == "__main__":
    spec = importlib.util.spec_from_file_location("swv_quirk_under_test", sys.argv[1])
    quirk = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = quirk
    spec.loader.exec_module(quirk)
    asyncio.run(exercise(quirk))
