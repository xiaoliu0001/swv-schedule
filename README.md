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

If **SWV Schedule** already appears under **Downloaded** in HACS, start at step 2. For later use, open your valve dashboard from the sidebar.

### 1. Download the card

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
| **Favorite entities** listing switches or child lock | Close the dialog and open the dashboard from step 2. |
| **Choose a view** with only **Map** available | Select **Cancel**, open the dashboard and click its pencil. |
| A top-right **＋** menu showing **Add device / Create automation** | Close the menu, click the pencil and use **＋** inside the section. |

### 4. Enable schedule caching

For all seven models, copy [swv_schedule_cache](custom_components/swv_schedule_cache) to `/config/custom_components/`, add `swv_schedule_cache:` at the top level of `configuration.yaml`, and restart HA. The device handler must also expose schedule commands. See the troubleshooting section below if they are missing.

**If you have the bundled ZF2 caching script**, you can use the following setup instead.

Use the ZHA script supplied with your ZF2 valve that supports schedule caching. Place this single file in your configured ZHA custom quirks directory. If it replaces another script for this valve, back up the old file outside that directory first. Keep only one matching device handler. Restart HA and refresh your dashboard. This script stores incoming reports and successful submissions while the card is closed.

For a first custom quirk installation, create `/config/zha_quirks/` and add `custom_quirks_path: /config/zha_quirks` under `zha:` in your HA configuration. Install the card using the button above. If upgrading from the separate cache integration, update the script and card first. The new script imports its saved records on first startup. After verifying the upgrade, you can remove the old `swv_schedule_cache:` configuration entry.

Choose **Outlet 1** or **Outlet 2** from the **Water outlet** dropdown. **All plans** lists known plans for that outlet in start-time order. Click a day on the weekly timeline to filter the list. Mint shows duration, purple marks a volume start, and amber shows an intermittent watering window. The preview uses the base duration when the monthly factor is unknown. An unknown slot may already contain a plan on the valve.

### 5. Schedule watering on the ZF2

1. Choose **New plan**, or **Edit** on a slot you know you can replace. Plan names are stored in HA.
2. For ten minutes at 07:00 on Monday, Wednesday and Friday, set the effective date and start time, choose **Weekdays**, tick those days, select **Duration** and enter 10 minutes.
3. Select **Apply to draft** and review the weekly preview. You can edit, copy, delete or discard changes before sending.
4. Select **Save changes**, check the outlets and slots, and confirm. Plans are sent sequentially. If a request fails, successful submissions remain cached and the remaining edits stay in the draft.

**Sent · unconfirmed** means the HA service call returned. **Device report** identifies data received from the valve. With the cache integration running, reports are collected with the card closed and stored records survive HA restarts. Drafts last for the current card session.

## Help with setup

**My valve is missing from the device list.** Open **Settings → Devices & services → Devices** and check that ZHA shows your SONOFF SWV valve. Return to the card editor and select **Refresh** if the list is empty.

**The card opens, but sending a plan reports a missing command.** Check the selected outlet and the valve model in ZHA. HACS installs the dashboard card. Sending plans also requires ZHA support for the valve's schedule commands. Keep your current device handler if sending already works.

For the supported models above and the previously registered SWV-ZN2E and SWV-ZN2U, this repository includes an optional [schedule-only device handler](quirks/swv_schedule.py). Check the full model name before installing it. Switching handlers can change which controls appear in HA. Back up your existing custom handler first and use only one matching handler per valve. Copy the file into your ZHA custom quirks directory. If you use the directory below, merge this setting into the existing ZHA section of your HA configuration, restart HA and check the device page.

```yaml
zha:
  custom_quirks_path: /config/custom_zha_quirks
```

**I want to install the card manually.** Save [swv-schedule.js](swv-schedule.js) in `/config/www/`. Add `/local/swv-schedule.js` to the dashboard resources as a JavaScript module, refresh your browser and continue with step 2.
