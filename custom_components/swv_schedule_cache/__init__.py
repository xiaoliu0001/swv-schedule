"""Persist incoming SWV schedules and successful HA schedule submissions."""
import asyncio
from datetime import timedelta
import logging

import voluptuous as vol
from homeassistant.components.zha import get_zha_data
from homeassistant.const import EVENT_HOMEASSISTANT_STARTED
from homeassistant.core import callback
from homeassistant.helpers import config_validation as cv, device_registry as dr, entity_registry as er
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.service import async_register_admin_service
from homeassistant.helpers.storage import Store
from homeassistant.util import dt
from zigpy.zcl.foundation import ZCLHeader

DOMAIN = "swv_schedule_cache"
CONFIG_SCHEMA = cv.empty_config_schema(DOMAIN)
LOGGER = logging.getLogger(__name__)
IEEE = vol.All(str, vol.Lower, vol.Match(r"^(?:[0-9a-f]{2}:){7}[0-9a-f]{2}$"))
BYTE = vol.All(int, vol.Range(min=0, max=255))
SCHEMA = vol.Schema({
    vol.Required("ieee"): IEEE,
    vol.Required("endpoint"): vol.In([1, 2]),
    vol.Required("slot"): vol.All(int, vol.Range(min=0, max=5)),
    vol.Optional("name"): vol.All(str, vol.Length(max=30)),
    vol.Optional("payload"): vol.All([BYTE], vol.Length(min=28, max=28)),
})


# (outlet count, supports volume schedules)
PROFILES = {
    **dict.fromkeys(("SWV-ZF2", "SWV-ZF2E", "SWV-ZF2U"), (2, True)),
    **dict.fromkeys(("SWV-ZFE", "SWV-ZFU"), (1, True)),
    **dict.fromkeys(("SWV-ZNE", "SWV-ZNU"), (1, False)),
}


def valve_profile(device):
    if device and (device.manufacturer or "").strip().upper() == "SONOFF":
        return PROFILES.get((device.model or "").strip().upper())
    return None


class ScheduleCache:
    def __init__(self, hass, store, devices):
        self.hass = hass
        self.store = store
        self.devices = devices
        self.locks = {}
        self.controller = None
        self.seasons = {}

    def publish(self, ieee):
        self.hass.states.async_set("sensor.swv_schedule_" + ieee.replace(":", ""),
                                   len(self.devices[ieee]), {"slots": dict(self.devices[ieee]), "months": self.seasons.get(ieee, {})})

    def record(self, ieee, endpoint, slot, source, payload):
        key = f"{endpoint}:{slot}"
        slots = self.devices.setdefault(ieee, {})
        slots[key] = {**slots.get(key, {}), source: {
            "at": dt.utcnow().isoformat(), "payload": payload}, "latest": source}
        if source == "reported" and payload is None:
            slots[key]["name"] = ""
        self.publish(ieee)
        self.store.async_delay_save(lambda: self.devices, 1)

    def handle_message(self, device, profile, cluster, src_ep, dst_ep, data):
        caps = valve_profile(device)
        if (profile != 0x0104 or cluster != 0xFC11 or not caps
                or not 1 <= src_ep <= caps[0]):
            return
        # Only server-to-client cluster-specific ZCL frames.
        if not data or data[0] & 0x0B != 0x09:
            return
        try:
            header, raw = ZCLHeader.deserialize(data)
        except ValueError:
            return
        if not raw or raw[0] > 5:
            return
        if header.command_id == 9 and len(raw) == 28:
            payload = list(raw)
        elif header.command_id == 10 and len(raw) == 1:
            payload = None
        else:
            return
        self.record(str(device.ieee).lower(), src_ep, raw[0], "reported", payload)

    @callback
    def connect(self, _=None):
        proxy = get_zha_data(self.hass).gateway_proxy
        controller = getattr(getattr(proxy, "gateway", None), "application_controller", None)
        if controller is self.controller:
            return
        if self.controller is not None:
            self.controller.remove_listener(self)
        self.controller = controller
        if controller is not None:
            controller.add_listener(self)
            registry = er.async_get(self.hass)
            for device in dr.async_get(self.hass).devices.values():
                if not valve_profile(device):
                    continue
                for domain, ieee in device.identifiers:
                    if domain != "zha":
                        continue
                    ieee = ieee.lower()
                    self.devices.setdefault(ieee, {})
                    self.seasons[ieee] = {
                        item.translation_key.removeprefix("schedule_seasonal_adjustment_"): item.entity_id
                        for item in er.async_entries_for_device(registry, device.id)
                        if (item.translation_key or "").startswith("schedule_seasonal_adjustment_")
                    }
                    self.publish(ieee)
            LOGGER.info("Listening for SWV schedule reports")

    async def send(self, call):
        d = call.data
        ieee, ep, slot = d["ieee"], d["endpoint"], d["slot"]
        device = dr.async_get(self.hass).async_get_device(identifiers={("zha", ieee)})
        caps = valve_profile(device)
        if not caps:
            raise ValueError("Unknown ZHA water valve")
        payload = d.get("payload")
        if not 1 <= ep <= caps[0]:
            raise ValueError("Unsupported valve endpoint")
        if payload is not None and payload[8] not in ((0, 1, 2) if caps[1] else (0, 2)):
            raise ValueError("Unsupported irrigation mode for this valve")
        if payload is not None and payload[0] != slot:
            raise ValueError("Schedule slot mismatch")
        key = f"{ep}:{slot}"
        async with self.locks.setdefault((ieee, key), asyncio.Lock()):
            old = self.devices.get(ieee, {}).get(key, {}).get("reported")
            await self.hass.services.async_call("zha", "issue_zigbee_cluster_command", {
                "ieee": ieee, "endpoint_id": ep, "cluster_id": 0xFC11,
                "cluster_type": "in", "command_type": "server",
                "command": 6 if payload is not None else 7,
                "params": {"payload": payload} if payload is not None else {"index": slot}
            }, blocking=True, context=call.context)
            # A report may arrive before the ZHA service returns. Keep both records.
            observed = self.devices.get(ieee, {}).get(key, {}).get("reported")
            self.record(ieee, ep, slot, "sent", payload)
            self.devices[ieee][key] = {**self.devices[ieee][key], "name": d.get("name", "") if payload else ""}
            self.publish(ieee)
            if observed is not old and observed and observed["payload"] == payload:
                self.devices[ieee][key] = {**self.devices[ieee][key], "latest": "reported"}
                self.publish(ieee)
            await self.store.async_save(self.devices)


async def async_setup(hass, config):
    store = Store(hass, 1, DOMAIN)
    cache = ScheduleCache(hass, store, await store.async_load() or {})
    hass.data[DOMAIN] = cache
    for ieee in cache.devices:
        cache.publish(ieee)
    cache.connect()
    hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STARTED, cache.connect)
    async_track_time_interval(hass, cache.connect, timedelta(seconds=10))
    async_register_admin_service(hass, DOMAIN, "send", cache.send, schema=SCHEMA)
    return True
