# Xiaomi Protocol for Home Assistant

[![Validate](https://github.com/vaughan-zeng/xiaomi_protocol/actions/workflows/validate.yaml/badge.svg)](https://github.com/vaughan-zeng/xiaomi_protocol/actions/workflows/validate.yaml)
[![GitHub Release](https://img.shields.io/github/release/vaughan-zeng/xiaomi_protocol.svg)](https://github.com/vaughan-zeng/xiaomi_protocol/releases)
[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)
[![License](https://img.shields.io/github/license/vaughan-zeng/xiaomi_protocol.svg)](LICENSE)

A local-polling Home Assistant custom integration for Xiaomi **miio** and **MIoT** smart devices — unified into a single coordinator-based integration with UI config flow, DHCP discovery, and quiet offline handling.

一个面向小米 **miio** 与 **MIoT** 本地协议设备的 Home Assistant 自定义集成：采用统一 `DataUpdateCoordinator` 轮询架构，支持 UI 配置流、DHCP 自动发现与断电离线静默检测。

---

## Features / 核心特性

- **100% Local Polling (miio & MIoT)** — Communicates directly with devices on your LAN using the 32-character device token (no cloud dependency required for daily control).
- **Unified Coordinator Architecture** — Fetches all properties in a single request per polling cycle and distributes state cleanly to entities (`switch`, `sensor`, `binary_sensor`, `light`, `climate`, `fan`, `vacuum`, `cover`, `number`, `select`, `button`, `text`, `media_player`, `alarm_control_panel`).
- **Smart Offline Detection & Log Silence** — Lightweight 1-second ICMP ping pre-check before polling skips timed-out miio/MIoT requests while powered-off devices remain offline, logging only edge transitions (offline / recovered) and auto-recovering within 10 seconds when powered back on.
- **UI Config Flow & DHCP Discovery** — Automatic LAN discovery for Xiaomi MAC prefixes and full UI setup (including optional external temperature/humidity sensor binding for `lumi.acpartner.v3`).
- **Declarative Device Definitions** — Adding new device models only requires defining entity descriptions in `const.py`.

---

## Supported Devices / 已支持设备型号

| Category | Model | Description |
| :--- | :--- | :--- |
| **Plugs & Power Strips** | `chuangmi.plug.m1` | Mi Smart Plug (Wi-Fi) |
| | `chuangmi.plug.v3` | Mi Smart Plug V3 (USB) |
| | `cuco.plug.cp1` / `cuco.plug.cp2` | Gosund Smart Plug CP1 / CP2 (16A) |
| | `cuco.plug.co3d` / `iot.plug.jdls1` | 86 Wall Smart Outlet |
| | `cuco.plug.cp5` / `cuco.plug.cp5d` | Gosund Smart Power Strip |
| **Vacuums** | `roborock.vacuum.a23` | Roborock Vacuum Mop (incl. clean stats & last clean details) |
| | `rockrobo.vacuum.v1` | Mi Robot Vacuum Gen 1 (incl. clean stats & last clean details) |
| **Climate & Fans** | `lumi.acpartner.v3` | Aqara Air Conditioning Companion V3 (supports external temp/humidity sensors) |
| | `zhimi.aircondition.ma1` | Mijia Smart Air Conditioner |
| | `dmaker.fan.p10` | Mi Smart Standing Fan 2 |
| **Lighting & Bath** | `yeelink.bhf_light.v1` | Yeelight Smart Bath Heater Pro |
| | `yeelink.light.panel1` | Yeelight Whiteglow Panel Light |
| **Kitchen & Appliances** | `chunmi.cooker.k1pro1` | Mi IH Pressure Rice Cooker 1S |
| | `chunmi.juicer.a1` | Mi High-speed Smart Blender |
| | `viomi.dishwasher.m02` | Mi Smart Dishwasher (4 Dining Sets) |
| | `minij.washer.v20` | Mi Smart Mini Wave Washing Machine Pro 3 kg |
| | `viomi.washer.u2` | Viomi Smart Washer Dryer |
| | `yunmi.waterpuri.lx5` | Mi Water Purifier 1A / 400G Pro |
| **UV & Home** | `uvfive.s_lamp.slmap2` | FIVE Smart Sterilization Lamp |
| | `uvfive.steriliser.tiger` | FIVE Smart Sterilization Rack |
| | `hyd.airer.znlyj1` | Mijia Smart Clothes Dryer |
| | `dayang.mosq.qqtq4` | COKIT Smart Mosquito Repellent |
| **Gateway** | `lumi.gateway.v3` | Mi Control Hub (Gateway V3) |

---

## Installation / 安装方式

### Option 1: HACS (Recommended)

1. Open **HACS** in Home Assistant.
2. Click the menu (`⋮`) in the top-right corner → **Custom repositories**.
3. Add `https://github.com/vaughan-zeng/xiaomi_protocol` with category **Integration**.
4. Search for **Xiaomi Protocol**, install it, and restart Home Assistant.

### Option 2: Manual Installation

1. Download the latest release from [GitHub Releases](https://github.com/vaughan-zeng/xiaomi_protocol/releases).
2. Copy `custom_components/xiaomi_protocol` into your Home Assistant `config/custom_components/` directory.
3. Restart Home Assistant.

---

## Configuration / 配置说明

1. In Home Assistant, go to **Settings** → **Devices & Services** → **Add Integration**.
2. Search for **Xiaomi Protocol** (or accept an auto-discovered DHCP device).
3. Enter:
   - **IP Address (`host`)**: Local IP of your Xiaomi device.
   - **API Token (`token`)**: 32-character device token (see [Home Assistant Xiaomi Miio token guide](https://www.home-assistant.io/integrations/xiaomi_miio#retrieving-the-access-token)).
   - **Name (`name`)**: Optional custom device name.
4. For `lumi.acpartner.v3`, an additional step allows binding local temperature/humidity sensor entities for climate UI display and configuring heating support.

---

## License

Licensed under the [Apache License 2.0](LICENSE).
