# SWV Schedule
[English](README.md) · [简体中文](README.zh-CN.md)

## Supported devices

| SONOFF model | Outlets | Schedule modes |
|---|---|---|
| SWV-ZF2, SWV-ZF2E, SWV-ZF2U | 1 and 2 | Duration, volume, intermittent |
| SWV-ZFE, SWV-ZFU | 1 only | Duration, volume, intermittent |
| SWV-ZNE, SWV-ZNU | 1 only | Duration, intermittent |

Single-outlet valves use EP1 automatically. Models without a flow meter have no volume, unit or volume failsafe setting.

[![Open in Home Assistant](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=xiaoliu0001&repository=swv-schedule&category=plugin)

Edit recurring irrigation plans on SONOFF water valves through Home Assistant ZHA. Use one card per valve. The valve executes the schedule locally.

## Dashboard preview

![Watering schedule for Outlet 1 with the weekly timeline and three watering plans](docs/images/watering-schedule.png)

## First-time setup

Use one ZHA device handler for the valve and one copy of `swv-schedule.js`. No separate Python cache integration is required. If the card is already installed, skip to step 2.

### 1. Install the card

**SONOFF Device Hub** — When this version is in the [Hub catalog](https://github.com/viys/HAmarketplace), select your ZHA valve. If needed, install its compatible handler under **Device Enhancements** and restart HA as prompted. Select **Dashboard Cards → SWV Watering Schedule → Install**. Follow any resource registration prompt, refresh the browser and continue at step 2. Avoid registering the card twice.

**HACS or Marketplace**

Confirm the valve is paired through ZHA under **Settings → Devices & services → Devices**. Click **Open in Home Assistant** above. Use the pencil beside **Your instance URL** to enter the address you normally use for HA, including the scheme and port and omitting page paths such as `/config/...`. Click **Open link**, confirm the download in HA and refresh the browser with **Ctrl + F5**.

HA 2026.11 and newer includes **Settings → Marketplace**. On an older HA installation, the message **You need the integration hacs** means HACS must be set up first. Docker users should select **Container** in the [official download guide](https://www.hacs.xyz/docs/use/download/download/), restart HA after installation, then open **Settings → Devices & services → Add integration → HACS** and complete GitHub authorization. Open the repository button again.

### 2. Open an editable dashboard

Open an existing user-created dashboard, or go to **Settings → Dashboards → Add dashboard → New dashboard from scratch**. Give it a name such as “Watering”, enable the sidebar entry, click **Create** and open it from the sidebar.

For a wider desktop layout, edit the dashboard section and set **Appearance → Width** to **2**. Set the schedule card to **Full width** in its **Layout** tab if you previously resized it. Phones use a single column.

### 3. Add the card and select the valve

1. Click the **pencil** at the far right of the dashboard toolbar.
2. Click **＋** or **Add card** *inside* **New section**. Search for **SWV Schedule** and select the card.
3. Choose your paired valve by name under **Device**, for example **SONOFF SWV-ZF2**, then select **Save → Done**. The card fills in the device address.
4. A dual-outlet valve shows **Outlet 1** and **Outlet 2** on the same card. The **EP 1** or **EP 2** beside the address identifies the selected outlet.

| If you see | Where to go |
|---|---|
| **No water valve selected** | The two plans in the picker are examples. Click the dashboard pencil, edit the card, choose a valve under **Device**, then click **Save → Done**. |
| **Favorite entities** listing switches or child lock | Close the dialog and open the dashboard from step 2. |
| **Choose a view** with only **Map** available | Select **Cancel**, open the dashboard and click its pencil. |
| A top-right **＋** menu showing **Add device / Create automation** | Close the menu, click the pencil and use **＋** inside the section. |

### 4. Check the plan history

- **HA history** — A valve handler with built-in schedule storage keeps plans and names in HA, including reports received with the card closed. Existing installations using `swv_schedule_cache` remain supported.
- **Local history** — With only the valve's schedule commands available, the card uses `zha.issue_zigbee_cluster_command` directly. It remembers successful submissions and names in this browser for the current HA user and valve. Compatible `zha_event` reports update the card while it is open. Other browsers, changes made while the card is closed, and plans created before setup may be missing. Clearing site data removes local history. If storage is blocked, records last only in memory.

The card cannot request a complete list from the valve. Check the outlet and slot before confirming a change. Overlap checks only cover known plans.

Choose **Outlet 1** or **Outlet 2** from the **Water outlet** dropdown. **All plans** lists known plans for that outlet in start-time order. Click a day on the weekly timeline to filter the list. Mint shows duration, purple marks a volume start, and amber shows an intermittent watering window. The preview uses the base duration when the monthly factor is unknown. An unknown slot may already contain a plan on the valve.

### 5. Schedule watering on the ZF2

1. Choose **New plan**, or **Edit** on a slot you know you can replace. Names are kept with the plan history.
2. For ten minutes at 07:00 on Monday, Wednesday and Friday, set the effective date and start time, choose **Weekdays**, tick those days, select **Duration** and enter 10 minutes.
3. Select **Apply to draft** and review the weekly preview. You can edit, copy, delete or discard changes before sending.
4. Select **Save changes**, check the outlets and slots, and confirm. Plans are sent sequentially. If a request fails, successful submissions are kept and remaining edits stay in the draft.

**Sent · unconfirmed** means the HA service call returned. **Device report** identifies data received from the valve. Drafts last for the current card session.

## Help with setup

**My valve is missing from the device list.** Open **Settings → Devices & services → Devices** and check that ZHA shows your SONOFF SWV valve. Return to the card editor and select **Refresh** if the list is empty.

**The card opens, but saving reports a missing command.** Verify that the valve's ZHA handler defines the private input cluster `0xFC11` on each supported outlet with commands `0x06` (28-byte `payload`) and `0x07` (one-byte `index`). A handler exposing only water use or alarm sensors cannot send schedules. Update the matching device handler and restart HA. Keep only one matching handler per valve.

**I want to install the card manually.** Save [swv-schedule.js](swv-schedule.js) in `/config/www/`. Add `/local/swv-schedule.js` to the dashboard resources as a JavaScript module, refresh your browser and continue with step 2.
