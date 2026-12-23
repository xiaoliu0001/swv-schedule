# Zigbee protocol / Zigbee 协议
Private input cluster 0xFC11. EP 1/2 selects outlet. UI slots 1–6 map to wire index 0–5 on each endpoint. Never add 6 on the gateway. 命令 0x06 整条写入，0x07 仅携带 1 字节槽号。0x09 为计划上报，0x0A 为本地删除上报。No list-complete marker is assumed.

| Bytes | Field / 字段 | Encoding |
|---|---|---|
| 0–1 | Slot, enabled / 槽号、启用 | u8 each |
| 2–3 | Repeat, option / 重复类型、参数 | 0 odd, 1 even, 2 interval 1–30, 3 weekday mask (Sunday bit 0) |
| 4–7 | Effective date / 生效日期 | wall-clock midnight, seconds since 2000-01-01 |
| 8 | Mode / 灌溉方式 | 0 duration, 1 volume, 2 intermittent |
| 9–12 | Start / 开始时间 | seconds since valve local midnight |
| 13–18 | Total, water, pause / 总时长、浇水、停顿 | three u16, minutes |
| 19 | Amount unit / 水量单位 | 0 US gal, 1 L, 2 imperial gal |
| 20–23 | Amount, failsafe / 水量、保护时长 | two u16, whole units and minutes |
| 24–27 | Created / 创建时间 | seconds since Zigbee epoch, UTC |

All multibyte values are big-endian. Schedule unit codes follow the Zigbee firmware decoder, not the global display-unit attribute. 固件可能按当前显示单位转换上报水量，因此显示单位变化不能单独用作写入失败的依据。间歇模式的单段、间隔以及定量保护时长均按技术方案限制在 1–60 分钟。

In direct ZHA mode, the card listens for the valve handler to emit `zha_event` with command `swv_schedule_report` and `args.payload` or `swv_schedule_removed` and `args.index`. The card matches device IEEE, endpoint and cluster. 上报不会自动覆盖草稿。超时不证明设备未收到命令。

Sources: 双通道智能水阀固件技术方案 (Irrigation Plan Set/Remove/Report), firmware components/struct_serializtion.c and zdfMainUser/zdf_main_user.c. [HA ZHA service fields](https://github.com/home-assistant/core/blob/dev/homeassistant/components/zha/services.yaml) · [HA repository links](https://hacs.dev/docs/use/my/) · [Dashboard packaging](https://contributors.home-assistant.io/marketplace/guides/dashboard/).
