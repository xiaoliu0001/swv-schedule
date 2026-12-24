# SWV 水阀灌溉日程
[English](README.md) · [简体中文](README.zh-CN.md)

[![Open in Home Assistant](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=xiaoliu0001&repository=swv-schedule&category=plugin)

通过 Home Assistant 的 ZHA 配置水阀本地执行的重复灌溉计划。每张卡片管理一台水阀。

## 支持的设备型号

| SONOFF 型号 | 出水口 | 日程模式 |
|---|---|---|
| SWV-ZF2、SWV-ZF2E、SWV-ZF2U | 通道 1 和 2 | 定时长、定水量、间歇 |
| SWV-ZFE、SWV-ZFU | 仅通道 1 | 定时长、定水量、间歇 |
| SWV-ZNE、SWV-ZNU | 仅通道 1 | 定时长、间歇 |

单通道设备自动使用 EP1。无流量计型号不提供浇水量、单位或定量保护时长设置。

## 界面预览

![出水口 1 的灌溉日程，包含一周浇水时间轴和三条计划](docs/images/watering-schedule.png)

## 第一次使用

每台水阀只需要一份支持日程命令的 ZHA 设备脚本，仪表盘只安装一个 `swv-schedule.js`，无需另装 Python 缓存组件。已安装卡片可直接从第 2 步开始。

### 1. 安装卡片

**SONOFF Device Hub 安装**　[Hub 目录](https://github.com/viys/HAmarketplace)更新到本版后，选择已配对的 ZHA 水阀。如需设备脚本，在 **Device Enhancements** 安装匹配的版本并按提示重启 HA。然后选择 **Dashboard Cards → SWV Watering Schedule → Install**，按提示完成资源注册，刷新浏览器后继续第 2 步。同一卡片只需注册一次。

**HACS 或 Marketplace 安装**

先在 **Settings → Devices & services → Devices** 确认水阀已经通过 ZHA 配对。点击本页顶部的 **Open in Home Assistant**。在中转页点铅笔，将 **Your instance URL** 填为平时能打开 HA 的地址，保留协议和端口，去掉 `/config/...` 等页面路径。点 **Open link**，进入自己的 HA 后确认下载，再按 **Ctrl + F5** 刷新浏览器。

HA 2026.11 起使用 **Settings → Marketplace**。在使用 HACS 的旧版 HA 上，若看到 **You need the integration hacs**，先完成 HACS 安装。Docker 用户在[官方下载指南](https://www.hacs.xyz/docs/use/download/download/)选择 **Container**，安装后重启 HA，再到 **Settings → Devices & services → Add integration → HACS** 完成 GitHub 授权。随后重新点击本页顶部按钮。

### 2. 打开可编辑的仪表盘

已有自己创建的仪表盘可以直接打开。首次创建时进入 **Settings → Dashboards → Add dashboard → New dashboard from scratch**，名称可填“水阀”，勾选显示在侧栏，点击 **Create**，再从侧栏打开它。

需要桌面宽屏布局时，编辑卡片所在分区，将 **Appearance → Width** 设为 **2**。如果之前手动改过卡片尺寸，在卡片的 **Layout** 中启用 **Full width**。手机会自动使用单列。

### 3. 添加卡片并选择设备

1. 点击仪表盘右上角最右侧的**铅笔**进入编辑模式。
2. 在 **New section** 分区**里面**点 **＋** 或 **Add card**，搜索并点选 **SWV Schedule**。
3. 在 **Device** 下拉框按名称选择你的水阀，例如 **SONOFF SWV-ZF2**，点击 **Save → Done**。设备地址会自动填入。
4. 双通道水阀会在同一张卡片顶部显示 **Outlet 1** 和 **Outlet 2**。点选通道后，地址旁的 **EP 1** 或 **EP 2** 表示当前操作的出水口。

| 如果你看到这个界面 | 下一步 |
|---|---|
| **尚未选择水阀设备** 或 **No water valve selected** | 添加列表里的两条计划仅供预览。点击仪表盘右上角的铅笔，编辑卡片，在 **Device** 中选择水阀，点击 **Save → Done**。 |
| **Favorite entities**，列出了童锁、开关等实体 | 关闭弹窗，从侧栏打开第 2 步的仪表盘。 |
| **Choose a view**，下拉框里只有 **Map** | 点 **Cancel**，回到仪表盘，从铅笔进入编辑模式。 |
| 右上角的 **＋** 弹出 **Add device / Create automation** | 收起菜单，点最右侧的铅笔，再点分区里面的 **＋**。 |

### 4. 确认日程记录的保存位置

- **HA 记录**　如果水阀设备脚本内置日程缓存，计划和名称保存在 HA，关闭卡片后仍可接收设备上报。已有的 `swv_schedule_cache` 安装也可以继续使用。
- **浏览器记录（Local history）**　只有日程命令时，卡片直接调用 `zha.issue_zigbee_cluster_command`。成功提交的计划和名称按 HA 用户、水阀和通道保存在当前浏览器。卡片打开时可接收脚本提供的兼容 `zha_event` 上报。其他浏览器、关闭页面期间的修改和安装前的计划可能不会显示。清除网站数据会清除本地记录，浏览器禁止存储时仅保留在内存中。

卡片无法主动拉取水阀的完整日程列表。冲突检查只覆盖已知计划，保存前请核对出水口和槽位。

在卡片的 **Water outlet** 下拉框中选择 **Outlet 1** 或 **Outlet 2**。默认的“全部计划”按开始时间列出该通道的已知日程；点周时间轴上的一天可筛选当天计划。绿色为按时长，紫色标记定量开始，橙色表示间隔浇水窗口。月份系数缺失时按基础时长预览。未知槽位表示 HA 尚未收到该计划，不能当作空槽。

### 5. 设置第一条 ZF2 日程

1. 点“新增日程”，或在已知可以覆盖的槽位点“编辑”。计划名称跟随日程记录保存。
2. 例如每周一、三、五早上 7 点浇水 10 分钟：设好启用日期和 07:00，选择“指定星期”并勾选三天，选“定时”，总时长填 10。
3. 点“应用到草稿”，核对周视图。可以继续修改、复制或删除其他计划，也可以“放弃改动”。
4. 点“统一保存”，核对通道和槽号后确认。各条计划依次下发。遇到失败会停止，已成功的条目会保留，余项留在草稿中。

“已下发 · 待确认”表示 HA 的发送调用已返回。“设备上报”表示收到了该条设备数据。草稿只存在于本次卡片会话。

## 使用中遇到问题

**设备列表里找不到水阀。** 打开 **Settings → Devices & services → Devices**，确认 ZHA 中能看到这台 SONOFF SWV 水阀。回到卡片编辑器，如果列表为空，点 **Refresh（刷新）**。

**卡片能打开，发送却提示缺少命令。** 请核对水阀 ZHA 设备脚本是否在每个支持的出水口上定义了私有输入簇 `0xFC11` 的 `0x06`（28 字节 `payload`）和 `0x07`（单字节 `index`）命令。只提供用水量、报警等传感器的脚本无法发送日程。请更新对应的设备脚本并重启 HA，同一台水阀只保留一份匹配脚本。

**我想手动安装卡片。** 将 [swv-schedule.js](swv-schedule.js) 保存到 `/config/www/`，在仪表盘资源中把 `/local/swv-schedule.js` 添加为 JavaScript 模块。刷新浏览器后，从第 2 步继续。
