"""Optional schedule-only ZHA quirk for SONOFF SWV valves."""
import zigpy.types as t
from zigpy.zcl import foundation
from zhaquirks import CustomCluster
try:
    from zhaquirks.builder import QuirkBuilder
except ImportError:
    from zigpy.quirks.v2 import QuirkBuilder


class Plan(t.FixedList):
    _item_type = t.uint8_t
    _length = 28


class ScheduleCluster(CustomCluster):
    cluster_id = 0xFC11
    ep_attribute = "sonoff_schedule"

    class ServerCommandDefs(foundation.BaseCommandDefs):
        irrigation_plan_set = foundation.ZCLCommandDef(
            id=6, schema={"payload": Plan}, is_manufacturer_specific=False
        )
        irrigation_plan_remove = foundation.ZCLCommandDef(
            id=7, schema={"index": t.uint8_t}, is_manufacturer_specific=False
        )

    class ClientCommandDefs(foundation.BaseCommandDefs):
        irrigation_plan_report = foundation.ZCLCommandDef(
            id=9, schema={"payload": Plan}, is_manufacturer_specific=False
        )
        irrigation_plan_removed = foundation.ZCLCommandDef(
            id=10, schema={"index": t.uint8_t}, is_manufacturer_specific=False
        )

    def handle_cluster_request(self, hdr, args, **kwargs):
        if hdr.command_id == 9:
            self.listener_event("zha_send_event", "swv_schedule_report",
                                {"payload": list(args[0])})
        elif hdr.command_id == 10:
            self.listener_event("zha_send_event", "swv_schedule_removed",
                                {"index": int(args[0])})
        super().handle_cluster_request(hdr, args, **kwargs)


(QuirkBuilder("SONOFF", "SWV-ZF2E")
 .also_applies_to("SONOFF", "SWV-ZF2")
 .also_applies_to("SONOFF", "SWV-ZF2U")
 .also_applies_to("SONOFF", "SWV-ZN2E")
 .also_applies_to("SONOFF", "SWV-ZN2U")
 .replaces(ScheduleCluster, endpoint_id=1)
 .replaces(ScheduleCluster, endpoint_id=2)
 .add_to_registry())

(QuirkBuilder("SONOFF", "SWV-ZFE")
 .also_applies_to("SONOFF", "SWV-ZFU")
 .also_applies_to("SONOFF", "SWV-ZNE")
 .also_applies_to("SONOFF", "SWV-ZNU")
 .replaces(ScheduleCluster, endpoint_id=1)
 .add_to_registry())
